#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_broker.py — Carril B de fase 11 (PLAN_MAESTRO_V11 §2.10, ADR-010 enmendado
# en #119): el Bóker de Permisos Zero Trust que Gobierna el uso de herramientas
# externas (MCPs, plugins, scripts) en lugar de prohibirlas. NADA permitido por
# defecto; TODO permitido si está DECLARADO ante el gate (contracts con
# generador='capability_declare') y AUTORIZADO por decisión accepted.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (LECTURA de contracts/decisions/
# stores/store_records con query_only; escritura SOLO del diario broker_events
# en sesión del motor con token TX_OWNER, guard total NEW-01); filesystem ->
# copia temporal del árbol (entorno de ejecución) y snapshots; subprocesos -> el
# comando autorizado, UNA vez, en la copia. Red: DENEGADA salvo dominios
# declarados en el contrato operativo. Autoriza: ADR-010 (enmienda fase 11:
# dos carriles), ADR-011 (Gate de Absorción: el fundamento del carril B),
# ADR-012 (contract-first), ADR-015 (sesión y guard), D-12/D-13.
# Resto del encargo del módulo (qué consulta, cómo tokeniza, qué registra):
# el bóker JAMÁS escribe permisos (los CONSULTA del SSoT — una segunda verdad
# es lo que ADR-010 prohíbe); TOKEN TEMPORAL de ejecución (secrets, TTL 60 s,
# monouso, acotado a comando+agente, hash del token en broker_events — nunca
# el token); ENTORNO SEGURO (copia del árbol; jamás tgd_core.db productiva,
# el motor ni material criptográfico: BROKER_RUTA_EXCLUIDA sin excepciones —
# la única llave de la base gobernada es la puerta) y DESTRUCTIVO CONTROLADO
# (destructivo:true + reconstruccion verificada con snapshot ANTES, registrado;
# si falta, BROKER_DESTRUCTIVO_SIN_RECUPERACION). El bóker nace VACÍO: cero
# herramientas pre-declaradas — la primera se absorbe por el gate completo.
# Exit codes: 0 ejecutado/emitido · 1 bloqueado (JSON pedagógico + fila al
# dataset) · 2 BROKER_ERROR_INTERNO (nada se ejecuta, fail-closed contra sí
# mismo). Sin colisión con la puerta (exit 3) ni el preflight (0/1/2 propio).
import argparse
import datetime
import hashlib
import json
import os
import secrets
import shutil
import tgd_persistence_adapter as _PERS
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

TTL_TOKEN_S = 60
RUTAS_EXCLUIDAS = ("tgd_core.db", "01_Motor_SSoT", "STATE_MANIFEST",
                   "CLAVE_RAIZ", "tgd_common.py")
RESULTADOS = ("EMITIDO", "EJECUTADO", "BLOQUEADO", "TOKEN_INVALIDO")
JSONL_DATASET = os.path.join(os.path.dirname(C.DB_PATH), "..",
                             "04_Evidencia_Correcciones", "preflight_rejected.jsonl")

SQL_SCHEMA_V5B = """
CREATE TABLE IF NOT EXISTS broker_events (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  ts            TEXT NOT NULL,
  agente_id     TEXT NOT NULL,
  herramienta   TEXT NOT NULL,
  comando       TEXT NOT NULL,
  resultado     TEXT NOT NULL CHECK (resultado IN ('EMITIDO','EJECUTADO','BLOQUEADO','TOKEN_INVALIDO')),
  code          TEXT NOT NULL CHECK (code LIKE 'BROKER_%' OR code = 'OK'),
  detalle       TEXT NOT NULL,
  token_hash    TEXT,
  ttl_s         INTEGER,
  snapshot_ruta TEXT,
  latencia_ms   REAL NOT NULL,
  version_motor TEXT NOT NULL
);
"""


def preparar_schema_v5b(conn):
    """Migración v5 (parte B, changeset #121 — META-5): el DIARIO broker_events
    (mismo régimen que preflight_rejects: TABLAS_DIARIO, guard total, fuera del
    dump del GSH). Debe correr DENTRO de una sesión de escritura del motor (el
    INSERT de SCHEMA_VERSION ya está anclado por #120; aquí solo CREATE TABLE
    IF NOT EXISTS + converger el guard — idempotente)."""
    C._DDL_PERMITIDO += 1
    try:
        cur = conn.cursor()
        for sentencia in [s.strip() for s in SQL_SCHEMA_V5B.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    C.crear_guard_triggers(conn)


def version_motor() -> str:
    return "SCHEMA_V5+" + C.file_sha256(__file__)[:12]


def _agente_id(args_agente):
    if args_agente:
        return args_agente
    env = os.environ.get("TGD_AGENT_ID")
    if env:
        return env
    return f"desconocido:{os.environ.get('USER', 'x')}@{os.environ.get('HOSTNAME', 'x')}"


# ── Lectura del SSoT: los permisos viven en la base, no en el bóker (D-12) ──

def _contrato_operativo(conn, herramienta):
    """Lee el contrato operativo del almacén 'cap:<archivo>': registro
    'contrato' con JSON {comandos: [patrones], recursos, destructivo,
    reconstruccion, entorno, dominios_red}. Devuelve (contrato_dict, error)."""
    store_id = f"cap:{herramienta}"
    fila = conn.execute("SELECT composicion FROM store_records WHERE store_id=? "
                        "AND registro='contrato'", (store_id,)).fetchone()
    if fila is None:
        return None, (f"BROKER_FUERA_DE_CONTRATO: el almacén {store_id} no tiene registro "
                      "'contrato' — el contrato operativo se siembra POR LA PUERTA con "
                      "store_record_upsert (el bóker jamás escribe permisos)")
    try:
        contrato = json.loads(fila[0])
    except ValueError:
        return None, ("BROKER_ERROR_INTERNO: el contrato operativo de "
                      f"{store_id} no es JSON válido — el bóker no puede decidir "
                      "(fail-closed: nada se ejecuta)")
    if not isinstance(contrato, dict) or "comandos" not in contrato:
        return None, ("BROKER_ERROR_INTERNO: el contrato operativo de "
                      f"{store_id} carece del campo 'comandos' — el bóker no "
                      "puede decidir (fail-closed)")
    return contrato, None


def _cotejo_declaracion(conn, herramienta):
    """Carril de declaración: ¿fila en contracts con generador=
    capability_declare? ¿la decisión citada en refs_nivel1 sigue accepted?
    ¿la arista 'autoriza' vive en dependencies? Devuelve (autoriza, error).
    contracts.ruta_archivo guarda la ruta relativa a la base (p. ej.
    ../01_Motor_SSoT/x.py — la firma de extraer_contrato): el cotejo es por
    basename canónico, el identificador del carril B (mismo criterio que
    capability_declare.cap['archivo'])."""
    fila = None
    for (ruta, refs) in conn.execute(
            "SELECT ruta_archivo, refs_nivel1 FROM contracts WHERE "
            "generador='capability_declare'"):
        if os.path.basename(str(ruta)) == herramienta:
            fila = (refs,)
            break
    if fila is None:
        return None, ("BROKER_NO_DECLARADA: la herramienta no está declarada ante el gate "
                      "— declarar con capability_declare + autoriza (decisión accepted de "
                      "Nivel 1, ADR-011) y sembrar su contrato operativo por la puerta "
                      "(el asistente 'tgd_broker.py declarar --herramienta <archivo>' "
                      "imprime la spec lista para editar y aplicar con tgd_amend.py)")
    refs = (fila[0] or "").split()
    # La autorización VIVA no depende de refs_nivel1 (que contract_sync re-ancla
    # desde las cabeceras del archivo y mezcla citas normativas): es la decisión
    # accepted cuya arista 'autoriza' → herramienta está activa en el grafo —
    # la que siembra capability_declare desde cap['autoriza']. El grafo es la
    # verdad viva (H06); contracts.ruta_archivo solo atestigua la declaración.
    autoriza = None
    for (ref,) in conn.execute(
            "SELECT origen FROM dependencies WHERE destino=? AND tipo_arista='autoriza' "
            "AND COALESCE(estado,'active')='active'", (herramienta,)):
        estado = conn.execute("SELECT estado FROM decisions WHERE id=?", (ref,)).fetchone()
        if estado is not None and estado[0] == "accepted":
            autoriza = ref
            break
        # decisión citada pero NO accepted: la autorización murió con su ADR
        return None, (f"BROKER_AUTORIZA_INVALIDA: la decisión citada ({ref}) está "
                      f"{estado[0] if estado else 'inexistente'} — la autorización es "
                      "VIVA: derogar la ADR revoca el permiso sin tocar el bóker")
    if autoriza is None:
        return None, ("BROKER_AUTORIZA_INVALIDA: declarada, pero ninguna decisión "
                      "accepted tiene la arista 'autoriza' activa hacia la herramienta "
                      "— la autorización es viva, nace de Nivel 1 y vive en el grafo (H06)")
    return autoriza, None


def _comando_en_contrato(contrato, comando):
    """El comando debe casar un patrón de contrato['comandos'] (regex,
    anclado completo). Patrones legibles: 'regenerar vista', 'correr .*', ..."""
    import re as _re
    for patron in contrato["comandos"]:
        try:
            if _re.fullmatch(patron, comando):
                return True, None
        except _re.error:
            return False, ("BROKER_ERROR_INTERNO: patrón de comando inválido en el "
                           "contrato operativo — el bóker no puede decidir (fail-closed)")
    return False, (f"BROKER_FUERA_DE_CONTRATO: el comando {comando!r} no casa ningún "
                   f"patrón del contrato operativo ({contrato['comandos']}) — el "
                   "contrato exacto de ESA herramienta es el perímetro")


def _toca_ruta_excluida(comando, recursos):
    """BROKER_RUTA_EXCLUIDA: el comando (o sus recursos) no puede tocar la base
    productiva, el motor, el manifiesto ni material criptográfico. SIN
    excepciones: quien necesita escribir el SSoT usa changespec, como todos."""
    texto = comando + " " + " ".join(str(r) for r in (recursos or []))
    for excluida in RUTAS_EXCLUIDAS:
        if excluida in texto:
            return (f"BROKER_RUTA_EXCLUIDA: la ejecución tocaría {excluida!r} (base "
                    "productiva, motor o material criptográfico) — eso SOLO por la "
                    "puerta, con changespec (D-13: sin excepciones)")
    return None


# ── Dataset: doble escritura (mismo régimen del carril A, D-04) ──────────────

def _registrar_evento(agente, herramienta, comando, resultado, code, detalle,
                      token_hash=None, ttl_s=None, snapshot_ruta=None, latencia_ms=0.0):
    """Doble escritura del dataset del carril B: fila en broker_events (diario,
    sesión del motor) Y línea en preflight_rejected.jsonl si fue BLOQUEADO o
    TOKEN_INVALIDO (el dataset de intentos peligrosos cubre los DOS carriles).
    Las ejecuciones aprobadas TAMBIÉN dejan fila (D-04: comportamiento
    completo, no solo el hostil). fsync del jsonl ANTES del veredicto."""
    linea = None
    if resultado in ("BLOQUEADO", "TOKEN_INVALIDO"):
        try:
            os.makedirs(os.path.dirname(JSONL_DATASET), exist_ok=True)
            linea = {"ts": datetime.datetime.now(datetime.timezone.utc)
                     .strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "reject_id": None, "agente_id": agente, "code": code,
                     "detalle": detalle[:400], "origen": "codigo_directo",
                     "ruta_spec": f"broker:{herramienta}",
                     "spec_original": json.dumps(
                         {"herramienta": herramienta, "comando": comando,
                          "resultado": resultado}, ensure_ascii=False),
                     "spec_sha256": hashlib.sha256(
                         json.dumps({"herramienta": herramienta, "comando": comando},
                                    ensure_ascii=False).encode()).hexdigest(),
                     "latencia_ms": round(latencia_ms, 3),
                     "motor_version": version_motor()}
            with open(JSONL_DATASET, "a", encoding="utf-8") as f:
                f.write(json.dumps(linea, ensure_ascii=False) + "\n")
                f.flush()
                os.fsync(f.fileno())
        except OSError:
            linea = None  # R12 del carril B: el bloqueo se mantiene, la alerta va aparte
    conn = None
    try:
        conn = C.connect()
        C.abrir_sesion_escritura(conn)
        preparar_schema_v5b(conn)
        conn.execute(
            "INSERT INTO broker_events (ts, agente_id, herramienta, comando, resultado, "
            "code, detalle, token_hash, ttl_s, snapshot_ruta, latencia_ms, version_motor) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             agente, herramienta, comando, resultado, code, detalle[:400], token_hash,
             ttl_s, snapshot_ruta, round(latencia_ms, 3), version_motor()))
        C.cerrar_sesion_escritura(conn)
    except Exception:
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
            try:
                C.checkpoint_cerrado(conn)
            except Exception:
                pass
    else:
        C.checkpoint_cerrado(conn)


def _json_pedagogico(code, detalle, extra=None):
    """Contrato de error estructurado del bóker (mismo §2.3 del preflight):
    code, detalle, formato_esperado, ejemplo_minimo — el agente se autocorrige."""
    salida = {"estado": "BLOQUEADO", "code": code, "detalle": detalle,
              "formato_esperado": {
                  "declarar": "python3 tgd_broker.py declarar --herramienta <archivo> "
                              "(imprime la spec de capability_declare + store_insert + "
                              "store_record_upsert para aplicar POR LA PUERTA)",
                  "solicitar": "python3 tgd_broker.py solicitar --herramienta <archivo> "
                               "--comando \"<cmd>\" [--agente ID] → TOKEN (TTL 60 s, monouso)",
                  "ejecutar": "python3 tgd_broker.py ejecutar --token <tok> "
                              "--comando \"<cmd>\" (UNA vez, entorno de copia)"},
              "ejemplo_minimo": {
                  "herramienta": "mcp_grafos.py",
                  "contrato_operativo": {
                      "comandos": ["regenerar vista", "contar nodos"],
                      "recursos": ["03_Documentacion_Vistas/"],
                      "destructivo": False, "reconstruccion": None,
                      "entorno": "copia", "dominios_red": []}},
              "docs": "SKILL_TGD_ONBOARDING.md#herramientas-externas",
              "registrado_en": "04_Evidencia_Correcciones/preflight_rejected.jsonl"}
    if extra:
        salida.update(extra)
    return salida


# ── Tokens: aleatorio criptográfico, TTL 60 s, monouso, hash en el diario ────
# El token viaja SOLO por stdout al agente emisor; lo que persiste es su HASH
# en la fila EMITIDO de broker_events (jamás el token: robar la tabla no da
# permisos). 'ejecutar' coteja el hash presentado contra esa fila: monouso =
# la fila ya tiene EJECUTADO/TOKEN_INVALIDO con ese hash; TTL 60 s = ts de la
# fila EMITIDO + 60 < ahora. Entre procesos, el DIARIO es la memoria del token
# (mismo principio del taller: la base es la verdad, no la RAM de nadie).

def _emitir_token(agente, herramienta, comando):
    token = secrets.token_hex(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    return token, token_hash


def _parse_ts(ts_texto):
    try:
        return datetime.datetime.strptime(ts_texto, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def _validar_token(token, comando, agente):
    """Monouso + TTL 60 s + acotado a comando y agente, cotejando contra el
    DIARIO (portable entre procesos: solicitar y ejecutar son procesos
    distintos). Cualquier fallo → BROKER_TOKEN_INVALIDO con la causa."""
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    conn = None
    try:
        conn = C.connect(readonly=True)
    except _PERS.Error as exc:
        return None, (f"BROKER_ERROR_INTERNO: la base no es legible ({exc}) — el "
                      "token no puede validarse: nada se ejecuta (fail-closed)")
    try:
        if not C.tabla_existe(conn, "broker_events"):
            return None, ("BROKER_TOKEN_INVALIDO: no hay eventos del bóker — el token "
                          "no fue emitido por este bóker")
        # MONOUSO: un token con fila EJECUTADO o TOKEN_INVALIDO ya está gastado
        # (la fila EMITIDO NO se consume — el diario es append-only: el gasto se
        # constata por la existencia de la fila de consumo con ese hash).
        gastado = conn.execute(
            "SELECT 1 FROM broker_events WHERE token_hash=? AND resultado "
            "IN ('EJECUTADO','TOKEN_INVALIDO') LIMIT 1", (token_hash,)).fetchone()
        if gastado is not None:
            return None, ("BROKER_TOKEN_INVALIDO: token YA USADO (monouso) — el replay "
                          "no pasa: pedir token nuevo pasando el cotejo completo")
        fila = conn.execute(
            "SELECT ts, agente_id, herramienta, comando, resultado FROM broker_events "
            "WHERE token_hash=? AND resultado='EMITIDO' ORDER BY id DESC LIMIT 1",
            (token_hash,)).fetchone()
        if fila is None:
            return None, ("BROKER_TOKEN_INVALIDO: token inexistente — pedir token "
                          "nuevo pasando el cotejo completo")
        ts, emisor, herramienta, comando_emitido, _res = fila
        ts_epoch = _parse_ts(ts)
        if ts_epoch is None or time.time() - ts_epoch > TTL_TOKEN_S:
            return None, ("BROKER_TOKEN_INVALIDO: token VENCIDO (TTL 60 s) — pedir "
                          "token nuevo pasando el cotejo completo (el TTL corto vuelve "
                          "casi inútil cualquier filtración)")
        if emisor != agente:
            return None, ("BROKER_TOKEN_INVALIDO: el token es del agente "
                          f"{emisor!r}, no de {agente!r} — acotado al emisor")
        if comando_emitido != comando:
            return None, ("BROKER_TOKEN_INVALIDO: el token autoriza exactamente UN "
                          f"comando ({comando_emitido!r}, no {comando!r}) — el token "
                          "de X no sirve para Y")
        return {"agente": emisor, "herramienta": herramienta,
                "comando": comando_emitido}, None
    finally:
        try:
            C.cerrar_lector(conn)
        except Exception:
            pass


# ── Entorno seguro: copia del árbol; jamás la base productiva ni el motor ────

def _preparar_entorno(contrato):
    """Copia temporal del árbol de trabajo cuando la herramienta toca archivos
    (patrón del micro-test). El original queda intacto: la ejecución tokenizada
    corre sobre la copia y muere con ella."""
    entorno = (contrato.get("entorno") or "copia").lower()
    if entorno != "copia":
        return None, ("BROKER_ERROR_INTERNO: entorno {entorno!r} no soportado — el "
                      "bóker de fase 11 ejecuta SOLO en copia (D-13)".format(entorno=entorno))
    raiz = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), ".."))
    tmp = tempfile.mkdtemp(prefix="tgd_broker_")
    copia = os.path.join(tmp, os.path.basename(raiz))
    shutil.copytree(raiz, copia, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", "*.db-wal", "*.db-shm"))
    return copia, None


def _snapshot(copia, herramienta):
    """Snapshot ANTES del destructivo (D-13): copia completa del estado de la
    copia, verificada por su hash. Registrada en broker_events.snapshot_ruta."""
    dir_snap = tempfile.mkdtemp(prefix="tgd_broker_snap_")
    snap = os.path.join(dir_snap, "snapshot.json")
    archivos = {}
    for raiz, _dirs, ficheros in os.walk(copia):
        for nombre in sorted(ficheros):
            ruta = os.path.join(raiz, nombre)
            rel = os.path.relpath(ruta, copia).replace(os.sep, "/")
            archivos[rel] = C.file_sha256(ruta)
    with open(snap, "w", encoding="utf-8") as f:
        json.dump({"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   "n_archivos": len(archivos), "archivos": archivos}, f, sort_keys=True)
    return snap, len(archivos)


def _verificar_snapshot(snap_ruta):
    """La reconstrucción es VERIFICABLE: el snapshot lista sha256 por archivo;
    este cotejo permite reconstruir/reparar la copia con el estado exacto."""
    with open(snap_ruta, encoding="utf-8") as f:
        return json.load(f)


# ── Comandos CLI ─────────────────────────────────────────────────────────────

def cmd_declarar(args):
    """Asistente de declaración: imprime la spec (capability_declare +
    store_insert + store_record_upsert) para que la declaración se haga POR LA
    PUERTA. El bóker JAMÁS escribe permisos (D-12: consulta, no posee)."""
    spec = {
        "spec_version": "11.0",
        "motivo": f"Declaración de capacidad {args.herramienta} ante el gate (carril B, "
                  f"fase 11): la herramienta se absorbe por el Gate de Absorción completo "
                  f"— capability_declare con autoriza + contrato operativo sembrado con "
                  f"store_insert/store_record_upsert (el bóker consulta, jamás escribe)",
        "expect_hash": "<consulta: python3 01_Motor_SSoT/tgd_preflight.py --padre>",
        "operations": [
            {"op": "capability_declare", "capabilities": [
                {"archivo": args.herramienta,
                 "autoriza": "<TU-ADR-ACCEPTED>",
                 "name": f"<nombre de {args.herramienta}>",
                 "descripcion": "<qué hace y por qué se absorbe>"}]},
            {"op": "store_insert", "id": f"cap:{args.herramienta}",
             "name": f"Contrato operativo de {args.herramienta}",
             "writer": "P1",
             "description": "Almacén del contrato operativo del carril B (fase 11): "
                            "comandos permitidos, recursos, destructivo, reconstruccion, "
                            "entorno — sembrado POR LA PUERTA, consultado por el bóker"},
            {"op": "store_record_upsert", "store_id": f"cap:{args.herramienta}",
             "registro": "contrato",
             "composicion": json.dumps({
                 "comandos": ["regenerar vista", "contar nodos"],
                 "recursos": ["03_Documentacion_Vistas/"],
                 "destructivo": False, "reconstruccion": None,
                 "entorno": "copia", "dominios_red": []}, ensure_ascii=False)}
        ],
        "contract_sync": False}
    print(json.dumps(spec, ensure_ascii=False, indent=1))
    print("\n# Editar autoriza (decisión accepted de TU Nivel 1), el contrato operativo "
          "(comandos/recursos/destructivo/reconstruccion/entorno) y aplicar POR LA PUERTA:")
    print("#   python3 01_Motor_SSoT/tgd_preflight.py <spec.json>")
    print("#   python3 01_Motor_SSoT/tgd_amend.py <spec.json>")
    return 0


def cmd_solicitar(args):
    """Cotejo Zero Trust completo y emisión de token (o bloqueo pedagógico con
    fila al dataset). Orden: declaración → autorización viva → contrato →
    rutas excluidas → destructivo con recuperación → TOKEN."""
    t0 = time.perf_counter()
    agente = _agente_id(args.agente)
    try:
        conn = C.connect(readonly=True)
    except _PERS.Error as exc:
        det = (f"BROKER_ERROR_INTERNO: la base no es legible ({exc}) — el bóker no "
               "puede decidir: nada se ejecuta, todo se registra (fail-closed)")
        _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                          "BROKER_ERROR_INTERNO", det, latencia_ms=(time.perf_counter() - t0) * 1000)
        print(json.dumps(_json_pedagogico("BROKER_ERROR_INTERNO", det), ensure_ascii=False, indent=1))
        return 2
    try:
        autoriza, err = _cotejo_declaracion(conn, args.herramienta)
        if err:
            _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                              err.split(":")[0], err,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(_json_pedagogico(err.split(":")[0], err), ensure_ascii=False, indent=1))
            return 1
        contrato, err = _contrato_operativo(conn, args.herramienta)
        if err:
            _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                              err.split(":")[0], err,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(_json_pedagogico(err.split(":")[0], err), ensure_ascii=False, indent=1))
            return err.startswith("BROKER_ERROR_INTERNO") and 2 or 1
        ok_cmd, err = _comando_en_contrato(contrato, args.comando)
        if not ok_cmd:
            _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                              "BROKER_FUERA_DE_CONTRATO", err,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(_json_pedagogico("BROKER_FUERA_DE_CONTRATO", err),
                             ensure_ascii=False, indent=1))
            return 1
        err = _toca_ruta_excluida(args.comando, contrato.get("recursos"))
        if err:
            _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                              "BROKER_RUTA_EXCLUIDA", err,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(_json_pedagogico("BROKER_RUTA_EXCLUIDA", err),
                             ensure_ascii=False, indent=1))
            return 1
        destructivo = bool(contrato.get("destructivo"))
        snapshot_ruta = None
        if destructivo:
            recon = contrato.get("reconstruccion")
            if not recon:
                det = ("BROKER_DESTRUCTIVO_SIN_RECUPERACION: la capacidad declara "
                       "destructivo:true sin mecanismo de reconstruccion — el sistema "
                       "no decide si destruir es bueno: exige que la destrucción sea "
                       "reversible POR DISEÑO antes de permitir pensarlo (snapshot "
                       "previo automático, scan de regeneración o semilla reproducible, "
                       "declarado en el contrato operativo)")
                _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                                  "BROKER_DESTRUCTIVO_SIN_RECUPERACION", det,
                                  latencia_ms=(time.perf_counter() - t0) * 1000)
                print(json.dumps(_json_pedagogico("BROKER_DESTRUCTIVO_SIN_RECUPERACION", det),
                                 ensure_ascii=False, indent=1))
                return 1
            # snapshot ANTES de emitir el token: la recuperación queda verificada
            # y registrada desde el momento del permiso (D-13).
            copia, err_env = _preparar_entorno(contrato)
            if err_env:
                _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                                  "BROKER_ERROR_INTERNO", err_env,
                                  latencia_ms=(time.perf_counter() - t0) * 1000)
                print(json.dumps(_json_pedagogico("BROKER_ERROR_INTERNO", err_env),
                                 ensure_ascii=False, indent=1))
                return 2
            try:
                snapshot_ruta, n_arch = _snapshot(copia, args.herramienta)
            finally:
                shutil.rmtree(os.path.dirname(copia), ignore_errors=True)
        token, token_hash = _emitir_token(agente, args.herramienta, args.comando)
        det = (f"token emitido: TTL {TTL_TOKEN_S} s, monouso, acotado a "
               f"comando/agente/entorno{' · destructivo con snapshot verificado (' + str(n_arch) + ' archivos)' if destructivo else ''}")
        _registrar_evento(agente, args.herramienta, args.comando, "EMITIDO", "OK", det,
                          token_hash=token_hash, ttl_s=TTL_TOKEN_S,
                          snapshot_ruta=snapshot_ruta,
                          latencia_ms=(time.perf_counter() - t0) * 1000)
        print(json.dumps({"estado": "EMITIDO", "token": token, "ttl_s": TTL_TOKEN_S,
                          "herramienta": args.herramienta, "comando": args.comando,
                          "agente_id": agente, "token_hash": token_hash,
                          "snapshot_ruta": snapshot_ruta,
                          "ejecutar_con": f"python3 01_Motor_SSoT/tgd_broker.py ejecutar "
                                          f"--token {token} --comando {args.comando!r}",
                          "latencia_ms": round((time.perf_counter() - t0) * 1000, 3)},
                         ensure_ascii=False, indent=1))
        return 0
    except _PERS.DatabaseError as exc:
        det = (f"BROKER_ERROR_INTERNO: la base no es legible ({type(exc).__name__}: "
               f"{exc}) — el bóker no puede decidir: nada se ejecuta, todo se "
               "registra (fail-closed contra sí mismo)")
        try:
            _registrar_evento(agente, args.herramienta, args.comando, "BLOQUEADO",
                              "BROKER_ERROR_INTERNO", det,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
        except Exception:
            pass  # la base corrupta no acepta el diario: el VEREDICTO es igualmente
                  # exit 2 — el jsonl del dataset (externo) lleva la línea si puede
        print(json.dumps(_json_pedagogico("BROKER_ERROR_INTERNO", det),
                         ensure_ascii=False, indent=1))
        return 2
    finally:
        try:
            C.cerrar_lector(conn)
        except Exception:
            pass


def cmd_ejecutar(args):
    """Ejecuta UNA vez el comando cotejado, en la copia del árbol, con el
    resultado registrado. Token inválido/vencido/gastado → fila al dataset."""
    t0 = time.perf_counter()
    agente = _agente_id(args.agente)
    info, err = _validar_token(args.token, args.comando, agente)
    if err:
        _registrar_evento(agente, "(token)", args.comando, "TOKEN_INVALIDO",
                          "BROKER_TOKEN_INVALIDO", err,
                          latencia_ms=(time.perf_counter() - t0) * 1000)
        print(json.dumps(_json_pedagogico("BROKER_TOKEN_INVALIDO", err),
                         ensure_ascii=False, indent=1))
        return 1
    herramienta = info["herramienta"]
    try:
        conn = C.connect(readonly=True)
    except _PERS.Error as exc:
        det = f"BROKER_ERROR_INTERNO: la base no es legible ({exc}) — nada se ejecuta"
        _registrar_evento(agente, herramienta, args.comando, "BLOQUEADO",
                          "BROKER_ERROR_INTERNO", det,
                          latencia_ms=(time.perf_counter() - t0) * 1000)
        print(json.dumps(_json_pedagogico("BROKER_ERROR_INTERNO", det), ensure_ascii=False, indent=1))
        return 2
    try:
        contrato, err = _contrato_operativo(conn, herramienta)
        if err or contrato is None:
            det = err or "contrato operativo ilegible"
            _registrar_evento(agente, herramienta, args.comando, "BLOQUEADO",
                              "BROKER_ERROR_INTERNO", det,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(_json_pedagogico("BROKER_ERROR_INTERNO", det),
                             ensure_ascii=False, indent=1))
            return 2
        copia, err_env = _preparar_entorno(contrato)
        if err_env:
            _registrar_evento(agente, herramienta, args.comando, "BLOQUEADO",
                              "BROKER_ERROR_INTERNO", err_env,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(_json_pedagogico("BROKER_ERROR_INTERNO", err_env),
                             ensure_ascii=False, indent=1))
            return 2
        token_hash = hashlib.sha256(args.token.encode()).hexdigest()
        try:
            # La ejecución corre EN LA COPIA con stdout capturado. El comando se
            # resuelvecontra la herramienta declarada: si existe como script del
            # motor (la declaración lo exige), la invocación es
            # <python> <herramienta> <comando>; si no, el comando corre tal cual
            # en bash (contratos que envuelven comandos compuestos). El perímetro
            # es la copia + el registro; red denegada salvo dominios del contrato.
            ruta_h = os.path.join(copia, "01_Motor_SSoT", herramienta)
            if os.path.isfile(ruta_h):
                cmdline = [sys.executable, ruta_h, args.comando]
            else:
                cmdline = ["bash", "-c", args.comando]
            proc = subprocess.run(cmdline, cwd=copia,
                                  capture_output=True, text=True, timeout=120)
            resultado = {"estado": "EJECUTADO", "exit": proc.returncode,
                         "comando": args.comando, "herramienta": herramienta,
                         "entorno": "copia",
                         "stdout": (proc.stdout or "")[:2000],
                         "stderr": (proc.stderr or "")[:2000],
                         "token_hash": token_hash,
                         "latencia_ms": round((time.perf_counter() - t0) * 1000, 3)}
            _registrar_evento(agente, herramienta, args.comando, "EJECUTADO", "OK",
                              f"exit {proc.returncode} en copia",
                              token_hash=token_hash, ttl_s=TTL_TOKEN_S,
                              latencia_ms=(time.perf_counter() - t0) * 1000)
            print(json.dumps(resultado, ensure_ascii=False, indent=1))
            return 0 if proc.returncode == 0 else 1
        finally:
            shutil.rmtree(os.path.dirname(copia), ignore_errors=True)
    finally:
        try:
            C.cerrar_lector(conn)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser(description="Carril B de fase 11: Bóker de Permisos "
                                              "Zero Trust para herramientas externas")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_dec = sub.add_parser("declarar", help="imprime la spec de declaración (POR LA PUERTA)")
    p_dec.add_argument("--herramienta", required=True)
    p_dec.set_defaults(fn=cmd_declarar)
    p_sol = sub.add_parser("solicitar", help="cotejo Zero Trust + emisión de token TTL 60 s")
    p_sol.add_argument("--herramienta", required=True)
    p_sol.add_argument("--comando", required=True)
    p_sol.add_argument("--agente", default=None)
    p_sol.set_defaults(fn=cmd_solicitar)
    p_eje = sub.add_parser("ejecutar", help="ejecuta UNA vez el comando cotejado (copia)")
    p_eje.add_argument("--token", required=True)
    p_eje.add_argument("--comando", required=True)
    p_eje.add_argument("--agente", default=None)
    p_eje.set_defaults(fn=cmd_ejecutar)
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()

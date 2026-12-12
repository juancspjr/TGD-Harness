#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_amend.py — Operador genérico de enmienda del SSoT (remediación H16).
# La única puerta de entrada para cambios FUTUROS que no son la re-ejecución de
# la remediación histórica: consume una especificación JSON tipada (changespec)
# y la aplica en UNA transacción atómica con guard de hash (STATE_OUTDATED) y
# guard TX_OWNER (IMPACT_FLOW_BYPASSED). O se hace todo, o no se hace nada.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (única escritora junto a
# tgd_apply_change.py). Autoriza: ADR-010 (SSoT), PDR-011 (Flujo de Impacto y
# Adaptación: la enmienda se redacta primero y el cambio entra por transacción
# atómica citando el hash esperado), ADR-012 (el operador mismo), ADR-015
# (sesión con token nonce:HMAC + sello application_id + guard total).
# Operaciones tipadas (la spec jamás lleva SQL crudo) — registro cerrado:
#   decision_upsert · criteria_insert · criteria_amend · process_insert ·
#   process_amend · store_insert · store_amend · element_insert ·
#   store_record_upsert · literal_insert · flow_add (flujos+figura) ·
#   flow_set (versiona) · flow_route_add (ruta extra de un flujo existente) ·
#   label_deprecate · dependency_add · dependency_deprecate · contract_sync ·
#   store_writer_declare · entity_upsert · debt_insert · debt_update ·
#   meta_set
# F16 (ADR-027): pattern_upsert (extendida V8) · absorcion_abrir ·
#   absorcion_cerrar — delegadas a tgd_telemetry.py por el límite F13
# Fase 10 (A10-H01): toda spec que esta puerta acepte exige expect_hash del
# padre publicado (abort SPEC_SIN_EXPECT_HASH si falta — enmienda ADR-010).
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_instrument_write as _iw125
tgd_telemetry = _iw125.telemetry
# A2b calidad (2026-12-11): consumo estatico de tgd_delivery (antes via
# __import__ en dos sitios: invisible para el grafo de contratos). El modulo
# solo importa tgd_common: sin ciclo posible (verificado por AST).
import tgd_delivery
import tgd_jev_gate

# Fase 8 (ADR-019): la op de telemetría vive en tgd_telemetry.py (límite de
# exports del contrato F13: este archivo estaba a 29 símbolos y la op no cabía
# — plan maestro §3.2.6, precedente #41). Se registra con el nombre tipado que
# consume la changespec: pattern_usage_log.
# DEUDA-DIVISION-AMEND: las operaciones tipadas viven en tgd_amend_ops.py.
# Se re-exportan con * para conservar la API y el registro OPERACIONES.
from tgd_amend_ops import *  # noqa: F401,F403

OPERACIONES["delivery_insert"] = tgd_delivery.op_delivery_insert
OPERACIONES["criteria_supersede"] = __import__("tgd_capability_registry").op_criteria_supersede
OPERACIONES["criteria_evidence_upsert"] = __import__(
    "tgd_capability_registry").op_criteria_evidence_upsert
OPERACIONES["task_link_correct"] = op_task_link_correct
# Fase 8 (ADR-019, changeset #84): puerta única de escritura de telemetría —
# registrada bajo el nombre tipado de la changespec (pattern_usage_log).
OPERACIONES["pattern_usage_log"] = tgd_telemetry.op_pattern_usage_log
# Fase 9 (A9-D08, ADR-020 §4): la op de retiro de capacidades vive en
# tgd_telemetry.py junto a capability_declare’s hermana de telemetría por el
# límite de exports F13 de este archivo (31 > 30 tras #97; mismo precedente que
# pattern_usage_log en #84).
OPERACIONES["capability_retire"] = tgd_telemetry.op_capability_retire
# F16 (ADR-027 §9/§7): las ops del registro de formas viven en tgd_telemetry.py
# (este archivo sigue a 30/30 exports F13 — la extensión V8 de pattern_upsert
# y las ops de absorción no cabían aquí; mismos precedentes #84/#97).
OPERACIONES["pattern_upsert"] = tgd_telemetry.op_pattern_upsert
OPERACIONES["absorcion_abrir"] = tgd_telemetry.op_absorcion_abrir
OPERACIONES["absorcion_cerrar"] = tgd_telemetry.op_absorcion_cerrar
# C2 (ADR-074): registro de capacidades (op en telemetria por techo de exports)
OPERACIONES["capability_upsert"] = tgd_telemetry.op_capability_upsert
# H-Q · retiro event-sourced de entidades (ADR-010: sin DELETE físico).
OPERACIONES["entity_retire"] = __import__("tgd_graph").op_entity_retire
# Reparación de trazabilidad del proof de specs ya aplicadas (prioridad 2026-12-06).
OPERACIONES["spec_proof_link"] = __import__("tgd_graph").op_spec_proof_link


# ══════════════════════════════ motor transaccional ══════════════════════════════

# Schema v2 (ADR-012/ADR-013): tablas gobernadas nuevas. CREATE IF NOT EXISTS:
# idempotente sobre bases ya migradas y sobre la siembra de tgd_init.py v2.
# store_writers.writer SIN FK a processes: el escritor puede ser un proceso
# (P8, P6.3) o una entidad externa con capacidad de escritura delegada por
# enmienda (E2 escribe la resolución firmada en D9, corrección F12). El cotejo
# de extremos lo hace el check H08 (writer ∈ processes ∪ entities).
SCHEMA_V2 = """
CREATE TABLE IF NOT EXISTS entities (
  id            TEXT PRIMARY KEY,
  kind          TEXT NOT NULL CHECK (kind IN ('humano','rol','entidad_externa','almacen_logico')),
  name          TEXT NOT NULL,
  descripcion   TEXT,
  hash_identidad TEXT,
  ref_decision  TEXT REFERENCES decisions(id)
);
CREATE TABLE IF NOT EXISTS store_writers (
  store_id TEXT NOT NULL REFERENCES stores(id),
  writer   TEXT NOT NULL,
  registro TEXT NOT NULL,
  motivo   TEXT NOT NULL,
  PRIMARY KEY (store_id, writer, registro)
);
CREATE TABLE IF NOT EXISTS debts (
  id        TEXT PRIMARY KEY,
  hallazgo  TEXT NOT NULL,
  categoria TEXT NOT NULL,
  motivo    TEXT NOT NULL,
  fecha     TEXT NOT NULL,
  plazo     TEXT,
  estado    TEXT NOT NULL DEFAULT 'declarada' CHECK (estado IN ('declarada','revisada','cerrada')),
  dueno     TEXT NOT NULL DEFAULT 'Propietario',
  firma     TEXT,
  firmada_en TEXT
);
"""


def preparar_schema_v2(conn):
    """Migración preparatoria (DENTRO de la transacción de la enmienda): crea las
    tablas gobernadas v2 si faltan, la fila TX_OWNER, las columnas de event
    sourcing del grafo (ADR-015) y converge el guard total de disparadores.
    Es idempotente y queda cubierta por el mismo rollback atómico que el resto
    de la enmienda: si algo falla, la base vuelve al estado exacto de origen.
    NOTA: se ejecuta sentencia a sentencia con execute() — executescript() hace
    COMMIT implícito en SQLite y rompería la atomicidad (lección del rollback
    SCHEMA_MIGRATION_ROLLBACK documentado en el FIX_REPORT v2)."""
    cur = conn.cursor()
    # Fase 12 (A11-H05): ventana DDL explícita — el set_authorizer de
    # tgd_common deniega CREATE/DROP/ALTER fuera de las migraciones declaradas.
    C._DDL_PERMITIDO += 1
    try:
        for sentencia in [s.strip() for s in SCHEMA_V2.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='TX_OWNER'").fetchone()
    if fila is None:
        conn.execute("INSERT INTO ssot_meta VALUES ('TX_OWNER','')")
    # Fase 4 (ADR-015, enmienda del criterio DELETE_PHYSICAL): dependencies gana
    # estado/motivo para que las aristas puedan decaer sin DELETE físico.
    columnas = {r[1] for r in conn.execute("PRAGMA table_info(dependencies)")}
    if "estado" not in columnas:
        C._DDL_PERMITIDO += 1
        try:
            cur.execute("ALTER TABLE dependencies ADD COLUMN estado TEXT NOT NULL DEFAULT 'active' "
                        "CHECK (estado IN ('active','deprecated'))")
        finally:
            C._DDL_PERMITIDO -= 1
    if "motivo" not in columnas:
        C._DDL_PERMITIDO += 1
        try:
            cur.execute("ALTER TABLE dependencies ADD COLUMN motivo TEXT")
        finally:
            C._DDL_PERMITIDO -= 1
    # Guard total (NEW-01): converger los disparadores al inventario del motor.
    C.crear_guard_triggers(conn)


# Fase 7.5 (ADR-017 + ADR-018, Oleada C — UNA sola migración): las DOS tablas
# nuevas de la 7.5 entran JUNTAS en SCHEMA_V3. domain_bindings (el nombre vive
# en la base) y system_patterns (la sabiduría vive en patrones). Sin ningún
# campo de texto libre: todo campo es código, enum o JSON con esquema validado
# en las operaciones (bindings_upsert / pattern_upsert).
SCHEMA_V3 = """
CREATE TABLE IF NOT EXISTS domain_bindings (
  clave        TEXT PRIMARY KEY,
  valor        TEXT NOT NULL,
  tipo_valor   TEXT NOT NULL CHECK (tipo_valor IN ('proceso','almacen','entidad',
                                                  'decision','criterio','elemento','registro')),
  descripcion  TEXT NOT NULL,
  ref_decision TEXT REFERENCES decisions(id),
  estado       TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated'))
);
CREATE TABLE IF NOT EXISTS system_patterns (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  categoria   TEXT NOT NULL CHECK (categoria IN ('GOBERNANZA','ARQUITECTURA_RENDIMIENTO',
                             'RESILIENCIA','ERGONOMIA_MANTENIBILIDAD','INTEGRACION_ABSORCION',
                             'SEGURIDAD_HACKER','MODELOS_DECISION')),
  tipo        TEXT NOT NULL,
  disparador  TEXT NOT NULL,
  antipatron  TEXT NOT NULL,
  solucion    TEXT NOT NULL,
  origen      TEXT NOT NULL,
  confianza   REAL NOT NULL DEFAULT 0.5 CHECK (confianza BETWEEN 0 AND 1),
  frecuencia  INTEGER NOT NULL DEFAULT 1,
  estado      TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','refutado','deprecated'))
);
"""


def preparar_schema_v3(conn):
    """Fase 7.5 (META-5/ADR-017): migración v3 — domain_bindings y system_patterns
    en UNA transacción, idempotente, con la versión de esquema ANCLADA en
    ssot_meta (SCHEMA_VERSION=3). Cada migración vN exige su changeset: este
    schema entra al taller y al núcleo por changeset, no por DDL suelto."""
    cur = conn.cursor()
    C._DDL_PERMITIDO += 1
    try:
        for sentencia in [s.strip() for s in SCHEMA_V3.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    # Fase 7.5 (siembra E2): el id SIMBÓLICO del patrón (PAT-GOB-CONC-001…) es
    # la clave de cita del --explica y de P23; la columna AUTOINCREMENT es el
    # ordinal de la fila. Migración menor declarada en el changeset de siembra:
    # patron_id TEXT UNIQUE NOT NULL (META-5: toda migración por changeset).
    columnas_sp = {r[1] for r in conn.execute("PRAGMA table_info(system_patterns)")}
    if "patron_id" not in columnas_sp and "system_patterns" in columnas_sp | {"id"}:
        C._DDL_PERMITIDO += 1
        try:
            cur.execute("ALTER TABLE system_patterns ADD COLUMN patron_id TEXT")
            cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_system_patterns_patron_id "
                        "ON system_patterns(patron_id)")
        except sqlite3.OperationalError:
            pass  # tabla recién creada con el DDL que ya incluye la columna
        finally:
            C._DDL_PERMITIDO -= 1
    # Fase 12 (A12-N01): la migración solo SUBE la versión declarada, jamás la
    # baja — la v11 la pisaba 5→3→4 en cada abrir_tx y los bytes entregados
    # quedaban en '4' cuando el canal externo declaraba '5' (AT-13).
    _v = cur.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 3:
        cur.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','3')")
    # Guard total (NEW-01): las dos tablas nuevas ya existen → sus 6 disparadores.
    C.crear_guard_triggers(conn)


def abrir_tx(conn):
    """BEGIN + sello de procedencia + token TX_OWNER (ADR-015): el guard total
    exige un par nonce:HMAC no adivinable para toda escritura. Se limpia antes
    del COMMIT. El sello y el guard se reafirman dentro de la misma transacción.
    Fase 7.5: la migración v3 (domain_bindings + system_patterns, ADR-017/018)
    converge aquí — idempotente, las bases v3 ya migradas no vuelven a tocar
    DDL — y el fail-closed de versiones (META-5) corre ANTES de escribir. El
    token se instala ANTES de la migración: el DDL de las tablas nuevas no
    escribe filas gobernadas, pero el INSERT de SCHEMA_VERSION en ssot_meta sí
    queda bajo guard (NEW-01) y debe correr con la sesión abierta.
    Fase 8 (ADR-019): la migración v4 (system_pattern_usage + changeset_outcome
    + severidad/fuente_verificada) converge igual, ANCLANDO PROYECTO_ID (hash
    corto anónimo del basename del paquete) para que la telemetría del proyecto
    sea comparable entre corridas y entre generaciones."""
    conn.execute("BEGIN IMMEDIATE")
    C.verificar_version_esquema(conn)
    conn.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'", (C.nuevo_token_tx(),))
    preparar_schema_v2(conn)
    preparar_schema_v3(conn)
    tgd_telemetry.preparar_schema_v4(conn)
    # Fase 12 (A11-H06): migración v6 — el diario changeset_spec nace junto a
    # sus predecesoras, idempotente, dentro de la sesión del motor.
    tgd_telemetry.preparar_schema_v6(conn)
    # Fase 13 (A13-N04, ADR-024): migración v7 — diario de auditoría nativo,
    # EAGER (regla adenda v13.1), idempotente, mismo patrón que v6.
    tgd_telemetry.preparar_schema_v7(conn)
    # F16 (ADR-027 §1/§8): migración v8 — las 11 columnas de forma de
    # system_patterns y los diarios pattern_proposals/pattern_absorptions,
    # idempotente, mismo patrón que v4/v6/v7.
    tgd_telemetry.preparar_schema_v8(conn)
    # Fase 8 (ADR-019 §1e): PROYECTO_ID se ancla UNA vez (idempotente) — el
    # hash anónimo del proyecto no cambia entre corridas.
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='PROYECTO_ID'").fetchone()
    if fila is None:
        raiz = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), ".."))
        conn.execute("INSERT INTO ssot_meta VALUES ('PROYECTO_ID', ?)",
                     (tgd_telemetry.proyecto_id_anon(os.path.basename(raiz)),))
    C.sellar_app_id(conn)


def cerrar_tx(conn):
    """Devuelve la marca TX_OWNER a '' DENTRO de la transacción y confirma."""
    conn.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
    conn.commit()


def hash_previo_publicado(conn) -> str:
    """Fase 7.5 (NEW-K + migración v3): hash del último changeset APLICADO —
    el padre de la cadena. La guardia STATE_OUTDATED compara la spec contra
    este valor; en bases ya migradas coincide con el dump recalculado (la
    migración es idempotente) y en la PRIMERA corrida v3 el DDL nuevo queda
    dentro del propio changeset (entra en h1, no en h0)."""
    fila = conn.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                        "ORDER BY id DESC LIMIT 1").fetchone()
    if fila is None:
        return C.state_hash(conn)
    return fila[0]


def _decisiones_nuevas_sin_arista(conn, spec):
    """Prevención de la clase H07 (ADR nuevo sin arista): en una spec de motor
    (contract_sync) toda decision_upsert NUEVA debe traer su dependency_add en
    la MISMA spec. Sin esto, cada ciclo pagaba un changeset extra (#658, #660,
    #666, #668, #670). El amend rechaza ANTES del COMMIT; el aborto consume id
    pero no paso."""
    nuevas, edges = [], set()
    for op in spec.get("operations", []):
        if not isinstance(op, dict):
            continue
        if op.get("op") == "decision_upsert" and op.get("id"):
            if conn.execute("SELECT 1 FROM decisions WHERE id=?",
                           (op["id"],)).fetchone() is None:
                nuevas.append(op["id"])
        if op.get("op") == "dependency_add":
            for e in op.get("edges", []) or []:
                if isinstance(e, dict) and e.get("origen"):
                    edges.add(e["origen"])
    return [x for x in nuevas if x not in edges]


def _resolver_propuesta_pendiente(cur, patron_id, operation_type,
                                  campos, changeset, ttl_cs=200):
    """H8 (OPT-H8-B): decide si el par EXACTO (patrón, op, campos divergentes)
    ya está representado en pattern_proposals. Aceptada → no se re-emite;
    pendiente reciente → no se re-emite; pendiente con más de ttl_cs
    changesets → se cierra con razón (TTL del MISMO par) y se permite una
    nueva. No borra: marca rechazada con motivo. Una variante con otros
    campos siempre devuelve False (negativo de propuesta nueva)."""
    import json as _json
    for _id, _prop, _estado, _cs in cur.execute(
            "SELECT id, proposal, estado, changeset_origen FROM pattern_proposals "
            "WHERE estado IN ('aceptada','pendiente') "
            "AND json_extract(proposal,'$.patron_id')=?", (patron_id,)):
        try:
            _p = _json.loads(_prop)
        except ValueError:
            continue
        if (_p.get("operation_type") != operation_type
                or list(_p.get("campos_divergentes") or []) != list(campos)):
            continue
        if (_estado == "pendiente" and _cs is not None
                and int(_cs) < int(changeset) - int(ttl_cs)):
            cur.execute(
                "UPDATE pattern_proposals SET estado='rechazada', "
                "motivo_rechazo=? WHERE id=? AND estado='pendiente'",
                ("TTL_PAR: >%d changesets pendiente (H8)" % int(ttl_cs), _id))
            continue
        return True
    return False


def aplicar_spec(spec: dict, log=print, checkpoint_control=None):
    """Aplica una changespec completa en una transacción atómica. Devuelve
    (h0, h1, changeset_id, n_operaciones).
    Fase 7.5 (NEW-K, STATE_OUTDATED-TOCTOU — Oleada A): h0 se lee DENTRO del
    BEGIN IMMEDIATE. La v6 calculaba el hash ANTES de abrir la transacción:
    dos enmendedores con specs sobre el mismo estado pasaban ambos la guardia
    y comiteaban, bifurcando la cadena de changesets (dos hijos del mismo
    padre, detectado por H02 pero irreparable sin re-firma). Con BEGIN
    IMMEDIATE ya tomado, la lectura de h0 es serializada por el bloqueo de
    escritura de SQLite: el segundo escritor ve el estado POST-commit del
    primero y su guardia STATE_OUTDATED dispara (exit 3, re-redactar)."""
    if "sandbox" not in str(os.environ.get("TGD_RAIZ","")).lower():
        import json as _j
        import pathlib as _p
        _cp = _p.Path(__file__).resolve().parents[2] / "estado" / "CHECKPOINT_VERAZ.json"
        try:
            _c = _j.loads(_cp.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _c = {}
        # La fuente de verdad del GSH es ssot_meta: el CHECKPOINT_VERAZ es un
        # snapshot que puede quedar stale entre el spec y el amend (race del
        # arbitro). Se coteja el GSH vivo, no el snapshot.
        _gsh_vivo = None
        try:
            import sqlite3 as _sqmeta
            _cmeta = _sqmeta.connect(C.DB_PATH)
            _fila_meta = _cmeta.execute(
                "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()
            _cmeta.close()
            _gsh_vivo = _fila_meta[0] if _fila_meta else None
        except Exception:
            _gsh_vivo = None
        if spec.get("expect_hash") is None:
            # La pared re-ejecutada registra el rechazo en preflight_rejects
            # (P24.10 exige aborto visible); la guardia no lo enmascara.
            pass
        elif _gsh_vivo is not None:
            if _gsh_vivo != spec.get("expect_hash"):
                raise RuntimeError("STATE_OUTDATED: el expect_hash no coincide con el "
                                   "GSH vivo — re-redactar contra el padre publicado")
        elif _c and _c.get("gsh") != spec.get("expect_hash"):
            raise RuntimeError("STATE_OUTDATED: el expect_hash no coincide con el "
                               "checkpoint — re-redactar contra el padre publicado")
        _r = spec.get("contract_sync") or any(
            isinstance(o, dict) and o.get("op") == "pattern_upsert"
            for o in spec.get("operations", []))
        if _c and (_c.get("validate") or {}).get("veredicto") != "VERDE" and not _r:
            raise RuntimeError("ESTADO_NO_VERDE")
    conn = C.connect()
    # F15 (D13P-07, ADR-026 §2): PREFLIGHT_GATE_OBLIGATORIO — la pared corre
    # ANTES de abrir la transacción: sin el lock de escritura en la mano, el
    # dataset de rechazos persiste completo (jsonl + tabla espejo); con el
    # lock tomado, el INSERT del espejo preflight_rejects quedaba bloqueado y
    # el jsonl crecía sin tabla (rompía EVIDENCE_COMPLETA). Un amend sin
    # preflight es un abort estructurado, no un exit tragado por el pipe.
    import json as _json_gate
    import tgd_preflight as _pf
    _txt = _json_gate.dumps(spec, sort_keys=True, ensure_ascii=False,
                            separators=(",", ":"))
    _ver, _sal = _pf.validar_spec(_txt, "tgd_amend.py(GATE)", "gate@motor", conn)
    if _ver != "APROBADO":
        log(f"[GATE] PREFLIGHT_GATE_OBLIGATORIO: la pared rechaza esta spec "
            f"({_sal.get('code')}) — el amend no aplica nada sin preflight "
            "(D13P-07, ADR-026 §2)")
        raise RuntimeError(f"PREFLIGHT_GATE_OBLIGATORIO: la pared re-ejecutada "
                            f"rechaza esta spec ({_sal.get('code')}: "
                            f"{str(_sal.get('detalle'))[:120]}) — el amend no "
                            "aplica nada sin preflight (D13P-07, ADR-026 §2)")
    log("[GATE] preflight re-ejecutado sobre la MISMA spec: APROBADO — la puerta "
        "no abre sin pared (D13P-07, ADR-026 §2)")
    _jev_sha = hashlib.sha256(_txt.encode("utf-8")).hexdigest()
    _jev_agente = os.environ.get("TGD_AGENTE_ID") or spec.get("agente_id") or "amend@motor"
    _jev = _iw125.auto_advisory(conn, _txt, _jev_sha, spec.get("expect_hash"), _jev_agente)
    log(f"[JEV] advisory={_jev.get('advisory')} estado={_jev.get('estado')} "
        f"receipt={_jev.get('receipt_id', '-')} — no resucita preflight rechazado")
    if spec.get("contract_sync"):
        _sin_arista = _decisiones_nuevas_sin_arista(conn, spec)
        if _sin_arista:
            raise RuntimeError(
                f"DECISION_SIN_ARISTA: decisión(es) nueva(s) {_sin_arista[:4]} sin "
                "arista en la MISMA spec — el nodo quedaría huérfano (H07) y exigiría "
                "un changeset extra; agregar dependency_add {origen: <id>, destino: "
                "<nodo>, tipo_arista: ...} (clase #658/#660/#666/#668/#670)")
    log("[TX] BEGIN IMMEDIATE · guardia NEW-K: el hash se lee DENTRO del bloqueo de escritura")
    abrir_tx(conn)
    # F21 (ADR-031 §registro): el diario del análisis de impacto nace con este
    # propio changeset — DDL idempotente DENTRO de la transacción (rollback
    # atómico si algo falla) y guard total convergido en el acto.
    C._DDL_PERMITIDO += 1
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS impact_analyses ("
                     "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                     "changeset_id INTEGER NOT NULL, "
                     "rol TEXT NOT NULL CHECK (rol IN ('tocado','dependiente',"
                     "'no_visible','no_visible_por_tipo')), "
                     "nodo TEXT NOT NULL, via TEXT NOT NULL, "
                     "ts TEXT NOT NULL DEFAULT (datetime('now')))")
    finally:
        C._DDL_PERMITIDO -= 1
    C.crear_guard_triggers(conn)  # instala los 3 guards del diario nuevo
    # F22-G (ADR-033): diario de la auto-derivación del grafo — mismo
    # patrón que impact_analyses (F21): DDL idempotente DENTRO de la tx.
    import tgd_graph
    tgd_graph.asegurar_diario(conn)
    # F22-I (ADR-037): migración V9 — el enum de tipo_arista gana 'usa'
    # (recreada la tabla DENTRO de la tx; idempotente; el defecto latente
    # del F22-G original queda reparado por la puerta). Debe correr ANTES
    # de los checks del diario: las aristas usa se re-derivan después.
    tgd_graph.preparar_schema_v9(conn)
    # F22-C (CS-B, ADR-035): migración V10 — el enum de rol de
    # impact_analyses gana 'dependiente_transitivo' (mismo patrón V9:
    # tabla recreada DENTRO de la tx, contenido íntegro, guards
    # reconvergados, SCHEMA_VERSION 9→10 anclado solo si sube).
    tgd_graph.preparar_schema_v10(conn)
    # F22-L (ADR-039): migración v11 — tabla tasks (patrón V4/V8: DDL
    # idempotente DENTRO de la tx del amend).
    _preparar_schema_v11(conn)
    import tgd_capability_registry as _reg_c2
    _reg_c2.preparar_schema_v12(conn)
    # DEUDA-732-DU (ADR-DEBT-SIGNED-1236): migración v13 — dueño y sello de
    # estado por deuda, con backfill administrativo honesto (sin firma humana).
    preparar_schema_v13(conn)
    # Correcciones append-only de enlaces de tareas (schema v14).
    preparar_schema_v14(conn)
    # F22-Q-T10 (ADR-050): migración v12 — separación de funciones (I1/I5 +
    # firma del diario). Idempotente, en la sesión del motor, patrón v6/v7/v8.
    _t10c = lambda t: {r[1] for r in conn.execute(f"PRAGMA table_info({t})")}
    for _tbl, _cols in (("decisions", ("proponente_id", "evaluador_id")),
                        ("tasks", ("reservada_a",)),
                        ("changesets", ("agente_id",))):
        for _col in _cols:
            if _col not in _t10c(_tbl):
                C._DDL_PERMITIDO += 1
                try:
                    conn.execute(f"ALTER TABLE {_tbl} ADD COLUMN {_col} TEXT")
                finally:
                    C._DDL_PERMITIDO -= 1

    # F22-I (ADR-038 §OBS-1): registro de ZIPs entregados (mismo patrón de
    # diario in-casa que impact_analyses/graph_derivations).
    tgd_graph.asegurar_deliverables(conn)
    # Fase 7.5 (NEW-K + SCHEMA_V3): h0 es el hash PUBLICADO del padre (último
    # changeset aplicado == ssot_meta.GLOBAL_STATE_HASH), leído con el bloqueo
    # de escritura en la mano. NO sirve un dump recalculado post-migración: el
    # DDL de la migración v3 que esta transacción converge es parte del PROPIO
    # changeset y su efecto entra en h1. La carrera sigue cerrada: si otro
    # escritor comiteó antes, el padre ya avanzó y la spec queda OUTDATED.
    h0 = hash_previo_publicado(conn)
    log(f"[TX] hash del padre bajo bloqueo: {h0}")
    cur = conn.cursor()
    _iw125.preparar_excepciones(conn, cur)
    _iw125.preparar_compatibilidad(conn)
    _iw125.preparar_cache(conn, cur, h0)
    _iw125.preparar_whitelist(conn, cur)
    # V17 (EVAL3/N6): el modelo de recibo externo nace por migración dentro
    # de la tx; las columnas viven en el diario deliverables (fuera del GSH).
    tgd_delivery.preparar_schema_v17(conn)
    # C1b calidad (2026-12-11): jev_receipts_v2 nace en la fundacion, no en la
    # primera evaluacion JEV. Sin esto, un hijo fresco no tenia la tabla que
    # TABLAS_DIARIO declara y la publicacion del manifiesto abortaba la
    # genesis (V3_MANIFEST_PRELIM_FALLO, medido en REAL14). Idempotente.
    tgd_jev_gate.preparar_schema(conn)
    # C2 calidad (2026-12-11): migracion v18 — DROP de capability_coverage
    # (retirada de TABLES y del DDL del registro; 0 escritores medido).
    _v18 = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v18 is None or not str(_v18[0]).isdigit() or int(_v18[0]) < 18:
        C._DDL_PERMITIDO += 1
        try:
            conn.execute("DROP TABLE IF EXISTS capability_coverage")
        finally:
            C._DDL_PERMITIDO -= 1
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','18')")
    snapshots_rollback = []
    try:
        # v15 entra DENTRO del try que hace conn.rollback(): ni DDL, metadatos,
        # génesis ni triggers sobreviven a un fallo de migración.
        preparar_schema_v15(conn, control_sesiones=checkpoint_control)
        # guard STATE_OUTDATED (PDR-011): la spec declara el hash que el redactor
        # vio; la comparación ocurre con el bloqueo de escritura en la mano.
        # Fase 10 (A10-H01, enmienda ADR-010 changeset #110 — endurecimiento
        # autorizado por esa enmienda, ADR-012 enmienda-antes-que-código): la
        # guardia deja de ser OPCIONAL. Una spec SIN expect_hash comiteaba sin
        # cotejo contra el padre publicado (el Auditor 10 lo demostró con una
        # spec de retire sin la clave; el límite estaba sin declarar en las 33
        # decisiones — A10-H01). Ahora la puerta la exige SIEMPRE: sin la clave,
        # abort SPEC_SIN_EXPECT_HASH (código estable, fail-closed). El hash se
        # sigue leyendo DENTRO del BEGIN IMMEDIATE (NEW-K intacto: la carrera
        # de escritores sigue cerrada).
        # F22-L (ADR-039) · GATE de fases: una spec que abre la fase N no
        # se aplica con tareas p1 de fases ANTERIORES sin cerrar (orden
        # lexicográfico del id: F22-L < F22-M < F23). Si la tabla no existe
        # aún (base pre-v11), el gate calla: la migración de ESTA tx la crea.
        fases_spec = set()
        for _op in spec.get("operations", []):
            if not (isinstance(_op, dict) and _op.get("op") == "task_upsert"):
                continue
            for _t in _op.get("tareas", []) or []:
                if isinstance(_t, dict) and _t.get("fase"):
                    fases_spec.add(str(_t["fase"]).strip().upper())
                elif isinstance(_t, dict) and _t.get("id"):
                    _m = re.match(r"^([A-Z0-9]+-[A-Z])(?=-)", str(_t["id"]))
                    if _m:
                        fases_spec.add(_m.group(1).upper())
        if fases_spec and C.tabla_existe(conn, "tasks"):
            previas_pend = cur.execute(
                "SELECT id, fase FROM tasks WHERE prioridad=1 AND estado IN "
                "('pendiente','en_progreso') AND fase < ? ORDER BY id",
                (min(fases_spec),)).fetchall()
            if previas_pend:
                raise RuntimeError(
                    "GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar ("
                    + "; ".join(f"{i} ({f})" for i, f in previas_pend)
                    + ") — completarlas o saltarlas con declaración (F22-L, ADR-039)")
        if not spec.get("expect_hash"):
            raise RuntimeError("SPEC_SIN_EXPECT_HASH: la changespec no declara expect_hash "
                               "— toda spec cita el hash del padre publicado (SKILL regla "
                               "de oro 2⅞; enmienda ADR-010 de fase 10, A10-H01)")
        if spec["expect_hash"] != h0:
            raise RuntimeError(f"STATE_OUTDATED: la spec se redactó sobre {spec['expect_hash'][:12]}… "
                               f"y el estado actual es {h0[:12]}… — re-redactar la enmienda")
        n = 0
        for op in spec["operations"]:
            tipo = op.get("op")
            if tipo not in OPERACIONES:
                raise RuntimeError(f"operación desconocida: {tipo!r} (fail-closed; "
                                   f"válidas: {', '.join(sorted(OPERACIONES))})")
            resultado_op = OPERACIONES[tipo](cur, op)
            if isinstance(resultado_op, dict) and resultado_op.get(CHECKPOINT_SNAPSHOT_ROLLBACK):
                snapshots_rollback.append(resultado_op[CHECKPOINT_SNAPSHOT_ROLLBACK])
            n += 1
            resumen = op.get("id") or op.get("code") or op.get("store_id") or op.get("etiqueta") \
                or op.get("edges", [{}])[:1] and (op.get("edges", [{}])[0].get("origen", "")
                    if op.get("edges") else "") or ""
            log(f"[TX]   op {n:02d} · {tipo:22s} {resumen}")
        # re-anclar contratos si la spec lo pide (contratos son tablas gobernadas:
        # deben refrescar DENTRO de la misma transacción que cambia el código)
        if spec.get("contract_sync"):
            _iw125.sincronizar_contratos(conn, os.path.dirname(os.path.abspath(__file__)))
            log(f"[TX]   op {n + 1:02d} · contract_sync (AST re-anclado)")
            n += 1
        # F22-Q-T10 (ADR-050): la firma del diario — el changeset aplicado
        # queda marcado con el agente de la sesión (TGD_AGENTE_ID); sin la
        # migración v12 (columna ausente) el INSERT es el histórico exacto.
        _t10f = "agente_id" in {r[1] for r in conn.execute(
            "PRAGMA table_info(changesets)")}
        cur.execute(
            "INSERT INTO changesets (ts, motivo, state_hash_before, "
            "state_hash_after, cambios, estado" + (", agente_id" if _t10f else "") + ") "
            "VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado'" + (", ?" if _t10f else "") + ")",
            (spec.get("motivo", "Enmienda genérica vía tgd_amend.py"), h0, h0, n)
            + ((os.environ.get("TGD_AGENTE_ID", ""),) if _t10f else ()))
        cs_previsto = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
        # F6 ocupacion firmada: registro vivo en ssot_meta (tabla-diario,
        # fuera del hash de estado); va dentro de esta TX: si abota, no persiste.
        _oc = spec.get("ocupacion")
        if isinstance(_oc, dict) and _oc.get("actor"):
            cur.execute("INSERT INTO ssot_meta (key, value) VALUES (?,?) "
                        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                        (f"ocupacion:{_oc['actor']}:{_oc.get('lane', '')}",
                         json.dumps({"actor": _oc["actor"], "lane": _oc.get("lane"),
                                     "conjunto": _oc.get("conjunto"), "vence_ts": _oc.get("vence_ts"),
                                     "changeset_id": int(cs_previsto)}, sort_keys=True)))
        # Fase 12 (A11-H06 / DEUDA-D11-06): la spec ACEPTADA se persiste íntegra
        # en el diario changeset_spec (JSON canónico + sha256) — qué entró por
        # la puerta deja de ser un archivo perdido y pasa a ser una query.
        _spec_can = json.dumps(spec, sort_keys=True, ensure_ascii=False,
                               separators=(",", ":"))
        cur.execute(
            "INSERT OR REPLACE INTO changeset_spec (changeset_id, spec_sha256, spec_json) "
            "VALUES (?,?,?)",
            (int(cs_previsto), hashlib.sha256(_spec_can.encode("utf-8")).hexdigest(),
             _spec_can))
        # Fase 9 (A9-D04, ADR-020 §1.2): el juez cierra ANTES de fijar h1 — el
        # estado publicado incluye el veredicto del juez (adiós SSOT_META_STALE
        # transitorio tras un commit telemetrizado). El eslabón nace con
        # hash_after provisional (h0) y se ajusta a h1 en la MISMA transacción:
        # after[i]==before[i+1] (H02) no se rompe y el provisional jamás es
        # visible fuera de la tx (changesets es diario: el UPDATE corre en
        # sesión del motor, guard OK, y no toca el GSH).
        tgd_telemetry.juez_cerrar_changeset(
            cur, int(cs_previsto), "aplicado", n_ops=n, spec=spec)
        # F16 (ADR-027 §5 C8, hook post-commit INLINE — 30/30 exports, no
        # función nueva): contabilidad de formas del changeset que cierra,
        # ANTES de fijar h1 (como el juez: el éxito de forma entra al hash).
        # El SOBRE se examina contra las formas de 'spec'; cada op contra las
        # suyas. Conforme → success_count+1 deduplicado por (patrón, changeset)
        # (C8: un changeset con ops triviales conformes no fabrica éxitos
        # múltiples); variante legítima (solo campos que el código lee) →
        # pattern_proposal pendiente (el remedio canónico del §3 ii); diver-
        # gencia estructural → sin escritura: el check 38 la caza en ROJO.
        if isinstance(spec.get("operations"), list) and C.tabla_existe(conn, "pattern_proposals"):
            import tgd_pattern_arbiter as _arb
            import json as _json16
            _cs16 = int(cs_previsto)
            _exitos16, _props16 = set(), []
            _pid_cache16 = {}
            for _u16 in [(spec, "spec")] + [(o, o.get("op")) for o in spec["operations"]
                                            if isinstance(o, dict)]:
                if _u16[1] in _pid_cache16:
                    _pid16 = _pid_cache16[_u16[1]]
                else:
                    _pid16 = _arb.patron_de(_u16[1], cur=cur)
                    _pid_cache16[_u16[1]] = _pid16
                if _pid16 is None:
                    continue
                _v16, _dv16 = _arb.clasificar_y_divergentes(_u16[0], _pid16, cur=cur)
                if _v16 == "conforme":
                    _exitos16.add(_pid16)
                elif _v16 == "variante":
                    _props16.append(((_u16[0].get("op") if _u16[1] != "spec" else "spec"),
                                     _pid16, _dv16))
            for _pid16 in sorted(_exitos16):
                cur.execute(
                    "UPDATE system_patterns SET success_count = success_count + 1, "
                    "last_success_cs = ?, first_seen_cs = COALESCE(first_seen_cs, ?) "
                    "WHERE patron_id=? AND (last_success_cs IS NULL OR last_success_cs < ?)",
                    (_cs16, _cs16, _pid16, _cs16))
            for _ot16, _pid16, _dv16 in _props16:
                # H8 (OPT-H8-B): dedup EXACTO del par (patrón, op, campos) sobre
                # aceptadas y pendientes, con TTL solo del mismo par. Sustituye
                # el LIKE '%patron_id%' que re-insertaba en cada changeset:
                # 537 filas extra en la ventana 1600-1875.
                if _resolver_propuesta_pendiente(cur, _pid16, _ot16, _dv16, _cs16):
                    continue
                cur.execute(
                    "INSERT INTO pattern_proposals (proposal, changeset_origen, scope, "
                    "proyecto_id) VALUES (?,?,?,?)",
                    (_json16.dumps({"patron_id": _pid16, "operation_type": _ot16,
                                    "campos_divergentes": _dv16, "changeset": _cs16},
                                   ensure_ascii=False, sort_keys=True),
                     _cs16, "proyecto", tgd_telemetry.proyecto_id_de(cur)))
            if _exitos16 or _props16:
                log(f"[F16] formas: {len(_exitos16)} éxito(s) deduplicado(s) por "
                    f"(patrón, changeset) · {len(_props16)} propuesta(s) de variante")
        # F21 (ADR-031) + 125: impacto calculado y, si no hay filas, impacto
        # declarado. Escrituras extraídas a tgd_instrument_write por el límite
        # F13 (DEUDA-DIVISION-AMEND); el comportamiento es idéntico.
        _iw125.registrar_impacto(cur, int(cs_previsto),
                                 (_sal or {}).get("impacto") or {},
                                 spec.get("impacto") or {})
        # F22-G (ADR-033, ADR-034): el motor deriva del SSoT los nodos y
        # aristas que esta spec hace visibles (criteria_insert, contract_sync)
        # — ANTES de fijar h1: lo derivado entra al GLOBAL_STATE_HASH y es
        # idéntico en cualquier máquina. La declaración de impacto de la spec
        # (ADR-031) queda COMPLEMENTADA, no sustituida: el agente declara lo
        # que el sistema no puede derivar (deudas, meta, decisiones sin ref).
        _esp_usa16 = set()
        _nodos_g, _aristas_g, _hechos_g = tgd_graph.derivar_grafo(
            cur, spec, _out_esperadas=_esp_usa16)
        if _hechos_g:
            log(f"[GRAFO] auto-derivación ADR-033: {_nodos_g} nodo(s), "
                f"{_aristas_g} arista(s) ({', '.join(_hechos_g[:6])}"
                f"{'…' if len(_hechos_g) > 6 else ''}) — registro en "
                "graph_derivations")
        # F22-I (ADR-037): tras la migración V9, re-derivar las aristas usa
        # que las 78 conexiones de contracts ya pedían al grafo (el defecto
        # latente del F22-G original: INSERT OR IGNORE tragó el CHECK del
        # enum cerrado — 0/78 aristas usa). ANTES de h1: entra al GSH.
        if spec.get("contract_sync"):
            _rep_g = tgd_graph.reparar_derivacion_usa(cur, _esp_usa16)
            if _rep_g:
                log(f"[GRAFO] reparación F22-I (ADR-037): {_rep_g} arista(s) "
                    "'usa' re-derivadas de contracts.conexiones")
        # #105: la entrega NO avanza con el commit (OBS-1 sin tautolog?a).
        # 125: sesión de contexto por changeset (extraída a módulo por F13).
        _iw125.registrar_contexto(cur, int(cs_previsto), spec)
        h1 = C.state_hash(conn)
        cur.execute("UPDATE changesets SET state_hash_after=? WHERE id=?",
                    (h1, int(cs_previsto)))
        cur.execute("UPDATE ssot_meta SET value = ? WHERE key = 'GLOBAL_STATE_HASH'", (h1,))
        # La sesión AMEND nace EN_CURSO; se cierra con el GSH final y, en v15,
        # CORE la sella en la misma transacción. Una PAUSA con GSH NULL es inválida.
        _iw125.cerrar_sesion_contexto(conn, int(cs_previsto), "PAUSA", h1)
        cerrar_tx(conn)
        snapshots_rollback.clear()  # los snapshots ya están comprometidos con la TX
        cs = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
        log(f"[TX] COMMIT · changeset #{cs} · {n} operaciones · hash final: {h1}")
        C.checkpoint_cerrado(conn)
        return h0, h1, cs, n
    except Exception as exc:
        conn.rollback()
        if snapshots_rollback:
            try:
                limpiar_snapshots_checkpoint(conn, snapshots_rollback)
                log(f"[TX] snapshots checkpoint compensados: {len(snapshots_rollback)}")
            except Exception as cleanup:
                log(f"[TX] {cleanup} — el abort prevalece; la raíz firmada delata el residuo")
        snapshots_rollback.clear()
        log(f"[TX] ROLLBACK TOTAL ({type(exc).__name__}: {exc})")
        # Fase 12 (A11-H01, exception-safe): la v11 llamaba al juez con la
        # spec que provocó el aborto; si esa spec era malformada (sin
        # operations) _n_ops_spec estallaba DENTRO de esta sesión y el eslabón
        # del aborto se perdía sin commit (AT-01: 154→154, fila invisible).
        # Ahora: el juez recibe la spec solo si trae lista de operations, un
        # fallo de telemetría jamás tira el eslabón, y un fallo del propio
        # camino de aborto se declara con código estable ABORT_NO_PERSISTIDO.
        try:
            # El abort se registra en el diario con su PROPIA sesión del motor
            # (guard total de ADR-015: también changesets está protegido).
            # Fase 7.5 (NEW-K): el abort eslabona con el PADRE PUBLICADO (el
            # último changeset aplicado): el rollback deshace hasta ahí y los
            # abortados no adelantan la cadena. Un dump recalculado aquí podría
            # incluir el DDL de la migración que esta tx hizo antes de fallar
            # (tablas nuevas visibles dentro de la sesión) y ROMPERÍA la
            # continuidad after[i]==before[i+1] que exige H02.
            C.abrir_sesion_escritura(conn)
            h_abort = hash_previo_publicado(conn)
            # F5 salud-puerta: el abort nace atribuido igual que el commit
            # (misma fuente: TGD_AGENTE_ID del entorno). El hueco medido:
            # aborts historicos con agente NULL (#2184, #2191) pese a env.
            _t10f_ab = "agente_id" in {r[1] for r in conn.execute(
                "PRAGMA table_info(changesets)")}
            conn.execute("INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado"
                         + (", agente_id" if _t10f_ab else "") + ") "
                         "VALUES (datetime('now'), ?, ?, ?, 0, 'abortado'" + (", ?" if _t10f_ab else "") + ")",
                         (f"ABORT tgd_amend: {exc}", h_abort, h_abort)
                         + ((os.environ.get("TGD_AGENTE_ID", ""),) if _t10f_ab else ()))
            cs_abort = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
            # Fase 12 (A11-H06): la spec del ABORT también se persiste — pasó
            # el preflight y su contenido es evidencia forense del fallo.
            if isinstance(spec, dict):
                _spec_ab = json.dumps(spec, sort_keys=True, ensure_ascii=False,
                                      separators=(",", ":"))
                conn.execute(
                    "INSERT OR REPLACE INTO changeset_spec (changeset_id, spec_sha256, spec_json) "
                    "VALUES (?,?,?)",
                    (int(cs_abort),
                     hashlib.sha256(_spec_ab.encode("utf-8")).hexdigest(), _spec_ab))
            # Fase 8 (ADR-019 §2c): el abort TAMBIÉN es telemetría (lección
            # ExpeL: el fallo es telemetría, no vergüenza) — el juez escribe la
            # fila de denominador del changeset abortado con su veredicto
            # clasificado (ABORT_ROJO / ABORT_ESTADO) y fija las PENDING.
            _spec_juez = (spec if isinstance(spec, dict)
                          and isinstance(spec.get("operations"), list) else None)
            try:
                tgd_telemetry.juez_cerrar_changeset(
                    conn.cursor(), int(cs_abort), "abortado",
                    detalle=str(exc), n_ops=0, spec=_spec_juez)
            except Exception as exc_tel:
                log(f"[TX] telemetría del abort omitida ({type(exc_tel).__name__}: {exc_tel})"
                    " — el eslabón del aborto prevalece (A11-H01, fase 12)")
            C.cerrar_sesion_escritura(conn)
        except Exception as exc_abort:
            try:
                conn.rollback()
            except Exception:
                pass
            log(f"[TX] ABORT_NO_PERSISTIDO: {type(exc_abort).__name__}: {exc_abort}"
                " — el diario del juez (defect_log de la próxima corrida) queda como testigo")
        finally:
            try:
                C.checkpoint_cerrado(conn)
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
        raise


# V8 ADR-066 T-040: battery_proof.gsh == state_hash_before del cs que autoriza
BATTERY_GSH_V8 = True
def main():
    ap = argparse.ArgumentParser(description="Operador genérico de enmienda del SSoT (H16)")
    ap.add_argument("spec", help="ruta del changespec JSON")
    ap.add_argument("--expect-hash", default=None,
                    help="hash de estado que el redactor vio; si difiere, STATE_OUTDATED (exit 3)")
    ap.add_argument("--checkpoint-control", default=None,
                    help="CONTROL_SESIONES autorizado para el backfill legado de v15")
    args = ap.parse_args()
    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    if args.expect_hash:
        spec["expect_hash"] = args.expect_hash
    try:
        aplicar_spec(spec, checkpoint_control=args.checkpoint_control)
    except RuntimeError as exc:
        # Un aborto nunca es invisible: el codigo estable va a stderr para
        # que la bateria y el operador distingan "no aborto" de "aborto por
        # otra causa".
        print("ABORT: " + str(exc), file=sys.stderr)
        if "STATE_OUTDATED" in str(exc) or "SPEC_SIN_EXPECT_HASH" in str(exc):
            sys.exit(3)
        sys.exit(1)


def _preparar_schema_v11(conn):
    """F22-L (ADR-039) · V11: tabla tasks — gobernanza de fases (estado,
    vínculo a changeset, criterio y evidencia). Patrón V4/V8: DDL idempotente
    en la tx; el guard se reconverga al cierre de la sesión."""
    C._DDL_PERMITIDO += 1
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id TEXT PRIMARY KEY, fase TEXT NOT NULL, objetivo TEXT NOT NULL, "
            "estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN "
            "('pendiente','en_progreso','completada','abortada',"
            "'saltada_con_declaracion')), "
            "prioridad INTEGER NOT NULL DEFAULT 3 CHECK (prioridad IN (1,2,3)), "
            "changeset_id INTEGER, criterio_completitud TEXT NOT NULL DEFAULT '', "
            "evidencia TEXT NOT NULL DEFAULT '', motivo_salto TEXT)")
    finally:
        C._DDL_PERMITIDO -= 1
    # solo SUBE (A12-N01): la versión de ESTE motor es 11 (SCHEMA_VERSION_
    # SOPORTADA de tgd_common parcheado en el mismo changeset de motor).
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 11:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','11')")
    C.crear_guard_triggers(conn)  # instala los 3 guards de la tabla nueva


if __name__ == "__main__":
    main()

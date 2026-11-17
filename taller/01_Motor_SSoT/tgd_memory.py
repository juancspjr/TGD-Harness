#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_memory.py — Buscador de la Memoria Evolutiva (Fase 7.5→8, ADR-018).
# BUSCADOR PULL PURO: el agente pregunta, no se le inyecta. NO EXISTE modo
# --push ni inyección automática de patrones en el contexto del agente; el
# único modo de consulta es bajo demanda explícita. Salida JSON puro, CERO
# prosa: --semilla (Paso 2¾: siembra system_patterns desde la bóveda heredada
# vía pattern_upsert y ancla MEMORIA_GENERACION/MEMORIA_ORIGEN_SHA256),
# --pre <spec.json> (buscador pre-vuelo: devuelve los 3-5 patrones más
# relevantes, rankeados por confianza × frecuencia — el agente los lee y
# decide), --explica <código> (búsqueda post-fallo por código de error).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura query_only; escritura
# SOLO vía tgd_amend en --semilla); filesystem -> bóveda y spec (lectura).
# LA MEMORIA CONSULTA, NUNCA EJECUTA (RI-8/ADR-018). Autoriza: ADR-018,
# ADR-017 (SCHEMA_V3), RI-6 (herramienta del motor, no proceso del DFD).

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
# Fase 9 (A9-D05): la estimación bayesiana del ranking vivo vive en
# tgd_telemetry (cálculo PURO, sin escritura — RI-8 intacta: la señal se lee
# con una SELECT agrupada query_only y jamás se toca la puerta del juez).
import tgd_telemetry as T
import tgd_spec_gob as G

VAULT_DEFAULT = os.path.join(os.path.dirname(C.BASE_DIR), "TGD_Pattern_Vault.json")

# Buscador pull (Fase 7.5→8): --pre devuelve como máximo los TOP_N patrones
# más relevantes (rango operativo 3-5; si casan menos, devuelve menos). El
# agente recibe una lista corta y accionable, no un dump de la bóveda; los
# descartados se cuentan en la salida para que el agente sepa que hubo más.
TOP_N = 5

# Fase 8 (A8-D2, changeset #81): tope por defecto del modo --explica. La fase
# 7.5 lo dejaba SIN tope («--explica sigue sin tope») y una consulta de un
# carácter devolvía la bóveda completa (30/30). El tope se desactiva SOLO con
# el flag explícito --completo (dump consciente, que NO cuenta como telemetría
# de uso: ADR-019 §4 DUMP_NO_ES_USO).
EXPLICA_TOPE = 10

# Fase 8 (A8-D2): longitud mínima de la consulta de --explica.
EXPLICA_MIN = 3


def _emitir(obj):
    print(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


def _patrones_activos(conn):
    filas = conn.execute(
        "SELECT patron_id, id, categoria, tipo, disparador, antipatron, solucion, origen, "
        "confianza, frecuencia FROM system_patterns WHERE estado='active'").fetchall()
    out = []
    for (pid, ordinal, cat, tipo, disparador, antipatron, solucion, origen, conf, frec) in filas:
        out.append({
            "id": pid or f"PAT-{ordinal}",
            "categoria": cat, "tipo": tipo,
            "disparador": json.loads(disparador),
            "antipatron": json.loads(antipatron),
            "solucion": json.loads(solucion),
            "origen": json.loads(origen),
            "confianza": float(conf), "frecuencia": int(frec),
        })
    return out


def _confirmar_consulta(args, avisos):
    """Fase 8 (ADR-019 §3, changeset #85): el flag --confirmar-consulta NO
    escribe (RI-8): construye UNA spec de telemetría con los avisos devueltos
    por --pre (dentro del tope TOP_N — los descartados no son uso, §4) y la
    delega al subproceso tgd_amend.py — idéntico patrón a --semilla (la única
    escritura de este script es por la puerta de enmienda). El changeset
    previsto es el SIGUIENTE al último del diario: la telemetría acompaña a la
    changespec real que el agente aplicará después con su propia confirmación
    (o queda PENDING si el changeset nunca cierra — visible, no falsa)."""
    import tempfile
    import subprocess
    if not avisos:
        _emitir({"modo": "pre", "estado": "ROJO", "codigo": "CONFIRMA_SIN_AVISOS",
                 "detalle": "--confirmar-consulta sin avisos que confirmar: la spec no "
                            "casó ningún patrón (no hay uso que telemetrizar)"})
        sys.exit(2)
    conn = C.connect(readonly=True)
    try:
        ultimo = conn.execute("SELECT COALESCE(MAX(id), 0) FROM changesets").fetchone()[0]
        # Fase 10 (A10-H01, enmienda ADR-010 changeset #110): la puerta exige
        # expect_hash SIEMPRE — este emisor de specs cita el hash del PADRE
        # PUBLICADO (state_hash_after del último aplicado), igual que la regla
        # de oro 2⅞ de la SKILL. La telemetría de consulta ya vive bajo hash.
        padre = conn.execute("SELECT state_hash_after FROM changesets WHERE "
                             "estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
    finally:
        C.cerrar_lector(conn)
    # La spec de telemetría que ESTE subproceso aplicará toma el id MAX+1; el
    # changeset REAL que el agente aplicará después (el consultado) tomará
    # MAX+2. La fila de uso referencia al REAL: su veredicto medirá el outcome
    # del trabajo, no el de la telemetría (evita el éxito auto-referencial).
    # Si el agente nunca aplica la spec consultada, la fila queda PENDING
    # VISIBLE — telemetría negativa (consulta sin commit), no fila falsa.
    cambioset_previsto = int(ultimo) + 2
    n_ops = 0
    try:
        with open(args.pre, encoding="utf-8") as f:
            n_ops = len(json.load(f).get("operations", []))
    except (OSError, ValueError):
        n_ops = 0
    operaciones = [
        {"op": "pattern_usage_log", "patron_id": a["id"],
         "changeset_id": cambioset_previsto, "n_ops": n_ops}
        for a in avisos]
    try:
        spec = G.construir(
            os.path.dirname(C.BASE_DIR),
            ("telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador "
             "con --pre y confirmó la consulta para la spec "
             f"{os.path.basename(args.pre)} — {len(avisos)} patrón(es) dentro del tope TOP_N, "
             f"changeset previsto #{cambioset_previsto}. El veredicto final lo fija el juez al "
             "cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta)."),
            operaciones, fase=getattr(args, "fase", None), ancla=True,
            id_tarea=f"MEM-TELEMETRIA-{int(ultimo) + 1}")
    except G.SpecSinFase as exc:
        _emitir({"modo": "pre", "estado": "ROJO", "codigo": "TELEMETRIA_SIN_FASE",
                 "detalle": str(exc)})
        sys.exit(1)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                     encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
        ruta_spec = f.name
    r = subprocess.run([sys.executable, os.path.join(C.BASE_DIR, "tgd_amend.py"), ruta_spec],
                       capture_output=True, text=True)
    os.unlink(ruta_spec)
    if r.returncode != 0:
        ult = (r.stdout or "").strip().splitlines()[-1] if (r.stdout or "").strip() else ""
        _emitir({"modo": "pre", "estado": "ROJO", "codigo": "TELEMETRIA_RECHAZADA",
                 "detalle": ult[:300]})
        sys.exit(1)
    return {"solicitada": True, "changeset_previsto": cambioset_previsto,
            "patrones_confirmados": [a["id"] for a in avisos]}


def _prueba_bateria_local(prueba):
    """F16 (C7): ¿el log local de la batería P29-P32 registra [CONFORME] <prueba>?
    El hijo la re-ejecuta ANTES de sembrar — la verdad de un procedimiento es
    su ejecución, no su cita."""
    ruta = os.path.join(os.path.dirname(C.DB_PATH), "..",
                        "04_Evidencia_Correcciones", "tgd_logs_v7_5",
                        "p29_f16_bateria.log")
    try:
        with open(ruta, encoding="utf-8") as f:
            return f"[CONFORME] {prueba}" in f.read()
    except OSError:
        return False


def modo_semilla(args):
    """Paso 2¾: siembra los patrones de la bóveda heredada vía puerta de
    enmienda (pattern_upsert validado) y ancla la procedencia en ssot_meta."""
    if not os.path.isfile(args.vault):
        _emitir({"modo": "semilla", "estado": "ROJO",
                 "codigo": "VAULT_MISSING",
                 "detalle": "la bóveda heredada no existe",
                 "vault": args.vault})
        sys.exit(1)
    with open(args.vault, encoding="utf-8") as f:
        vault = json.load(f)
    if vault.get("formato") != "TGD_Pattern_Vault/1":
        _emitir({"modo": "semilla", "estado": "ROJO",
                 "codigo": "VAULT_FORMATO", "detalle": "formato de bóveda desconocido"})
        sys.exit(1)
    conn = C.connect(readonly=True)
    ya = 0
    if C.tabla_existe(conn, "system_patterns"):
        ya = conn.execute("SELECT COUNT(*) FROM system_patterns WHERE estado='active'").fetchone()[0]
    C.cerrar_lector(conn)
    gen_heredada = int(vault.get("generacion", 1))
    if ya > 0:
        # Fase 8 (A8-D1, changeset #80): la rama YA_SEMBRADA llamaba a
        # C.version_esquema_base(...) — función INEXISTENTE (la real es
        # C.verificar_version_esquema) — y dejaba colgando una conexión readonly
        # abierta solo para esa expresión. La generación heredada ya se leyó de
        # _meta() en su propia conexión (cerrada en finally); la versión de
        # esquema la valida tgd_amend ANTES de escribir. La salida es JSON puro
        # con exit 0 (rama idempotente): cero tracebacks (cero prosa, ADR-015(9)).
        _emitir({"modo": "semilla", "estado": "YA_SEMBRADA",
                 "patrones_activos": ya,
                 "memoria_generacion": _meta("MEMORIA_GENERACION"),
                 "regla": "la_memoria_consulta_nunca_ejecuta"})
        sys.exit(0)
    # Fail-closed del Paso 2¾ (reparación H-1 del Revisor Adversarial): una
    # bóveda SIN patrones no es herencia — sembrar cero y anclar
    # MEMORIA_GENERACION=2 sería declarar una memoria que no existe (la
    # validación por mutación del meta-reporte exige que P23.1 FALLE aquí:
    # «una P23 que pasa sin memoria está mal escrita»). Se rechaza ANTES de
    # construir la spec: no se toca ssot_meta ni se comitea nada.
    patrones_vault = vault.get("patrones", [])
    if not patrones_vault:
        _emitir({"modo": "semilla", "estado": "ROJO",
                 "codigo": "VAULT_VACIA",
                 "detalle": "la bóveda heredada no trae patrones: no hay memoria "
                            "que heredar (el núcleo es amnésico) — el Paso 2¾ no "
                            "puede sembrar nada ni anclar generación",
                 "vault": args.vault,
                 "memoria_origen_sha256": C.file_sha256(args.vault)})
        sys.exit(1)
    # spec de siembra: pattern_upsert con TODOS los patrones de la bóveda.
    # La autorización de Nivel 1 es ADR-018 (la enmienda que crea la capa):
    # el patrón heredado ya nació gobernado en su proyecto de origen.
    patrones = []
    for p in patrones_vault:
        # Fase 8 (ADR-019 §6c, changeset #88): la siembra propaga severidad y
        # fuente_verificada desde la bóveda — los patrones heredados nacen con
        # su procedencia (gobernanza, no dominio). La fuente viaja como dict
        # cerrado validado por pattern_upsert.
        # F16 (ADR-027 §7 N3): la siembra propaga la forma heredada (lo
        # motor-derivable re-derivado por el hijo) y de-sintetiza la ref del
        # origen hacia la decisión accepted LOCAL que la autoriza
        origen_h = dict(p.get("origen", {}))
        if "ref" in origen_h and str(origen_h["ref"]).endswith("_sintetizado"):
            origen_h["ref"] = args.autoriza
        entry = {
            "id": p["id"], "categoria": p["categoria"], "tipo": p["tipo"],
            "disparador": json.dumps(p["disparador"], ensure_ascii=False),
            "antipatron": json.dumps(p["antipatron"], ensure_ascii=False),
            "solucion": json.dumps(p["solucion"], ensure_ascii=False),
            "origen": json.dumps(origen_h, ensure_ascii=False),
            "confianza": p.get("confianza", 0.5), "frecuencia": p.get("frecuencia", 1),
            "estado": "active", "ref_decision": args.autoriza,
        }
        if p.get("pattern_type") is not None:
            entry["pattern_type"] = p["pattern_type"]
        if p.get("operation_type") is not None:
            entry["operation_type"] = p["operation_type"]
        if p.get("canonical_shape") is not None:
            entry["canonical_shape"] = json.dumps(p["canonical_shape"],
                                                  ensure_ascii=False, sort_keys=True)
        if p.get("semantic_rules") is not None:
            entry["semantic_rules"] = json.dumps(p["semantic_rules"],
                                                 ensure_ascii=False)
        if p.get("scope") is not None:
            entry["scope"] = p["scope"]
        # F16 (C7/F16-PROC-ARBITER): un procedimiento heredado solo se siembra
        # con PRUEBA DE BATERÍA LOCAL que re-ejecute el procedimiento — la
        # prueba es re-ejecutable por cualquier proyecto (por eso el patrón es
        # universal): el hijo corre SU batería P29-P30 y su log autoriza la
        # siembra (fail-closed: sin log, SIEMBRA_SIN_PRUEBA)
        if p.get("pattern_type") == "procedure":
            prueba = {"PAT-PROC-SANDBOX-001": "P29",
                      "PAT-PROC-HONESTY-001": "P30"}.get(p["id"])
            if prueba and not _prueba_bateria_local(prueba):
                _emitir({"modo": "semilla", "estado": "ROJO",
                         "codigo": "SIEMBRA_SIN_PRUEBA",
                         "detalle": f"el procedimiento {p['id']!r} exige la prueba de "
                                    f"batería {prueba} re-ejecutada LOCALMENTE (correr "
                                    "tgd_battery_f16.py antes de sembrar — F16-PROC-"
                                    "ARBITER: sin prueba, el alta aborta)",
                         "vault": args.vault})
                sys.exit(1)
            if prueba:
                entry["battery_proof"] = {"prueba": prueba,
                                          "log": "p29_f16_bateria.log"}
        if p.get("severidad") is not None:
            entry["severidad"] = p["severidad"]
        if p.get("fuente_verificada") is not None:
            entry["fuente_verificada"] = json.dumps(
                p["fuente_verificada"], ensure_ascii=False)
        patrones.append(entry)
    vault_sha = C.file_sha256(args.vault)
    # Fase 10 (A10-H01, enmienda ADR-010 changeset #110): la puerta exige
    # expect_hash SIEMPRE — la spec de siembra cita el hash del padre publicado
    # (regla de oro 2⅞ de la SKILL; el emisor delega en la puerta, jamás la
    # construye a mano sin ancla).
    conn = C.connect(readonly=True)
    try:
        padre = conn.execute("SELECT state_hash_after FROM changesets WHERE "
                             "estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()
        padre = padre[0] if padre else ""
    finally:
        C.cerrar_lector(conn)
    spec = {
        "spec_version": "1.0",
        "expect_hash": padre,
        "motivo": ("Paso 2¾ (Skill fase 7.5): siembra de la memoria heredada — "
                   f"{len(patrones)} patrones de la bóveda generación {gen_heredada} "
                   "(ADR-018); MEMORIA_GENERACION/MEMORIA_ORIGEN_SHA256 quedan anclados "
                   "en ssot_meta (META-4 extendido: la cadena de procedencia cubre la "
                   "línea del conocimiento)."),
        "operations": [
            {"op": "pattern_upsert", "patrones": patrones},
            # F16 (desviación D-03): MEMORIA_GENERACION es CLAVE RESERVADA
            # (A11-H02, fase 12) — la pared la rechaza; la generación de la
            # memoria queda anclada en la clave LIBRE MEMORIA_GENERACION_HEREDADA
            # y el sha de la bóveda viaja igual (META-4, línea de conocimiento)
            {"op": "meta_set", "key": "MEMORIA_GENERACION_HEREDADA",
             "value": str(gen_heredada + 1)},
            {"op": "meta_set", "key": "MEMORIA_ORIGEN_SHA256", "value": vault_sha},
        ],
    }
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                     encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
        ruta_spec = f.name
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(C.BASE_DIR, "tgd_amend.py"), ruta_spec],
                       capture_output=True, text=True)
    os.unlink(ruta_spec)
    if r.returncode != 0:
        ult = (r.stdout or "").strip().splitlines()[-1] if (r.stdout or "").strip() else ""
        _emitir({"modo": "semilla", "estado": "ROJO", "codigo": "SIEMBRA_RECHAZADA",
                 "detalle": ult[:300]})
        sys.exit(1)
    _emitir({"modo": "semilla", "estado": "VERDE",
             "patrones_sembrados": len(patrones),
             "memoria_generacion": gen_heredada + 1,
             "memoria_origen_sha256": vault_sha,
             "regla": "la_memoria_consulta_nunca_ejecuta"})


def _meta(clave):
    conn = C.connect(readonly=True)
    try:
        fila = conn.execute("SELECT value FROM ssot_meta WHERE key=?", (clave,)).fetchone()
        return fila[0] if fila else None
    finally:
        C.cerrar_lector(conn)


def _casa_disparador_pre(disparador: dict, spec: dict) -> bool:
    """Casa el disparador de un patrón contra el contenido de una changespec:
    ops nombradas, textos de motivo y claves de contexto."""
    texto = json.dumps(spec, ensure_ascii=False).lower()
    ops = {op.get("op", "") for op in spec.get("operations", [])}
    code = disparador.get("code", "").lower()
    evento = disparador.get("evento", "").lower()
    contexto = disparador.get("contexto", {})
    # códigos de clase de error: casan si la spec menciona la clase o la op
    # que históricamente la produjo (p.ej. E-FK ↔ inserts que referencian)
    if code:
        if code in texto:
            return True
        mapa = {"e-fk": ("store_insert", "element_insert", "store_writer_declare",
                         "dependency_add", "entity_upsert"),
                "e-uniq": ("store_record_upsert", "bindings_upsert"),
                "e-chk": ("literal_insert", "flow_add"),
                "e-fanout": ("dependency_add", "contract_sync"),
                "contract_fanout_exceeded": ("dependency_add",),
                "dominio_sin_anclar": ("bindings_upsert", "meta_set"),
                "stale_publication": ("meta_set",),
                "state_outdated": ("meta_set",)}
        if code in mapa and set(mapa[code]) & ops:
            return True
        return False
    if evento:
        ev = evento.replace("_", " ")
        if ev in texto:
            return True
        mapa_ev = {"carga_masiva": ("literal_insert", "flow_add"),
                   "publicacion": ("meta_set",),
                   "absorcion de herramienta": ("contract_sync",),
                   "proyecto nuevo": ("bindings_upsert",),
                   "archivo en crecimiento": ("contract_sync",),
                   "consulta frecuente": ("meta_set",),
                   "redaccion de enmienda": ("decision_upsert", "criteria_insert")}
        if evento in mapa_ev and set(mapa_ev[evento]) & ops:
            return True
    if contexto:
        return False
    return False


def _modo_ranking():
    """Fase 8 (ADR-019 §5e): degradación limpia del ranking. Con telemetría
    (≥1 fila de uso confirmada) el Buscador declara 'bayesiano'
    (confianza_estimada × n_usos en la próxima extensión del ranking); sin
    ella, 'curado' (confianza × frecuencia, la señal de fase 7.5 — proyectos
    recién onboardeados). La consulta es query_only: nada se escribe."""
    conn = C.connect(readonly=True)
    try:
        if not C.tabla_existe(conn, "system_pattern_usage"):
            return "curado"
        fila = conn.execute(
            "SELECT COUNT(*) FROM system_pattern_usage WHERE veredicto_final != 'PENDING'"
        ).fetchone()
        return "bayesiano" if fila and fila[0] > 0 else "curado"
    finally:
        C.cerrar_lector(conn)


def modo_pre(args):
    """Buscador pre-vuelo (pull): los 3-5 patrones más relevantes para la
    spec, rankeados por confianza × frecuencia, JSON puro. El agente pregunta
    ANTES de aplicar la changespec y decide él; nada se le inyecta.
    Fase 7.5 (P23.4): heurística de fan-out — una spec que concentra >8
    aristas en dependency_add dispara el patrón refactor_sobre_limite ANTES
    de la corrida (la memoria predice, no solo explica).
    Fase 9 (A9-D05, ADR-020 §2): el orden es ahora BAYESIANO de verdad —
    peso = confianza_estimada_bayes(confianza, éxitos, n_usos) con α₀=5
    (tgd_telemetry): con 0 usos devuelve el prior curado intacto (R6a: un
    patrón bueno no se degrada por mala suerte inicial), desempate por
    frecuencia y luego por id. La etiqueta 'ranking' de _modo_ranking dice
    la verdad desde fase 8; ahora el orden también. RI-8 intacto: la señal
    se lee con UNA SELECT agrupada query_only, nada se escribe."""
    with open(args.pre, encoding="utf-8") as f:
        spec = json.load(f)
    conn = C.connect(readonly=True)
    try:
        if not C.tabla_existe(conn, "system_patterns"):
            _emitir({"modo": "pre", "estado": "SIN_MEMORIA", "avisos": []})
            return
        patrones = _patrones_activos(conn)
        # Fase 9 (A9-D05): la señal de telemetría, AGRUPADA y en UNA consulta
        # (query_only, dentro del try de lectura — sin ella el orden decae al
        # curado de fase 7.5: proyectos recién onboardeados).
        telemetria = {}
        if C.tabla_existe(conn, "system_pattern_usage"):
            for pid, n, e in conn.execute(
                    "SELECT patron_id, COUNT(*) n, "
                    "SUM(veredicto_final='COMMIT_VERDE') e "
                    "FROM system_pattern_usage GROUP BY patron_id"):
                telemetria[pid] = (int(e or 0), int(n))
    finally:
        C.cerrar_lector(conn)
    n_edges = sum(len(op.get("edges", [])) for op in spec.get("operations", [])
                  if op.get("op") == "dependency_add")
    avisos = []
    for p in patrones:
        casa = _casa_disparador_pre(p["disparador"], spec)
        if (not casa and p["tipo"] == "refactor_sobre_limite"
                and p["categoria"] == "GOBERNANZA" and n_edges > 8):
            casa = True
        if casa:
            exitos, n_usos = telemetria.get(p["id"], (0, 0))
            avisos.append({
                "id": p["id"],
                "disparador": p["disparador"],
                "antipatron": p["antipatron"],
                "solucion": p["solucion"],
                "confianza": p["confianza"],
                "frecuencia": p["frecuencia"],
                "peso": T.confianza_estimada_bayes(p["confianza"], exitos, n_usos),
                "enlace": f"TGD_Pattern_Vault.json#{p['id']}",
            })
    # Fase 9 (A9-D05): orden bayesiano — estimación desempatada por frecuencia
    # (la señal de fase 7.5 sigue rompiendo empates) y luego por id
    # (determinismo total).
    avisos.sort(key=lambda a: (-a["peso"], -a["frecuencia"], a["id"]))
    total_casaron = len(avisos)
    avisos = avisos[:TOP_N]
    telemetria_out = None
    if getattr(args, "confirmar_consulta", False):
        # Fase 8 (ADR-019 §3): confirmación de consulta — delegada a la puerta
        # (RI-8). Solo los avisos DENTRO del tope: un dump no es uso (§4).
        telemetria_out = _confirmar_consulta(args, avisos)
    _emitir({"modo": "pre", "estado": "VERDE" if patrones else "SIN_MEMORIA",
             "n_patrones_activos": len(patrones), "top": TOP_N,
             "descartados": total_casaron - len(avisos),
             "ranking": _modo_ranking(),
             "telemetria": telemetria_out or "no_solicitada",
             "regla": "el_agente_pregunta_la_memoria_no_se_le_inyecta",
             "avisos": avisos})


def modo_explica(args):
    """Búsqueda post-fallo (pull): patrones cuyo disparador casa con el código
    de error dado. Consulta puntual y exacta — devuelve los que casan,
    rankeados por confianza × frecuencia; el agente corrige el defecto.
    Fase 8 (A8-D2, changeset #81): el casamiento por subcadena bidireccional
    sin tope hacía que una consulta de UN carácter ('A' es subcadena de
    valores de contexto como 'amend') devolviera la bóveda COMPLETA (30/30) e
    inundara el contexto del agente — exactamente lo que TOP_N=5 evita en
    --pre. Ahora: longitud mínima 3, casamiento EXACTO con prioridad sobre
    subcadena, y tope por defecto EXPLICA_TOPE (10) desactivable SOLO con el
    flag explícito --completo. Un dump amplio NO es telemetría de uso
    (ADR-019 §4: DUMP_NO_ES_USO)."""
    codigo = args.explica
    # Fase 8 (A8-D2): cero prosa en errores — veredicto JSON estructurado y
    # exit 2 (uso incorrecto de la herramienta), no traceback ni ayuda-chatreo.
    # La longitud mínima se mide sobre la CONSULTA BRUTA: una consulta de solo
    # espacios ('   ') también es degenerada (strip() la dejaría vacía).
    if len(codigo.strip()) < 3 or len(codigo) < 3:
        _emitir({"modo": "explica", "codigo": codigo, "estado": "ROJO",
                 "codigo_error": "CONSULTA_CORTA",
                 "detalle": "la consulta de --explica debe tener ≥3 caracteres: una "
                            "consulta de 1-2 casaría por subcadena con casi toda la "
                            "bóveda y devolvería un dump (A8-D2)",
                 "tope": EXPLICA_TOPE, "completo_disponible": "--completo"})
        sys.exit(2)
    conn = C.connect(readonly=True)
    try:
        if not C.tabla_existe(conn, "system_patterns"):
            _emitir({"modo": "explica", "codigo": codigo, "estado": "SIN_MEMORIA",
                     "patrones": []})
            return
        patrones = _patrones_activos(conn)
    finally:
        C.cerrar_lector(conn)
    # Fase 7.5: sinónimos de CLASE DE ERROR DE MÁQUINA — el motor aborta con
    # strings canónicos de SQLite ('FOREIGN KEY constraint failed'…) y la
    # memoria los indexa como códigos E-*. El casamiento traduce ambos sentidos.
    sinonimos = [
        ("FOREIGN KEY", "E-FK"), ("UNIQUE", "E-UNIQ"), ("CHECK", "E-CHK"),
        ("EXCEDE LÍMITES", "E-FANOUT"), ("EXCEDE LIMITES", "E-FANOUT"),
        ("STATE_OUTDATED", "STATE_OUTDATED"), ("STALE_PUBLICATION", "STALE_PUBLICATION"),
    ]
    codigo_norm = codigo.upper()
    for texto, clase in sinonimos:
        if texto in codigo_norm:
            codigo_norm = clase
            break
    exactos, parciales = [], []
    for p in patrones:
        disp = p["disparador"]
        codigo_pat = disp.get("code", "").upper()
        evento_pat = disp.get("evento", "").upper()
        es_exacto = (codigo_pat != "" and codigo_pat == codigo_norm
                     or evento_pat != "" and evento_pat == codigo_norm)
        es_parcial = (codigo_pat != "" and codigo_norm != ""
                      and (codigo_pat in codigo_norm or codigo_norm in codigo_pat)
                      and not es_exacto)
        en_contexto = any(codigo_norm in str(v).upper()
                          for v in disp.get("contexto", {}).values())
        if es_exacto:
            exactos.append(p)
        elif es_parcial or en_contexto:
            parciales.append(p)
    # A8-D2: prioridad EXACTA sobre subcadena; el tope corta el dump.
    hallados = exactos + parciales
    total_casaron = len(hallados)
    descartados = 0
    if not args.completo and len(hallados) > EXPLICA_TOPE:
        descartados = total_casaron - EXPLICA_TOPE
        hallados = hallados[:EXPLICA_TOPE]
    for p in hallados:
        p["peso"] = round(p["confianza"] * p["frecuencia"], 2)
    # auto-superación (pre-commit, changeset #81): la primera redacción usaba
    # -("exacto" if …) en la clave de orden y negaba una cadena (TypeError
    # capturado por el envolvente → EXPLICA_ERROR): el marcador es booleano.
    es_exacto = {id(p) for p in exactos}
    hallados.sort(key=lambda p: (0 if id(p) in es_exacto else 1, -p["peso"]))
    _emitir({"modo": "explica", "codigo": codigo,
             "estado": "VERDE" if hallados else "SIN_PATRON",
             "regla": "el_agente_pregunta_la_memoria_no_se_le_inyecta",
             "exactos": len(exactos), "tope": None if args.completo else EXPLICA_TOPE,
             "descartados": descartados,
             "patrones": hallados})


def main():
    ap = argparse.ArgumentParser(
        description="Buscador de la Memoria Evolutiva (ADR-018) — PULL PURO: "
                    "el agente pregunta, no se le inyecta. No existe modo --push "
                    "ni inyección automática de patrones en el contexto del agente.")
    ap.add_argument("--semilla", action="store_true",
                    help="Paso 2¾: siembra system_patterns desde la bóveda heredada")
    ap.add_argument("--pre", metavar="SPEC.JSON",
                    help="buscador pre-vuelo (pull): los 3-5 patrones más relevantes "
                         "para la changespec, rankeados por confianza × frecuencia — "
                         "consúltalo SIEMPRE antes de aplicar la spec")
    ap.add_argument("--explica", metavar="CODIGO",
                    help="búsqueda post-fallo (pull): patrones que casan con el código "
                         "de aborto/check (≥3 caracteres, tope %d salvo --completo)" % EXPLICA_TOPE)
    ap.add_argument("--completo", action="store_true",
                    help="desactiva el tope de --explica (dump CONSCIENTE de la bóveda: "
                         "no cuenta como telemetría de uso, ADR-019 §4)")
    ap.add_argument("--vault", default=VAULT_DEFAULT,
                    help="ruta de la bóveda heredada (default: raíz del paquete)")
    ap.add_argument("--fase", default=None,
                    help="fase que hereda el changeset de telemetria (default: la del ultimo "
                         "changeset aplicado); sin fase heredable aborta TELEMETRIA_SIN_FASE")
    ap.add_argument("--confirmar-consulta", action="store_true", dest="confirmar_consulta",
                    help="Fase 8 (ADR-019 §3): con --pre, delega a tgd_amend el registro "
                         "gobernado de la consulta (telemetría por (patrón, changeset)); "
                         "REQUIERE --pre — solo, aborta CONFIRMA_SIN_PRE")
    ap.add_argument("--autoriza", default="ADR-018",
                    help="decisión accepted LOCAL que autoriza la siembra (default: ADR-018, "
                         "la enmienda de la capa; un proyecto nuevo cita la suya)")
    args = ap.parse_args()
    if args.confirmar_consulta and not args.pre:
        # Fase 8 (ADR-019 §3): el flag es COMPLEMENTO de --pre, nunca un modo
        # propio: solo, aborta con veredicto estructurado (cero prosa).
        _emitir({"modo": "confirmar-consulta", "estado": "ROJO",
                 "codigo": "CONFIRMA_SIN_PRE",
                 "detalle": "--confirmar-consulta solo tiene sentido acompañando a "
                            "--pre <spec.json>: la telemetría registra la consulta de "
                            "una changespec REAL (ADR-019 §3)"})
        sys.exit(2)
    if args.semilla:
        modo_semilla(args)
    elif args.pre:
        try:
            modo_pre(args)
        except Exception as exc:
            _emitir({"modo": "pre", "estado": "ROJO", "codigo": "PRE_ERROR",
                     "detalle": f"{type(exc).__name__}: {exc}"})
            sys.exit(1)
    elif args.explica:
        # Fase 8 (cero prosa): el envolvente fail-closed de --pre se extiende
        # a --explica — una rama sin cobertura era exactamente el defecto A8-D1.
        try:
            modo_explica(args)
        except SystemExit:
            raise
        except Exception as exc:
            _emitir({"modo": "explica", "estado": "ROJO", "codigo": "EXPLICA_ERROR",
                     "detalle": f"{type(exc).__name__}: {exc}"})
            sys.exit(1)
    else:
        ap.print_help()
        sys.exit(2)


if __name__ == "__main__":
    main()

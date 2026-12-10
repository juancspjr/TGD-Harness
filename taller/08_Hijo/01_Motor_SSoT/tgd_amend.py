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
import tgd_contract_scan
import tgd_telemetry

# Fase 8 (ADR-019): la op de telemetría vive en tgd_telemetry.py (límite de
# exports del contrato F13: este archivo estaba a 29 símbolos y la op no cabía
# — plan maestro §3.2.6, precedente #41). Se registra con el nombre tipado que
# consume la changespec: pattern_usage_log.
OPERACIONES = None  # se llena tras la definición de las ops locales

# Fase 12 (A11-H02, cierre de fondo en el MOTOR — changeset #124 condicionado):
# claves del sistema que jamás se escriben por spec. Fuente única: el preflight
# importa ESTA constante para su regla R10 (PREFLIGHT_META_RESERVADA) — la
# pared y la puerta comparten el mismo registro, sin espejos copiados a mano.
CLAVES_META_RESERVADAS = frozenset({"GLOBAL_STATE_HASH", "SCHEMA_VERSION",
                                    "TX_OWNER", "PROYECTO_ID", "MEMORIA_GENERACION"})


# ══════════════════════════════ operaciones tipadas ══════════════════════════════
# Cada operación recibe (cur, op) y solo emite SQL parametrizado. Un operation
# desconocida aborta la transacción completa (fail-closed).


def op_decision_upsert(cur, op):
    """Inserta o reemplaza una decisión (ADR/PDR) completa."""
    # F22-Q-T10 (ADR-050): firma de separación de funciones — NULL = pre-ley.
    if "proponente_id" in {r[1] for r in cur.execute("PRAGMA table_info(decisions)")}:
        cur.execute("INSERT OR REPLACE INTO decisions (id, domain, title, estado, "
                    "fecha, decision_txt, nota_enmienda, supersedes, replaced_by, "
                    "proponente_id, evaluador_id) VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
            op["id"], op["domain"], op["title"], op.get("estado", "accepted"),
            op.get("fecha", "2026-11-02"), op["decision_txt"],
            op.get("nota_enmienda"), op.get("supersedes"), op.get("replaced_by"),
            op.get("proponente_id"), op.get("evaluador_id")))
    else:
        cur.execute("INSERT OR REPLACE INTO decisions VALUES (?,?,?,?,?,?,?,?,?)", (
            op["id"], op["domain"], op["title"], op.get("estado", "accepted"),
            op.get("fecha", "2026-11-02"), op["decision_txt"],
            op.get("nota_enmienda"), op.get("supersedes"), op.get("replaced_by")))


def op_criteria_insert(cur, op):
    """Registra criterios verificables (código estable único, ADR-006). Con
    'suffix' (+code) amplía el texto de un criterio existente (versión nueva,
    no borrado — la antigua op_criteria_amend, fusionada aquí)."""
    if op.get("suffix"):
        cur.execute("UPDATE criteria SET criterion = criterion || ? WHERE code = ?",
                    (op["suffix"], op["code"]))
        return
    for c in op["criteria"]:
        cur.execute("INSERT INTO criteria VALUES (?,?,?,?,?)",
                    (c["code"], c["decision_id"], c["criterion"], c["severity"], c["cotejo"]))


def op_process_insert(cur, op):
    """Alta de proceso; con 'suffix' (+id) amplía la descripción de uno
    existente (enmienda, event sourcing — la antigua op_process_amend)."""
    if op.get("suffix"):
        cur.execute("UPDATE processes SET description = description || ? WHERE id = ?",
                    (op["suffix"], op["id"]))
        return
    cur.execute("INSERT INTO processes VALUES (?,?,?,?,?,?)", (
        op["id"], op.get("parent_id"), op["level"], op["name"],
        op["description"], op.get("rol")))


def op_store_insert(cur, op):
    cur.execute("INSERT INTO stores VALUES (?,?,?,?,?)", (
        op["id"], op["name"], op["writer"], op.get("tech"), op["description"]))


def op_store_amend(cur, op):
    cur.execute("UPDATE stores SET description = description || ? WHERE id = ?",
                (op["suffix"], op["id"]))


def op_element_insert(cur, op):
    for e in op["elements"]:
        cur.execute("INSERT INTO elements VALUES (?,?,?,?,?)",
                    (e["id"], e["formato_dominio"], e["regla"], e.get("ref_decision"),
                     e.get("estado", "active")))


def op_store_record_upsert(cur, op):
    cur.execute("INSERT OR REPLACE INTO store_records VALUES (?,?,?)",
                (op["store_id"], op["registro"], op["composicion"]))


def op_literal_insert(cur, op):
    for l in op["literals"]:
        cur.execute("INSERT INTO domain_literals VALUES (?,?)", (l["literal"], l["fuente"]))


def op_flow_add(cur, op):
    """Alta de flujo nuevo: entra en diccionario Y figura, misma ruta (TGD_03 §10)."""
    cur.execute("INSERT INTO flows (nivel, etiqueta, composicion, origen, destino) VALUES (?,?,?,?,?)",
                (op["nivel"], op["etiqueta"], op["composicion"], op["origen"], op["destino"]))
    cur.execute("INSERT INTO figure_labels (nivel, etiqueta, origen, destino) VALUES (?,?,?,?)",
                (op["nivel"], op["etiqueta"], op["origen"], op["destino"]))


def op_flow_set(cur, op):
    """Versiona un flujo: depreca las versiones activas previas (flujos Y etiquetas
    de figura con esa clave nivel/etiqueta) e inserta la nueva en ambas tablas."""
    for tabla in ("flows", "figure_labels"):
        cur.execute(
            f"UPDATE {tabla} SET estado='deprecated', motivo=? WHERE nivel=? AND etiqueta=? AND estado='active'",
            (op["motivo"], op["nivel"], op["etiqueta"]))
    cur.execute("INSERT INTO flows (nivel, etiqueta, composicion, origen, destino) VALUES (?,?,?,?,?)",
                (op["nivel"], op["etiqueta"], op["composicion"], op["origen"], op["destino"]))
    cur.execute("INSERT INTO figure_labels (nivel, etiqueta, origen, destino) VALUES (?,?,?,?)",
                (op["nivel"], op["etiqueta"], op["origen"], op["destino"]))


def op_flow_route_add(cur, op):
    """Añade una RUTA extra a un flujo existente (remediación H05: el nivel de
    cotejo es la ruta, no el par nivel/etiqueta). Verifica que la entrada de
    diccionario exista y depreca rutas de figura obsoletas si la spec lo pide."""
    fila = cur.execute(
        "SELECT composicion FROM flows WHERE estado='active' AND nivel=? AND etiqueta=?",
        (op["nivel"], op["etiqueta"])).fetchone()
    if fila is None:
        raise RuntimeError(f"flow_route_add: no existe entrada activa nivel {op['nivel']} "
                           f"etiqueta '{op['etiqueta']}' — usar flow_add para flujos nuevos")
    cur.execute("INSERT INTO flows (nivel, etiqueta, composicion, origen, destino) VALUES (?,?,?,?,?)",
                (op["nivel"], op["etiqueta"], fila[0], op["origen"], op["destino"]))
    cur.execute("INSERT INTO figure_labels (nivel, etiqueta, origen, destino) VALUES (?,?,?,?)",
                (op["nivel"], op["etiqueta"], op["origen"], op["destino"]))


def op_label_deprecate(cur, op):
    """Depreca filas de figure_labels (o flows) que cumplen la condición exacta
    de la spec (nivel, etiqueta, origen, destino [, estado]). Event sourcing:
    nunca DELETE físico (DELETE_PHYSICAL, ADR-010). Si la spec trae 'only_id',
    depreca únicamente esa fila (corrección quirúrgica, v2.1)."""
    tabla = {"flows": "flows", "labels": "figure_labels"}[op["tabla"]]
    if op.get("only_id") is not None:
        cur.execute(f"UPDATE {tabla} SET estado='deprecated', motivo=? WHERE id=?",
                    (op["motivo"], op["only_id"]))
    elif op.get("reactivar_id") is not None:
        # v2.1 (corrección quirúrgica): reactivar una fila deprecada por id; el
        # motivo de la reactivación queda en la fila.
        cur.execute(f"UPDATE {tabla} SET estado='active', motivo=? WHERE id=?",
                    (op["motivo"], op["reactivar_id"]))
    else:
        cur.execute(
            f"UPDATE {tabla} SET estado='deprecated', motivo=? "
            f"WHERE nivel=? AND etiqueta=? AND origen=? AND destino=? AND estado=?",
            (op["motivo"], op["nivel"], op["etiqueta"], op["origen"], op["destino"],
             op.get("estado", "active")))


def op_dependency_add(cur, op):
    for d in op["edges"]:
        cur.execute("INSERT OR IGNORE INTO dependencies (origen, destino, tipo_arista) "
                    "VALUES (?,?,?)", (d["origen"], d["destino"], d["tipo_arista"]))


def op_dependency_deprecate(cur, op):
    """El grafo no borra aristas: decaen con motivo (event sourcing, ADR-010).
    Reparada en la fase 4 (ADR-015): la versión v2 apilaba el sufijo ' (retirada:
    …)' sobre tipo_arista y el CHECK de la columna lo abortaba — la operación
    existía pero era inejecutable (changeset #14 lo demostró). Ahora usa las
    columnas estado/motivo, el mismo mecanismo que flows y figure_labels."""
    for d in op["edges"]:
        cur.execute(
            "UPDATE dependencies SET estado='deprecated', motivo=? "
            "WHERE origen=? AND destino=? AND tipo_arista=? AND COALESCE(estado,'active')='active'",
            (d["motivo"], d["origen"], d["destino"], d["tipo_arista"]))
        if cur.rowcount == 0:
            raise RuntimeError(f"dependency_deprecate: la arista {d['origen']} -"
                               f"{d['tipo_arista']}-> {d['destino']} no está activa (fail-closed)")


def op_delivery_insert(cur, op):
    """H10: registra un ZIP del hijo con su sha256 y GSH del manifiesto."""
    import hashlib as _h
    import json as _j
    import zipfile as _z
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta = op.get("ruta") or op["nombre"]
    if not os.path.isabs(ruta):
        ruta = os.path.join(raiz, ruta)
    if not os.path.isfile(ruta):
        raise RuntimeError(f"DELIVERY_ZIP_AUSENTE: {ruta}")
    sha = _h.sha256(open(ruta, "rb").read()).hexdigest()
    if sha != str(op["sha256"]).lower():
        raise RuntimeError("DELIVERY_SHA_NO_COINCIDE")
    with _z.ZipFile(ruta) as z:
        nombres = [n for n in z.namelist()
                   if n.endswith("02_Base_Datos/STATE_MANIFEST.json")]
        if len(nombres) != 1:
            raise RuntimeError("DELIVERY_MANIFIESTO_NO_UNICO")
        man = _j.loads(z.read(nombres[0]))
    gsh = (man.get("anclajes") or {}).get("global_state_hash")
    if not gsh or str(op.get("gsh")) != str(gsh):
        raise RuntimeError("DELIVERY_GSH_NO_COINCIDE")
    if cur.execute("SELECT 1 FROM deliverables WHERE nombre=? AND sha256=?",
                   (op["nombre"], sha)).fetchone():
        return
    cur.execute("INSERT INTO deliverables (nombre,sha256,gsh,changeset_id) "
                "VALUES (?,?,?,?)",
                (op["nombre"], sha, gsh, op.get("changeset_id")))


def op_contract_sync(cur, op):
    """Re-ancla los contratos AST dentro de la transacción (P3)."""
    directorio = os.path.dirname(os.path.abspath(__file__))
    tgd_contract_scan.sincronizar(cur.connection, directorio)
    import tgd_graph as _g
    _g.reparar_derivacion_usa(cur)


def op_store_writer_declare(cur, op):
    """Declara los escritores completos de un almacén (remediación H08/ADR-013):
    stores.writer conserva el escritor primario (compatibilidad de la vista);
    la tabla store_writers lleva el multiconjunto exacto writer→registro."""
    cur.execute("INSERT OR REPLACE INTO store_writers VALUES (?,?,?,?)",
                (op["store_id"], op["writer"], op["registro"], op["motivo"]))
    # si es el escritor primario, la fila de stores lo refleja
    if op.get("primario"):
        cur.execute("UPDATE stores SET writer=? WHERE id=?", (op["writer"], op["store_id"]))


def op_entity_upsert(cur, op):
    for e in op["entities"]:
        cur.execute("INSERT OR REPLACE INTO entities VALUES (?,?,?,?,?,?)",
                    (e["id"], e["kind"], e["name"], e.get("descripcion"),
                     e.get("hash_identidad"), e.get("ref_decision")))


def op_debt_insert(cur, op):
    """Registra una deuda declarada (PDR-007): id, hallazgo, motivo, estado."""
    for d in op["debts"]:
        cur.execute("INSERT INTO debts VALUES (?,?,?,?,?,?,?)",
                    (d["id"], d["hallazgo"], d["categoria"], d["motivo"],
                     d["fecha"], d.get("plazo"), d.get("estado", "declarada")))


def op_debt_update(cur, op):
    cur.execute("UPDATE debts SET estado=?, motivo=motivo || ? WHERE id=?",
                (op["estado"], op.get("nota", ""), op["id"]))


def op_task_upsert(cur, op):
    """F22-L (ADR-039): registra o transiciona tareas de gobernanza. La lista
    `tareas` mezcla registros nuevos (con fase+objetivo) y transiciones (solo
    id + campos a cambiar) — una sola op, INSERT para lo nuevo y UPDATE
    declarado para lo demás; el check TASKS del validate exige coherencia."""
    for t in op["tareas"]:
        if not t.get("id") or not t.get("fase") or not t.get("objetivo"):
            raise RuntimeError("TASK_CAMPOS_REQUERIDOS: id, fase y objetivo son "
                               "obligatorios (la tarea se gobierna por contenido)")
        if "estado" in t and t["estado"] not in ("pendiente", "en_progreso",
                                                 "completada", "abortada",
                                                 "saltada_con_declaracion"):
            raise RuntimeError(f"TASK_ESTADO_INVALIDO: {t['estado']!r}")
        if "prioridad" in t and int(t["prioridad"]) not in (1, 2, 3):
            raise RuntimeError(f"TASK_PRIORIDAD_INVALIDA: {t['prioridad']!r}")
        previa = cur.execute("SELECT id FROM tasks WHERE id=?", (t["id"],)).fetchone()
        if previa is None:
            cur.execute("INSERT INTO tasks (id, fase, objetivo, estado, prioridad, "
                        "changeset_id, criterio_completitud, evidencia, motivo_salto) "
                        "VALUES (?,?,?,?,?,?,?,?,?)",
                        (t["id"], t["fase"], t["objetivo"], t.get("estado", "pendiente"),
                         int(t.get("prioridad", 3)), t.get("changeset_id"),
                         t.get("criterio_completitud", ""), t.get("evidencia", ""),
                         t.get("motivo_salto")))
        else:
            # F22-Q-T10 (ADR-050): jurisdicción explícita (I5); NULL = pre-ley.
            if "reservada_a" in t and "reservada_a" in {
                    r[1] for r in cur.execute("PRAGMA table_info(tasks)")}:
                t = dict(t)
                cur.execute("UPDATE tasks SET reservada_a=? WHERE id=?",
                            (t.pop("reservada_a"), t["id"]))
            campos = [c for c in ("estado", "prioridad", "changeset_id",
                                  "criterio_completitud", "evidencia",
                                  "motivo_salto", "objetivo") if c in t]
            if not campos:
                raise RuntimeError("TASK_UPDATE_VACIO: la transición debe declarar "
                                   "al menos un campo (estado/evidencia/…)")
            cur.execute(f"UPDATE tasks SET {','.join(c + '=?' for c in campos)} WHERE id=?",
                        [t[c] for c in campos] + [t["id"]])


def op_meta_set(cur, op):
    """Fase 12 (A11-H02): la puerta interna verifica lo mismo que la pared —
    las claves reservadas del ancla son del sistema, la spec no las toca
    (bypass del preflight incluido; el contracaso de clave libre pasa)."""
    if op["key"] in CLAVES_META_RESERVADAS:
        raise RuntimeError(f"META_RESERVADA: la clave {op['key']!r} es del sistema "
                           "(GLOBAL_STATE_HASH · SCHEMA_VERSION · TX_OWNER · PROYECTO_ID · "
                           "MEMORIA_GENERACION) — no se escribe por spec (A11-H02, fase 12)")
    cur.execute("INSERT OR REPLACE INTO ssot_meta VALUES (?,?)", (op["key"], op["value"]))


def op_capability_declare(cur, op):
    """Fase 7.5 (NEW-J, Oleada D — ADR-011/ADR-013 aplicados): declara una
    herramienta externa (MCP, plugin, skill del entorno) ANTES de absorberla.
    El contrato se registra con generador='capability_declare' y refs_nivel1
    citando la decisión accepted que AUTORIZA su naturalización tras
    probación en sandbox. Sin esta declaración, el cotejo de contratos
    reporta la absorción (ABSORPTION_GATE_BYPASS): el gate deja de ser ⑤b
    puro y gana su capa procesal en el núcleo.
    Reparación P22 (changeset #71): (1) sin 'autoriza' el abort es ESTRUCTURADO
    con el código del criterio (ABSORPTION_GATE_BYPASS), no un KeyError mudo;
    (2) el INSERT respeta las columnas reales de contracts (extraer_contrato
    trae claves de más: n_simbolos, tamano… que no son columnas); (3) la
    autorización queda en el GRAFO: la herramienta se declara como entidad
    lógica y la decisión gana la arista 'autoriza' — el precedente del taller
    (ADR-012 -autoriza-> tgd_validate.py) garantiza extremos declarados (H06)
    y cero huérfanos (H07)."""
    import tgd_contract_scan as S
    import datetime
    columnas = ("ruta_archivo", "limite_tamano", "limite_exports", "limite_fanout",
                "simbolos", "conexiones", "refs_nivel1", "version", "hash_codigo",
                "generador", "ts_sincronizado")
    for cap in op["capabilities"]:
        if not cap.get("autoriza"):
            raise RuntimeError("ABSORPTION_GATE_BYPASS: capability_declare sin 'autoriza' — "
                               "toda absorción de herramienta externa exige la decisión "
                               "accepted de Nivel 1 que la autoriza (ADR-011/ADR-013, NEW-J)")
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), cap["archivo"])
        if not os.path.isfile(ruta):
            raise RuntimeError(f"capability_declare: {cap['archivo']!r} no existe en el motor "
                               "— declarar herramientas REALES (fail-closed)")
        fila = cur.execute("SELECT estado FROM decisions WHERE id=?", (cap["autoriza"],)).fetchone()
        if fila is None or fila[0] != "accepted":
            raise RuntimeError(f"capability_declare: autoriza {cap['autoriza']!r} no es una "
                               "decisión accepted — toda absorción exige autorización de "
                               "Nivel 1 (ADR-011, NEW-J)")
        contrato = S.extraer_contrato(ruta)
        contrato["generador"] = "capability_declare"
        contrato["refs_nivel1"] = " ".join(sorted(set(
            (contrato.get("refs_nivel1") or "").split() + [cap["autoriza"]])))
        contrato["ts_sincronizado"] = datetime.date.today().isoformat()
        cur.execute(f"INSERT OR REPLACE INTO contracts ({','.join(columnas)}) "
                    f"VALUES ({','.join('?' * len(columnas))})",
                    tuple(contrato[c] for c in columnas))
        # La herramienta entra al grafo de impacto como entidad lógica para que
        # la arista de autorización tenga extremos declarados (H06) y no deje
        # huérfanos (H07) — mismo patrón que el taller usó con tgd_validate.py.
        cur.execute("INSERT OR REPLACE INTO entities VALUES (?,?,?,?,?,?)",
                    (cap["archivo"], "almacen_logico",
                     cap.get("name") or cap["archivo"],
                     "Herramienta externa declarada ante el gate de absorción "
                     "(capability_declare): " + cap.get("descripcion", ""),
                     None, cap["autoriza"]))
        cur.execute("INSERT OR IGNORE INTO dependencies (origen, destino, tipo_arista) "
                    "VALUES (?,?, 'autoriza')",
                    (cap["autoriza"], cap["archivo"]))


def op_bindings_upsert(cur, op):
    """Fase 7.5 (ADR-017, Oleada C): siembra o re-ancla un binding de dominio.
    Los bindings no crean hechos nuevos: extraen nombres que ya viven en los
    datos del proyecto y los referencian a la decisión que los autoriza."""
    for b in op["bindings"]:
        cur.execute(
            "INSERT OR REPLACE INTO domain_bindings (clave, valor, tipo_valor, descripcion, "
            "ref_decision, estado) VALUES (?,?,?,?,?,COALESCE("
            "(SELECT estado FROM domain_bindings WHERE clave=?), 'active'))",
            (b["clave"], b["valor"], b["tipo_valor"], b["descripcion"],
             b["ref_decision"], b["clave"]))
        if cur.rowcount == 0:
            raise RuntimeError(f"bindings_upsert: clave {b['clave']!r} rechazada (fail-closed)")



OPERACIONES = {nombre[3:]: fn for nombre, fn in list(globals().items()) if nombre.startswith("op_")}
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
OPERACIONES["delivery_insert"] = op_delivery_insert
OPERACIONES["absorcion_abrir"] = tgd_telemetry.op_absorcion_abrir
OPERACIONES["absorcion_cerrar"] = tgd_telemetry.op_absorcion_cerrar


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
  estado    TEXT NOT NULL DEFAULT 'declarada' CHECK (estado IN ('declarada','revisada','cerrada'))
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


def aplicar_spec(spec: dict, log=print):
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
    try:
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
            OPERACIONES[tipo](cur, op)
            n += 1
            resumen = op.get("id") or op.get("code") or op.get("store_id") or op.get("etiqueta") \
                or op.get("edges", [{}])[:1] and (op.get("edges", [{}])[0].get("origen", "")
                    if op.get("edges") else "") or ""
            log(f"[TX]   op {n:02d} · {tipo:22s} {resumen}")
        # re-anclar contratos si la spec lo pide (contratos son tablas gobernadas:
        # deben refrescar DENTRO de la misma transacción que cambia el código)
        if spec.get("contract_sync"):
            tgd_contract_scan.sincronizar(conn, os.path.dirname(os.path.abspath(__file__)))
            import tgd_graph as _g
            _g.reparar_derivacion_usa(cur)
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
            for _u16 in [(spec, "spec")] + [(o, o.get("op")) for o in spec["operations"]
                                            if isinstance(o, dict)]:
                _pid16 = _arb.patron_de(_u16[1], cur=cur)
                if _pid16 is None:
                    continue
                _v16 = _arb.clasificar_op(_u16[0], _pid16, cur=cur)
                if _v16 == "conforme":
                    _exitos16.add(_pid16)
                elif _v16 == "variante":
                    _dv16 = _arb.divergentes_de(_u16[0], _pid16, cur=cur)
                    _props16.append(((_u16[0].get("op") if _u16[1] != "spec" else "spec"),
                                     _pid16, _dv16))
            for _pid16 in sorted(_exitos16):
                cur.execute(
                    "UPDATE system_patterns SET success_count = success_count + 1, "
                    "last_success_cs = ?, first_seen_cs = COALESCE(first_seen_cs, ?) "
                    "WHERE patron_id=? AND (last_success_cs IS NULL OR last_success_cs < ?)",
                    (_cs16, _cs16, _pid16, _cs16))
            for _ot16, _pid16, _dv16 in _props16:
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
        # F21 (ADR-031 §registro): el análisis verificado por la pared queda
        # registrado como evento gobernado — el MOTOR escribe la respuesta del
        # grafo (tocados, dependientes, no visibles), no la afirmación de la
        # spec: consultable por SELECT sobre el diario, changeset a changeset.
        # Inline sin función nueva (29/30 exports — techo F13 respetado).
        _imp21 = (_sal or {}).get("impacto") or {}
        for _n21, _v21 in sorted(_imp21.get("tocados", {}).items()):
            cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                        "VALUES (?,?,?,?)", (int(cs_previsto), "tocado", _n21, _v21))
        for _n21, _deps21 in sorted(_imp21.get("dependientes", {}).items()):
            for _d21 in _deps21:
                cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                            "VALUES (?,?,?,?)", (int(cs_previsto), "dependiente", _d21,
                                                 f"grafo:{_n21}"))
        for _m21 in _imp21.get("no_visibles_requeridos", []):
            cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                        "VALUES (?,?,?,?)", (int(cs_previsto), "no_visible", _m21,
                                             "contract_sync:drift"))
        for _t21, _v21 in _imp21.get("no_visibles_por_tipo", []):
            cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                        "VALUES (?,?,?,?)", (int(cs_previsto), "no_visible_por_tipo",
                                             _t21, _v21))
        # F22-C (CS-B, ADR-035): la respuesta TRANSITIVA del grafo también
        # es evento gobernado — el motor registra la clausura filtrada que
        # la pared exigió (rol dependiente_transitivo, via con total/tope).
        _tot21 = int(_imp21.get("nodos_transitivos_total", 0) or 0)
        for _n21 in _imp21.get("nodos_transitivos", []):
            cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                        "VALUES (?,?,?,?)", (int(cs_previsto),
                                             "dependiente_transitivo", _n21,
                                             f"clausura_filtrada:{_tot21}/tope34"))
        # F22-G (ADR-033, ADR-034): el motor deriva del SSoT los nodos y
        # aristas que esta spec hace visibles (criteria_insert, contract_sync)
        # — ANTES de fijar h1: lo derivado entra al GLOBAL_STATE_HASH y es
        # idéntico en cualquier máquina. La declaración de impacto de la spec
        # (ADR-031) queda COMPLEMENTADA, no sustituida: el agente declara lo
        # que el sistema no puede derivar (deudas, meta, decisiones sin ref).
        _nodos_g, _aristas_g, _hechos_g = tgd_graph.derivar_grafo(cur, spec)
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
            _rep_g = tgd_graph.reparar_derivacion_usa(cur)
            if _rep_g:
                log(f"[GRAFO] reparación F22-I (ADR-037): {_rep_g} arista(s) "
                    "'usa' re-derivadas de contracts.conexiones")
        # F22-I (ADR-038 §OBS-1): si el taller (o una copia de batería que
        # declara su entrega) tiene registrada una entrega cuyo GSH == h0
        # (el padre de ESTE commit), la entrega avanza con el commit — el
        # taller sigue "entregándose a sí mismo" entre empaquetados reales;
        # OBS-1 no se rompe por el flujo legítimo de trabajo. El registro
        # manual (empaquetado/restore) queda como fuente primaria.
        h1 = C.state_hash(conn)
        if C.tabla_existe(conn, "deliverables"):
            cur.execute("UPDATE deliverables SET gsh=?, changeset_id=? "
                        "WHERE gsh=?", (h1, int(cs_previsto), h0))
        cur.execute("UPDATE changesets SET state_hash_after=? WHERE id=?",
                    (h1, int(cs_previsto)))
        cur.execute("UPDATE ssot_meta SET value = ? WHERE key = 'GLOBAL_STATE_HASH'", (h1,))
        cerrar_tx(conn)
        cs = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
        log(f"[TX] COMMIT · changeset #{cs} · {n} operaciones · hash final: {h1}")
        C.checkpoint_cerrado(conn)
        return h0, h1, cs, n
    except Exception as exc:
        conn.rollback()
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
            conn.execute("INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado) "
                         "VALUES (datetime('now'), ?, ?, ?, 0, 'abortado')",
                         (f"ABORT tgd_amend: {exc}", h_abort, h_abort))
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
    args = ap.parse_args()
    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    if args.expect_hash:
        spec["expect_hash"] = args.expect_hash
    try:
        aplicar_spec(spec)
    except RuntimeError as exc:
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

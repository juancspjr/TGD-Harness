#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tgd_amend_ops.py ? operaciones tipadas extra?das de tgd_amend.py.

DEUDA-DIVISION-AMEND: divisi?n por dominio funcional bajo el l?mite F13.
El comportamiento es id?ntico; la puerta re-exporta estos s?mbolos.
Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO dentro de la tx del amend).
"""
import json
import os
import re

import tgd_common as C
import tgd_contract_scan
from tgd_checkpoint_integration import (limpiar_snapshots_checkpoint, limpiar_un_snapshot,
                                        ruta_checkpoint_segura)

CLAVES_META_RESERVADAS = frozenset({"GLOBAL_STATE_HASH", "SCHEMA_VERSION",
                                     "TX_OWNER", "PROYECTO_ID", "MEMORIA_GENERACION",
                                     "CHECKPOINT_ARTIFACT_ROOT", "CHECKPOINT_LEGACY_METADATA"})
RAIZ_ARTEFACTOS_CHECKPOINT = "04_Evidencia_Correcciones/checkpoints"


def op_decision_upsert(cur, op):
    """Decisi?n inmutable: mismo id + mismo contenido = no-op; cambio = ID nuevo.

    Toda nueva decisi?n accepted exige proponente/evaluador distintos. Si
    supersedes, el objetivo debe existir y la enmienda debe estar declarada.
    """
    columnas = {r[1] for r in cur.execute("PRAGMA table_info(decisions)")}
    firma = "proponente_id" in columnas
    valores = (op["id"], op["domain"], op["title"], op.get("estado", "accepted"),
               op.get("fecha", "2026-11-02"), op["decision_txt"],
               op.get("nota_enmienda"), op.get("supersedes"), op.get("replaced_by"))
    if firma:
        valores += (op.get("proponente_id"), op.get("evaluador_id"))
    fila = cur.execute("SELECT * FROM decisions WHERE id=?", (op["id"],)).fetchone()
    if fila is not None:
        actual = tuple(fila[:len(valores)])
        if actual == valores:
            return
        # El contenido es inmutable; solo el ciclo de vida puede retirarse y
        # ?nicamente si existe una decisi?n sustituta accepted que lo supersede.
        contenido = (1, 2, 4, 5, 6, 7, 9, 10) if firma else (1, 2, 4, 5, 6, 7)
        # SUP (2026-12-12): filas pre-firma (proponente/evaluador NULL) no
        # tienen firmantes que preservar: el retiro lo firman los autores de
        # la sustituta (par distinto exigido abajo) y la guarda dura ?sustituta
        # accepted que declara supersedes? se mantiene intacta.
        if firma and actual[9] is None and actual[10] is None:
            contenido = (1, 2, 4, 5, 6, 7)
        mismo_texto = all(actual[i] == valores[i] for i in contenido)
        old_estado = actual[3]
        if mismo_texto and old_estado == "accepted" and op.get("estado") == "superseded" \
                and op.get("replaced_by") and op.get("proponente_id") and op.get("evaluador_id") \
                and op["proponente_id"] != op["evaluador_id"]:
            sustituta = cur.execute("SELECT estado,supersedes FROM decisions WHERE id=?",
                                    (op["replaced_by"],)).fetchone()
            if sustituta and sustituta[0] == "accepted" and sustituta[1] == op["id"]:
                cur.execute("UPDATE decisions SET estado='superseded', replaced_by=? WHERE id=?",
                            (op["replaced_by"], op["id"]))
                return
        raise RuntimeError("DECISION_INMUTABLE: el id ya existe con otro texto o sin "
                           "sustituta accepted; crear un id nuevo y declarar supersedes")
    if firma:
        prop, eva = op.get("proponente_id"), op.get("evaluador_id")
        if not prop or not eva or prop == eva:
            raise RuntimeError("DECISION_SIN_REVISION: proponente/evaluador deben existir y ser distintos")
    if op.get("supersedes"):
        if not op.get("nota_enmienda"):
            raise RuntimeError("DECISION_SUPERSEDE_SIN_NOTA")
        if cur.execute("SELECT 1 FROM decisions WHERE id=?", (op["supersedes"],)).fetchone() is None:
            raise RuntimeError("DECISION_SUPERSEDE_AUSENTE")
    if firma:
        cur.execute("INSERT INTO decisions (id, domain, title, estado, fecha, decision_txt, "
                    "nota_enmienda, supersedes, replaced_by, proponente_id, evaluador_id) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?)", valores)
    else:
        cur.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)", valores)


def op_decision_retire(cur, op):
    """Retira una decisi?n accepted sin reescribir su contenido.

    Exige una sustituta accepted que declare supersedes=<id>, revisores
    distintos y nota. Solo actualiza estado/replaced_by.
    """
    fila = cur.execute("SELECT estado FROM decisions WHERE id=?", (op["id"],)).fetchone()
    if fila is None or fila[0] != "accepted":
        raise RuntimeError("DECISION_RETIRE_NO_ACCEPTED")
    prop, eva = op.get("proponente_id"), op.get("evaluador_id")
    if not prop or not eva or prop == eva or not op.get("nota_enmienda"):
        raise RuntimeError("DECISION_RETIRE_SIN_REVISION")
    sustituta = cur.execute("SELECT estado,supersedes FROM decisions WHERE id=?",
                            (op.get("replaced_by"),)).fetchone()
    if not sustituta or sustituta[0] != "accepted" or sustituta[1] != op["id"]:
        raise RuntimeError("DECISION_RETIRE_SIN_SUSTITUTA")
    cur.execute("UPDATE decisions SET estado='superseded', replaced_by=? WHERE id=?",
                (op["replaced_by"], op["id"]))


def op_criteria_insert(cur, op):
    """Registra criterios verificables (código estable único, ADR-006). Con
    'suffix' (+code) amplía el texto de un criterio existente (versión nueva,
    no borrado — la antigua op_criteria_amend, fusionada aquí)."""
    if op.get("suffix"):
        cur.execute("UPDATE criteria SET criterion = criterion || ? WHERE code = ?",
                    (op["suffix"], op["code"]))
        return
    for c in op["criteria"]:
        cur.execute("INSERT INTO criteria (code, decision_id, criterion, severity, cotejo) "
                    "VALUES (?,?,?,?,?)",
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


def op_contract_sync(cur, op):
    """Re-ancla los contratos AST dentro de la transacción (P3)."""
    directorio = os.path.dirname(os.path.abspath(__file__))
    tgd_contract_scan.sincronizar(cur.connection, directorio)


def op_delivery_update(cur, op):
    """#105 · registra el ZIP real: sha recalculado y GSH de su manifiesto.
    No lee el estado vivo (eso era la tautología de OBS-1). Fail-closed."""
    import json as _j
    import zipfile
    from pathlib import Path as _P
    raiz = _P(__file__).resolve().parents[2]
    nombre = op["nombre"]
    ruta = _P(op["ruta"]) if op.get("ruta") else raiz / str(nombre)
    if not ruta.is_absolute():
        ruta = raiz / ruta
    if not ruta.is_file():
        raise RuntimeError(f"delivery_update: ZIP {nombre!r} ausente")
    sha = C.file_sha256(ruta)
    if sha != str(op["sha256"]).lower():
        raise RuntimeError(f"delivery_update: sha256 no coincide ({sha[:12]}…)")
    try:
        with zipfile.ZipFile(ruta) as z:
            d = _j.loads(z.read("taller/02_Base_Datos/STATE_MANIFEST.json"))
        gsh = (d.get("anclajes") or {}).get("global_state_hash")
    except (OSError, KeyError, ValueError, zipfile.BadZipFile) as exc:
        raise RuntimeError(f"delivery_update: ZIP sin manifiesto ({exc})")
    if not gsh or (op.get("gsh") and str(op["gsh"]) != str(gsh)):
        raise RuntimeError("delivery_update: GSH del manifiesto no coteja")
    cur.execute("UPDATE deliverables SET nombre=?, sha256=?, gsh=?, "
                "changeset_id=? WHERE id=?",
                (nombre, sha, gsh, op.get("changeset_id"), op["id"]))


def op_store_writer_declare(cur, op):
    """Declara los escritores completos de un almacén (remediación H08/ADR-013):
    stores.writer conserva el escritor primario (compatibilidad de la vista);
    la tabla store_writers lleva el multiconjunto exacto writer→registro."""
    cur.execute("INSERT OR REPLACE INTO store_writers VALUES (?,?,?,?)",
                (op["store_id"], op["writer"], op["registro"], op["motivo"]))
    # si es el escritor primario, la fila de stores lo refleja
    if op.get("primario"):
        cur.execute("UPDATE stores SET writer=? WHERE id=?", (op["writer"], op["store_id"]))


def op_capability_ventana(cur, op):
    """#101: fija la ventana (y opcionalmente el gsh_prueba) de una capacidad
    sin tocar estado/funcional; evita el guard N/N del upsert completo."""
    for c in op["cambios"]:
        if not c.get("id") or not c.get("ventana"):
            raise RuntimeError("CAPABILITY_VENTANA_INCOMPLETA: id y ventana son obligatorios")
        cur.execute("UPDATE capabilities SET ventana=?, gsh_prueba=COALESCE(?, gsh_prueba) "
                    "WHERE id=?", (c["ventana"], c.get("gsh_prueba"), c["id"]))
        if cur.rowcount != 1:
            raise RuntimeError("CAPABILITY_VENTANA_AUSENTE: " + str(c["id"]))


def op_capability_rewire(cur, op):
    """C5 calidad (2026-12-11): completa una deduplicacion ya declarada —
    mueve los enlaces (modulos/checks/criterios) de una capacidad RETIRADA
    a su destino y borra los del origen con las aristas entre ambas.
    Fail-closed: el origen debe estar RETIRADA y el destino debe existir."""
    desde, hacia = op["desde"], op["hacia"]
    est = cur.execute("SELECT estado FROM capabilities WHERE id=?", (desde,)).fetchone()
    if not est or est[0] != "RETIRADA":
        raise RuntimeError("CAPABILITY_REWIRE_NO_RETIRADA: " + str(desde))
    if not cur.execute("SELECT 1 FROM capabilities WHERE id=?", (hacia,)).fetchone():
        raise RuntimeError("CAPABILITY_REWIRE_DESTINO_AUSENTE: " + str(hacia))
    for tabla, col in (("capability_modules", "ruta_archivo"),
                       ("capability_checks", "check_code"),
                       ("capability_criteria", "criterion_code")):
        cur.execute(f"INSERT OR IGNORE INTO {tabla} (capability_id, {col}) "
                    f"SELECT ?, {col} FROM {tabla} WHERE capability_id=?", (hacia, desde))
        cur.execute(f"DELETE FROM {tabla} WHERE capability_id=?", (desde,))
    cur.execute("DELETE FROM capability_edges WHERE (origen=? AND destino=?) "
                "OR (origen=? AND destino=?)", (desde, hacia, hacia, desde))


def op_capability_elements_ref(cur, op):
    """C5b calidad (2026-12-11): fija elements_ref de una capacidad sin tocar
    estado/funcional (cierre de la deduplicacion C09: la fila retirada queda
    declarada con su destino en vez de huerfana para CAP-04). Fail-closed."""
    cur.execute("UPDATE capabilities SET elements_ref=? WHERE id=?",
                (op["elements_ref"], op["id"]))
    if cur.rowcount != 1:
        raise RuntimeError("CAPABILITY_REF_AUSENTE: " + str(op["id"]))


VEREDICTOS_PERMITIDOS = ("REPRODUCIDO", "REFUTADO", "VERDE", "TECHO", "ROJO",
                         "NO_VERIFICADO", "ESPERA-DECISION")


def op_finding_revision(cur, op):
    """Ciclo 4 B3 (2026-12-12): revision manual de un hallazgo sellado sin
    veredicto. El original es inmutable por checkpoint (un UPDATE aborta en
    la base, medido): la revision nace como hallazgo NUEVO enlazado
    (<id>-REV-B3) con el veredicto asignado y el motivo en su cuerpo.
    Fail-closed: el original existe y sigue vacio, la revision no existe,
    el veredicto esta en el enum cerrado y el motivo no esta vacio."""
    import hashlib as _hl
    fila = cur.execute("SELECT hipotesis, comando, salida_hash, veredicto FROM audit_findings "
                       "WHERE finding_id=?", (op["finding_id"],)).fetchone()
    if fila is None:
        raise RuntimeError("FINDING_AUSENTE: " + str(op["finding_id"]))
    if (fila[3] or "").strip():
        raise RuntimeError("FINDING_YA_CON_VEREDICTO: " + str(op["finding_id"]))
    if op["veredicto"] not in VEREDICTOS_PERMITIDOS:
        raise RuntimeError("FINDING_VEREDICTO_INVALIDO: " + str(op["veredicto"]))
    if not str(op.get("motivo") or "").strip():
        raise RuntimeError("FINDING_SIN_MOTIVO: la revision manual exige su porqu?")
    rev_id = op["finding_id"] + "-REV-B3"
    if cur.execute("SELECT 1 FROM audit_findings WHERE finding_id=?", (rev_id,)).fetchone():
        raise RuntimeError("FINDING_REVISION_YA_EXISTE: " + rev_id)
    # La revision escribe hallazgos: exige sesion ABIERTA (trigger de
    # checkpoint). Se reutiliza la abierta mas reciente o se abre una de
    # revision dentro de esta misma TX (mismo formato que abrir_sesion);
    # el registro de la tanda la cierra despues, en su sesion de hallazgo.
    _ses = cur.execute("SELECT session_id FROM audit_sessions WHERE ts_fin IS NULL ORDER BY rowid DESC LIMIT 1").fetchone()
    if _ses:
        _sid = _ses[0]
    else:
        import datetime as _dtb3
        _n = cur.execute("SELECT COUNT(*) FROM audit_sessions WHERE fase=62").fetchone()[0] + 1
        _sid = f"F62-SES-{_n:03d}"
        cur.execute("INSERT INTO audit_sessions (session_id, fase, rol_emisor, agente_id, "
                    "ts_inicio, alcance, veredicto) VALUES (?,?,?,?,?,?, 'EN_CURSO')",
                    (_sid, 62, "auditor", op.get("actor", "amend@motor"),
                     _dtb3.datetime.now(_dtb3.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                     "Revision B3 (finding_revision)"))
    _fase = cur.execute("SELECT fase FROM audit_sessions WHERE session_id=?", (_sid,)).fetchone()
    _hash = _hl.sha256((op["finding_id"] + "|" + op["veredicto"] + "|" + op["motivo"]).encode("utf-8")).hexdigest()
    cur.execute("INSERT INTO audit_findings (finding_id, session_id, fase, tipo, objetivo, "
                "hipotesis, comando, salida_hash, resultado, antes, despues, veredicto) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (rev_id, _sid, (_fase[0] if _fase else "F22-Q-V62"), "test",
                 "Revision B3 de " + op["finding_id"], fila[0], fila[1], _hash,
                 op["veredicto"] if op["veredicto"] in ("REPRODUCIDO", "REFUTADO") else "REPRODUCIDO",
                 json.dumps({"original": op["finding_id"], "motivo": op["motivo"]}, ensure_ascii=False, sort_keys=True),
                 json.dumps({"veredicto_asignado": op["veredicto"]}, ensure_ascii=False, sort_keys=True),
                 op["veredicto"]))


def op_entity_upsert(cur, op):
    for e in op["entities"]:
        cur.execute("INSERT OR REPLACE INTO entities VALUES (?,?,?,?,?,?)",
                    (e["id"], e["kind"], e["name"], e.get("descripcion"),
                     e.get("hash_identidad"), e.get("ref_decision")))


def preparar_schema_v13(conn):
    """Delega la migración de deudas sin añadir un import nuevo a la puerta."""
    import tgd_debt_governance as _dg
    return _dg.preparar_schema_v13(conn)


def preparar_schema_v14(conn):
    """Registry append-only de correcciones de enlaces de tareas."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(task_link_corrections)")}
    if not cols:
        C._DDL_PERMITIDO += 1
        try:
            conn.execute("CREATE TABLE task_link_corrections ("
                         "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                         "task_id TEXT NOT NULL REFERENCES tasks(id), "
                         "original_changeset_id INTEGER NOT NULL, "
                         "corrected_changeset_id INTEGER NOT NULL, "
                         "ref_decision TEXT NOT NULL REFERENCES decisions(id), "
                         "motivo TEXT NOT NULL, fecha TEXT NOT NULL)")
            conn.execute("CREATE UNIQUE INDEX idx_task_link_corrections "
                         "ON task_link_corrections(task_id,original_changeset_id)")
        finally:
            C._DDL_PERMITIDO -= 1
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if fila is None or int(fila[0]) < 14:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','14')")
    C.crear_guard_triggers(conn)


def preparar_schema_v15(conn, fundacion=False, control_sesiones=None):
    """Migración v15 exacta, atómica y rollback-ejecutable por el caller.

    No abre/commitea transacción: exige una ya abierta y usa sólo execute().
    El esquema coincide campo a campo con DISENO_CHECKPOINT_BLOCKS_1244.json;
    no añade identificadores surrogados a cobertura/artefactos. El génesis es
    único, seq=1, prev_hash cero, sin cobertura. La raíz de snapshots es una
    metaclave reservada y queda además bajo el ancla de ssot_meta de NEW-02.
    """
    if not conn.in_transaction:
        raise RuntimeError("CHECKPOINT_TX_REQUIRED: preparar_schema_v15 exige transacción abierta")
    tablas = {
        "checkpoint_blocks": (
            "(block_id TEXT PRIMARY KEY, seq INTEGER NOT NULL UNIQUE, "
            "kind TEXT NOT NULL CHECK (kind IN ('journal','audit','evidence')), "
            "mode TEXT NOT NULL CHECK (mode IN ('hash','snapshot')), "
            "prev_hash TEXT NOT NULL, cuerpo_json TEXT NOT NULL, "
            "block_hash TEXT NOT NULL UNIQUE, firma_hmac TEXT NOT NULL, gsh TEXT NOT NULL, "
            "origen_tipo TEXT NOT NULL, origen_id TEXT NOT NULL, policy_ref TEXT NOT NULL, "
            "created_at TEXT NOT NULL)",
            ("block_id", "seq", "kind", "mode", "prev_hash", "cuerpo_json", "block_hash",
             "firma_hmac", "gsh", "origen_tipo", "origen_id", "policy_ref", "created_at")),
        "checkpoint_coverage": (
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, block_id TEXT NOT NULL "
            "REFERENCES checkpoint_blocks(block_id), scope TEXT NOT NULL, "
            "key_from INTEGER NOT NULL, key_to INTEGER NOT NULL, sha256 TEXT NOT NULL, "
            "n_items INTEGER NOT NULL, UNIQUE (block_id,scope,key_from,key_to), "
            "CHECK (key_from >= 1 AND key_to >= key_from AND n_items > 0))",
            ("id", "block_id", "scope", "key_from", "key_to", "sha256", "n_items")),
        "checkpoint_artifacts": (
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, block_id TEXT NOT NULL "
            "REFERENCES checkpoint_blocks(block_id), kind TEXT NOT NULL, source_path TEXT NOT NULL, "
            "snapshot_path TEXT NOT NULL, sha256 TEXT NOT NULL, bytes INTEGER NOT NULL "
            "CHECK (bytes >= 0), finding_id TEXT NOT NULL, "
            "UNIQUE (block_id,finding_id,source_path))",
            ("id", "block_id", "kind", "source_path", "snapshot_path", "sha256", "bytes", "finding_id")),
    }
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    version = int(fila[0]) if fila and str(fila[0]).isdigit() else 0
    if version > C.SCHEMA_VERSION_SOPORTADA:
        raise RuntimeError(f"CHECKPOINT_SCHEMA_FUTURE: v{version} > v{C.SCHEMA_VERSION_SOPORTADA}")
    for tabla, (ddl, columnas) in tablas.items():
        existe = C.tabla_existe(conn, tabla)
        if not existe:
            if version >= 15 and not fundacion:
                raise RuntimeError("CHECKPOINT_SCHEMA_AUSENTE:" + tabla)
            C._DDL_PERMITIDO += 1
            try:
                conn.execute(f"CREATE TABLE {tabla} {ddl}")
            finally:
                C._DDL_PERMITIDO -= 1
        else:
            reales = tuple(r[1] for r in conn.execute(f"PRAGMA table_info({tabla})"))
            if reales != columnas:
                raise RuntimeError("CHECKPOINT_SCHEMA_DRIFT:" + tabla)
    C.crear_guard_triggers(conn)
    # El backfill precede a los triggers inmutables y usa sólo el CONTROL
    # autorizado. La TX es la única frontera: un fallo restaura los 70 NULL.
    from tgd_checkpoint_legacy import META_KEY as _META_LEGACY, aplicar_backfill
    if version >= 15 and not fundacion and not conn.execute(
            "SELECT 1 FROM ssot_meta WHERE key=?", (_META_LEGACY,)).fetchone():
        raise RuntimeError("SESSION_BACKFILL_METADATA_AUSENTE")
    metadata_legado = aplicar_backfill(conn, control_sesiones)
    import tgd_checkpoints as _cp
    esperados = dict(_cp.disparadores_inmutables())
    presentes = (dict(_cp.inventario_inmutable(conn))
                 if hasattr(_cp, "inventario_inmutable") else dict(conn.execute(
                     "SELECT name,sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'trg_cp_%'")))
    for nombre, sql in esperados.items():
        if presentes.get(nombre) == sql:
            continue
        if version >= 15 and not fundacion:
            raise RuntimeError("CHECKPOINT_TRIGGER_DRIFT:" + nombre)
        if nombre in presentes:
            C._DDL_PERMITIDO += 1
            try:
                conn.execute(f"DROP TRIGGER {nombre}")
            finally:
                C._DDL_PERMITIDO -= 1
        C._DDL_PERMITIDO += 1
        try:
            conn.execute(sql)
        finally:
            C._DDL_PERMITIDO -= 1
    for nombre in sorted(set(presentes) - set(esperados)):
        if version >= 15 and not fundacion:
            raise RuntimeError("CHECKPOINT_TRIGGER_DRIFT:" + nombre)
        C._DDL_PERMITIDO += 1
        try:
            conn.execute(f"DROP TRIGGER {nombre}")
        finally:
            C._DDL_PERMITIDO -= 1
    raiz = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='CHECKPOINT_ARTIFACT_ROOT'").fetchone()
    if raiz is None:
        conn.execute("INSERT INTO ssot_meta (key,value) VALUES ('CHECKPOINT_ARTIFACT_ROOT',?)",
                     (RAIZ_ARTEFACTOS_CHECKPOINT,))
    elif raiz[0] != RAIZ_ARTEFACTOS_CHECKPOINT:
        raise RuntimeError("CHECKPOINT_ARTIFACT_ROOT_DRIFT")
    if version < 15:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','15')")
    genesis = conn.execute(
        "SELECT block_id,seq,kind,mode,prev_hash,cuerpo_json,block_hash,firma_hmac,gsh,"
        "origen_tipo,origen_id,policy_ref,created_at FROM checkpoint_blocks WHERE block_id=?",
        ("CP-GENESIS-15",)).fetchone()
    if genesis is None:
        if conn.execute("SELECT 1 FROM checkpoint_blocks LIMIT 1").fetchone():
            raise RuntimeError("CHECKPOINT_GENESIS_MISSING")
        if version >= 15 and not fundacion:
            raise RuntimeError("CHECKPOINT_GENESIS_MISSING")
        _cp.append_genesis(conn, block_id="CP-GENESIS-15",
                           policy_ref="ADR-CHECKPOINT-BLOCKS-1244")
        genesis = conn.execute(
            "SELECT block_id,seq,kind,mode,prev_hash,cuerpo_json,block_hash,firma_hmac,gsh,"
            "origen_tipo,origen_id,policy_ref,created_at FROM checkpoint_blocks WHERE block_id=?",
            ("CP-GENESIS-15",)).fetchone()
    if genesis is None:
        raise RuntimeError("CHECKPOINT_GENESIS_INVALID: CORE no persistió el génesis")
    try:
        cuerpo = json.loads(genesis[5])
    except (TypeError, ValueError) as exc:
        raise RuntimeError("CHECKPOINT_GENESIS_INVALID: cuerpo_json ilegible") from exc
    prev_cero = isinstance(genesis[4], str) and len(genesis[4]) == 64 and set(genesis[4]) == {"0"}
    hashes_ok = all(isinstance(v, str) and len(v) == 64
                    and all(c in "0123456789abcdef" for c in v)
                    for v in (genesis[6], genesis[7], genesis[8]))
    cuerpo_esperado = {
        "format": 1, "block_id": "CP-GENESIS-15", "seq": 1, "kind": "journal", "mode": "hash",
        "prev_hash": genesis[4], "gsh": genesis[8], "origin_tipo": "migracion", "origin_id": "v15",
        "policy_ref": "ADR-CHECKPOINT-BLOCKS-1244", "created_at": genesis[12],
        "cobertura": [], "artefactos": [],
    }
    if (genesis[0] != "CP-GENESIS-15" or genesis[1] != 1
            or genesis[2] != "journal" or genesis[3] != "hash" or not prev_cero
            or genesis[9] != "migracion" or genesis[10] != "v15"
            or genesis[11] != "ADR-CHECKPOINT-BLOCKS-1244" or not hashes_ok
            or cuerpo != cuerpo_esperado):
        raise RuntimeError("CHECKPOINT_GENESIS_INVALID")
    import tgd_capability_registry as _reg
    _reg.preparar_schema_v16(conn)
    return metadata_legado


def op_debt_insert(cur, op):
    """Registra una deuda con dueño explícito y sello de estado (v13)."""
    import datetime as _dt
    import tgd_debt_governance as _dg
    for d in op["debts"]:
        dueno = str(d.get("dueno") or "").strip()
        if not dueno:
            raise RuntimeError("DEBT_DUENO_REQUERIDO: " + str(d.get("id")))
        fila = {"id": d["id"], "hallazgo": d["hallazgo"], "categoria": d["categoria"],
                "motivo": d["motivo"], "fecha": d["fecha"], "plazo": d.get("plazo"),
                "estado": d.get("estado", "declarada"), "dueno": dueno}
        cur.execute("INSERT INTO debts (id,hallazgo,categoria,motivo,fecha,plazo,estado,dueno,firma,firmada_en) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (fila["id"], fila["hallazgo"], fila["categoria"], fila["motivo"],
                     fila["fecha"], fila["plazo"], fila["estado"], dueno,
                     _dg.firmar(fila), _dt.date.today().isoformat()))


def op_debt_update(cur, op):
    import datetime as _dt
    import tgd_debt_governance as _dg
    campos = ["estado=?", "motivo=motivo || ?"]
    vals = [op["estado"], op.get("nota", "")]
    if "plazo" in op:
        p = str(op["plazo"]).strip()
        if not p or len(p) > 60 or any(c in p for c in "\r\n\t"):
            raise RuntimeError("DEBT_PLAZO_INVALIDO: el plazo debe ser no vacio, <=60 y sin saltos")
        if re.match(r"^\d{4}-\d{2}-\d{2}$", p):
            try:
                _dt.date.fromisoformat(p)
            except ValueError:
                raise RuntimeError(f"DEBT_PLAZO_INVALIDO: {p!r} no es una fecha ISO valida")
        campos.append("plazo=?")
        vals.append(p)
    if "dueno" in op:
        dueno = str(op["dueno"] or "").strip()
        if not dueno:
            raise RuntimeError("DEBT_DUENO_REQUERIDO: " + str(op["id"]))
        campos.append("dueno=?")
        vals.append(dueno)
    vals.append(op["id"])
    cur.execute(f"UPDATE debts SET {', '.join(campos)} WHERE id=?", vals)
    cols = [r[1] for r in cur.execute("PRAGMA table_info(debts)")]
    fila = cur.execute("SELECT * FROM debts WHERE id=?", (op["id"],)).fetchone()
    if fila is None:
        raise RuntimeError("DEBT_INEXISTENTE: " + str(op["id"]))
    d = dict(zip(cols, fila))
    cur.execute("UPDATE debts SET firma=?, firmada_en=? WHERE id=?",
                (_dg.firmar(d), _dt.date.today().isoformat(), op["id"]))


def _cambioset_aplicado(cur, cs):
    fila = cur.execute("SELECT estado FROM changesets WHERE id=?", (cs,)).fetchone()
    return bool(fila and fila[0] == "aplicado")


def op_task_link_correct(cur, op):
    """Añade una corrección append-only sin reescribir el enlace original."""
    for c in op["correcciones"]:
        tid = c["task_id"]
        original = int(c["original_changeset_id"])
        corregido = int(c["corrected_changeset_id"])
        tarea = cur.execute("SELECT changeset_id FROM tasks WHERE id=?", (tid,)).fetchone()
        if tarea is None or tarea[0] != original:
            raise RuntimeError(f"TASK_LINK_ORIGEN_INVALIDO:{tid}")
        if not _cambioset_aplicado(cur, corregido):
            raise RuntimeError(f"TASK_CHANGESET_NO_APLICADO:{tid}:{corregido}")
        decision = cur.execute("SELECT estado FROM decisions WHERE id=?", (c["ref_decision"],)).fetchone()
        if decision is None or decision[0] != "accepted":
            raise RuntimeError(f"TASK_LINK_DECISION_INVALIDA:{tid}")
        cur.execute("INSERT INTO task_link_corrections "
                    "(task_id,original_changeset_id,corrected_changeset_id,ref_decision,motivo,fecha) "
                    "VALUES (?,?,?,?,?,?)",
                    (tid, original, corregido, c["ref_decision"], c["motivo"], c["fecha"]))


def op_task_upsert(cur, op):
    """F22-L (ADR-039): registra o transiciona tareas de gobernanza. La lista
    `tareas` mezcla registros nuevos (con fase+objetivo) y transiciones (solo
    id + campos a cambiar) — una sola op, INSERT para lo nuevo y UPDATE
    declarado para lo demás; el check TASKS del validate exige coherencia."""
    for t in op["tareas"]:
        # F16: lectura explicita del campo de jurisdiccion para el extractor AST.
        # El bloque UPDATE de abajo ya lo consulta de forma dinamica; esta
        # referencia hace que PATTERN_CONFORMANCE vea el campo que el codigo lee.
        _reservada_a_leida = t.get("reservada_a")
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
        cs = t.get("changeset_id")
        if cs is not None:
            cs = int(cs)
            max_cs = cur.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0]
            if cs != max_cs + 1:
                fila_cs = cur.execute("SELECT estado FROM changesets WHERE id=?", (cs,)).fetchone()
                if fila_cs is None:
                    raise RuntimeError(f"TASK_CHANGESET_INEXISTENTE:{t['id']}:{cs}")
                if fila_cs[0] != "aplicado":
                    raise RuntimeError(f"TASK_CHANGESET_NO_APLICADO:{t['id']}:{cs}")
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
            campos = [c for c in ("estado", "prioridad", "changeset_id", "fase",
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
                           "MEMORIA_GENERACION · CHECKPOINT_ARTIFACT_ROOT · "
                           "CHECKPOINT_LEGACY_METADATA) — no se escribe por spec "
                           "(A11-H02, fase 12)")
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



def op_exception_upsert(cur, op):
    """Registra una excepci?n tipada y firmada; nunca reescribe una existente."""
    import tgd_exceptions as _ex
    for d in op["excepciones"]:
        _ex.upsert(cur, d)
    for r in op.get("retirar", []):
        _ex.retirar(cur, r)
    for r in op.get("cerrar", []):
        _ex.cerrar(cur, r)


def op_journal_checkpoint_append(cur, op):
    """Sella apéndices de diarios en la MISMA transacción; no acepta hashes ni seq."""
    import tgd_checkpoints as _cp
    permitidas = {"op", "origin_tipo", "origin_id", "policy_ref", "scopes", "kind", "mode"}
    if set(op) - permitidas:
        raise RuntimeError("CHECKPOINT_OP_CAMPOS_INVALIDOS:"
                           + ",".join(sorted(set(op) - permitidas)))
    if not cur.connection.in_transaction:
        raise RuntimeError("CHECKPOINT_TX_REQUIRED")
    if not C.tabla_existe(cur.connection, "checkpoint_blocks"):
        raise RuntimeError("CHECKPOINT_SCHEMA_AUSENTE")
    origin_tipo = op["origin_tipo"]
    origin_id = op["origin_id"]
    if not isinstance(origin_tipo, str) or not origin_tipo.strip() or not str(origin_id).strip():
        raise RuntimeError("CHECKPOINT_ORIGIN_REQUERIDO")
    kind = op.get("kind", "journal")
    mode = op.get("mode", "hash")
    if kind not in ("journal", "audit") or mode != "hash":
        raise RuntimeError("CHECKPOINT_KIND_MODE_INVALIDO")
    scopes = op.get("scopes", list(_cp.SCOPES))
    if not isinstance(scopes, list) or not scopes or len(set(scopes)) != len(scopes) \
            or any(s not in _cp.SCOPES for s in scopes):
        raise RuntimeError("CHECKPOINT_SCOPE_INVALIDO")
    policy_ref = op.get("policy_ref", "ADR-CHECKPOINT-BLOCKS-1244")
    if not isinstance(policy_ref, str) or not policy_ref.strip():
        raise RuntimeError("CHECKPOINT_POLICY_REQUIRED")
    return _cp.append_block(cur.connection, kind=kind, origin_tipo=origin_tipo,
                            origin_id=str(origin_id), policy_ref=policy_ref,
                            scopes=tuple(scopes), mode=mode)


def op_evidence_checkpoint_append(cur, op):
    """Snapshot de evidencia resuelto por finding_id+salida_hash, nunca por hash declarado."""
    import tgd_checkpoints as _cp
    permitidas = {"op", "finding_id", "source_path", "kind", "policy_ref"}
    if set(op) - permitidas:
        raise RuntimeError("CHECKPOINT_OP_CAMPOS_INVALIDOS:"
                           + ",".join(sorted(set(op) - permitidas)))
    if not cur.connection.in_transaction:
        raise RuntimeError("CHECKPOINT_TX_REQUIRED")
    if not C.tabla_existe(cur.connection, "checkpoint_blocks") \
            or not C.tabla_existe(cur.connection, "audit_findings"):
        raise RuntimeError("CHECKPOINT_SCHEMA_AUSENTE")
    finding_id = op["finding_id"]
    if not isinstance(finding_id, str) or not finding_id.strip():
        raise RuntimeError("CHECKPOINT_FINDING_REQUERIDO")
    fila = cur.execute(
        "SELECT salida_hash,antes FROM audit_findings WHERE finding_id=?",
        (finding_id,)).fetchone()
    if fila is None:
        raise RuntimeError("EVIDENCE_FINDING_AUSENTE:" + finding_id)
    salida_hash = fila[0]
    if not isinstance(salida_hash, str) or len(salida_hash) != 64 \
            or any(c not in "0123456789abcdef" for c in salida_hash):
        raise RuntimeError("EVIDENCE_SALIDA_HASH_INVALIDO:" + finding_id)
    try:
        antes = json.loads(fila[1]) if fila[1] else {}
    except (TypeError, ValueError) as exc:
        raise RuntimeError("EVIDENCE_FINDING_ANTES_INVALIDO:" + finding_id) from exc
    log_ref = antes.get("log") if isinstance(antes, dict) else None
    if not log_ref:
        raise RuntimeError("EVIDENCE_LOG_REF_AUSENTE:" + finding_id)
    ruta = ruta_checkpoint_segura(log_ref)
    if "source_path" in op:
        declarada = ruta_checkpoint_segura(op["source_path"])
        if declarada != ruta:
            raise RuntimeError("EVIDENCE_SOURCE_MISMATCH:" + finding_id)
    resuelto = _cp.resolve_evidence(cur.connection, finding_id, source_path=ruta)
    if not isinstance(resuelto, dict) or resuelto.get("finding_id") != finding_id \
            or resuelto.get("source_path") != ruta or resuelto.get("sha256") != salida_hash \
            or not isinstance(resuelto.get("bytes"), int) or resuelto["bytes"] < 0:
        raise RuntimeError("EVIDENCE_RESOLUTION_MISMATCH:" + finding_id)
    kind = op.get("kind", "audit_log")
    policy_ref = op.get("policy_ref", "ADR-CHECKPOINT-BLOCKS-1244")
    if not isinstance(kind, str) or not kind.strip() \
            or not isinstance(policy_ref, str) or not policy_ref.strip():
        raise RuntimeError("CHECKPOINT_ARTIFACT_KIND_POLICY_INVALIDO")
    try:
        resultado = _cp.append_evidence(cur.connection, finding_id, source_path=ruta,
                                        kind=kind, policy_ref=policy_ref)
    except Exception as exc:
        parcial = getattr(exc, "snapshot_path", None)
        if parcial:
            try:
                limpiar_un_snapshot(cur.connection, parcial)
            except Exception as cleanup:
                raise RuntimeError(f"CHECKPOINT_SNAPSHOT_CLEANUP_FAILED:{cleanup}") from exc
        raise
    try:
        if not isinstance(resultado, dict) or resultado.get("finding_id") != finding_id \
                or resultado.get("sha256") != salida_hash:
            raise RuntimeError("EVIDENCE_APPEND_MISMATCH:" + finding_id)
        snapshot = resultado.get("snapshot_path")
        if resultado.get("snapshot_created"):
            if not isinstance(snapshot, str):
                raise RuntimeError("CHECKPOINT_SNAPSHOT_PATH_AUSENTE")
            ruta_checkpoint_segura(snapshot)
            raiz = cur.execute(
                "SELECT value FROM ssot_meta WHERE key='CHECKPOINT_ARTIFACT_ROOT'").fetchone()
            if not raiz or not snapshot.startswith(raiz[0] + "/"):
                raise RuntimeError("CHECKPOINT_SNAPSHOT_FUERA_RAIZ:" + snapshot)
            resultado[CHECKPOINT_SNAPSHOT_ROLLBACK] = snapshot
        return resultado
    except Exception:
        if isinstance(resultado, dict) and resultado.get("snapshot_created") \
                and resultado.get("snapshot_path"):
            limpiar_un_snapshot(cur.connection, resultado["snapshot_path"])
        raise


OPERACIONES = {nombre[3:]: fn for nombre, fn in list(globals().items()) if nombre.startswith("op_")}

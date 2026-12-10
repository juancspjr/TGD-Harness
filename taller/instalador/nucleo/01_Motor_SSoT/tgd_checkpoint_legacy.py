#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> audit_sessions/changesets/ssot_meta (TX del caller);
# filesystem -> CONTROL_SESIONES opcional (sólo lectura).
"""Backfill legado de sesiones: sólo derivables del CONTROL, con supersede canónico."""
import hashlib
import json
import re
from pathlib import Path

import tgd_common as C

META_KEY = "CHECKPOINT_LEGACY_METADATA"
ADR = "ADR-CHECKPOINT-BLOCKS-1244"
MARCADOR = "DERIVADO-AHORA"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _canon(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def cargar_control(fuente):
    """Acepta dict o ruta; devuelve (control, sha256) sin modificar la fuente."""
    if isinstance(fuente, dict):
        return fuente, hashlib.sha256(_canon(fuente).encode("utf-8")).hexdigest()
    if not isinstance(fuente, (str, Path)):
        raise RuntimeError("SESSION_BACKFILL_CONTROL_INVALIDO")
    ruta = Path(fuente)
    try:
        datos = ruta.read_bytes()
        control = json.loads(datos.decode("utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise RuntimeError("SESSION_BACKFILL_CONTROL_INLEGIBLE:" + str(ruta.name)) from exc
    if not isinstance(control, dict):
        raise RuntimeError("SESSION_BACKFILL_CONTROL_INVALIDO")
    return control, hashlib.sha256(datos).hexdigest()


def _control_vacio(conn):
    gsh = conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    return {"base": {"gsh": gsh, "changeset": 0}, "query": "SELECT COUNT(*) FROM audit_sessions",
            "resumen": {"sesiones": 0, "con_gsh": 0, "sin_gsh": 0, "con_gsh_hash_match": 0,
                        "con_gsh_hash_unico": 0, "con_gsh_hash_ambiguo": 0,
                        "con_gsh_sin_match": 0, "derivadas": 0, "legado": 0,
                        "tasa_derivacion_pct": 0.0}, "derivadas": [], "legado": []}


def _max_changeset(conn):
    if not C.tabla_existe(conn, "changesets"):
        return 0
    return int(conn.execute(
        "SELECT COALESCE(MAX(id),0) FROM changesets WHERE estado='aplicado'").fetchone()[0])


def _hash_no_derivados(conn, excluir=(), max_rid=None):
    excluir = set(excluir)
    where, params = "gsh_al_cierre IS NOT NULL", ()
    if max_rid is not None:
        where += " AND rowid<=?"
        params = (max_rid,)
    filas = [{"rid": r[0], "session_id": r[1], "gsh_al_cierre": r[2]} for r in conn.execute(
        "SELECT rowid,session_id,gsh_al_cierre FROM audit_sessions WHERE " + where
        + " ORDER BY rowid", params) if r[0] not in excluir]
    return {"n": len(filas), "sha256": hashlib.sha256(_canon(filas).encode("utf-8")).hexdigest()}


def _lista_unica(items, clave, nombre):
    if not isinstance(items, list):
        raise RuntimeError("SESSION_BACKFILL_CONTROL_INVALIDO:" + nombre)
    vistos = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get(clave), int) or item[clave] < 1:
            raise RuntimeError("SESSION_BACKFILL_CONTROL_INVALIDO:" + nombre)
        if item[clave] in vistos:
            raise RuntimeError("SESSION_BACKFILL_CONTROL_DUPLICADO:" + nombre)
        vistos.add(item[clave])


def construir_metadata(conn, control, control_sha):
    """Valida el CONTROL contra el estado real y produce la metadata canónica."""
    if not isinstance(control, dict) or not isinstance(control.get("base"), dict):
        raise RuntimeError("SESSION_BACKFILL_CONTROL_INVALIDO")
    base = control["base"]
    gsh_actual = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    if base.get("gsh") != gsh_actual or base.get("changeset") != _max_changeset(conn):
        raise RuntimeError("SESSION_BACKFILL_BASE_MISMATCH")
    derivadas = control.get("derivadas")
    legado = control.get("legado")
    if not isinstance(control.get("resumen"), dict):
        raise RuntimeError("SESSION_BACKFILL_CONTROL_INVALIDO:resumen")
    _lista_unica(derivadas, "rid", "derivadas")
    _lista_unica(legado, "rid", "legado")
    if {x["rid"] for x in derivadas} & {x["rid"] for x in legado}:
        raise RuntimeError("SESSION_BACKFILL_CONTROL_SOLAPE")
    n_ses = int(conn.execute("SELECT COUNT(*) FROM audit_sessions").fetchone()[0])
    n_null = int(conn.execute("SELECT COUNT(*) FROM audit_sessions WHERE gsh_al_cierre IS NULL").fetchone()[0])
    if n_null != len(derivadas) + len(legado):
        raise RuntimeError("SESSION_BACKFILL_NULL_MISMATCH")
    nulls = {r[0] for r in conn.execute(
        "SELECT rowid FROM audit_sessions WHERE gsh_al_cierre IS NULL")}
    esperados = {x["rid"] for x in derivadas + legado}
    if nulls != esperados:
        raise RuntimeError("SESSION_BACKFILL_NULL_SET_MISMATCH")
    derivadas_meta = []
    for item in derivadas:
        rid = item["rid"]
        fila = conn.execute(
            "SELECT session_id,ts_fin,gsh_al_cierre,alcance FROM audit_sessions WHERE rowid=?",
            (rid,)).fetchone()
        if not fila or fila[0] != item.get("session_id") or fila[2] is not None \
                or fila[1] != item.get("ts_fin") or fila[3] != item.get("alcance"):
            raise RuntimeError("SESSION_BACKFILL_DERIVADA_MISMATCH:" + str(rid))
        cid = item.get("changeset_id")
        gsh = item.get("gsh_derivado")
        if not isinstance(cid, int) or not isinstance(gsh, str) or not HEX64.fullmatch(gsh):
            raise RuntimeError("SESSION_BACKFILL_DERIVACION_INVALIDA:" + str(rid))
        cs = conn.execute("SELECT estado,state_hash_after FROM changesets WHERE id=?", (cid,)).fetchone()
        if not cs or cs[0] != "aplicado" or cs[1] != gsh:
            raise RuntimeError("SESSION_BACKFILL_CHANGESET_MISMATCH:" + str(cid))
        exactas = conn.execute(
            "SELECT id,state_hash_after FROM changesets WHERE estado='aplicado' AND ts=?",
            (item.get("ts_fin"),)).fetchall()
        metodo = item.get("metodo")
        if metodo == "TS_FIN_EXACTO_UNICO":
            if len(exactas) != 1 or exactas[0][0] != cid or exactas[0][1] != gsh:
                raise RuntimeError("SESSION_BACKFILL_TS_NO_UNICO:" + str(rid))
        elif metodo == "ALCANCE_CHANGESET_EXPLICITO":
            if exactas or f"#{cid}" not in str(item.get("alcance") or ""):
                raise RuntimeError("SESSION_BACKFILL_ALCANCE_INVALIDO:" + str(rid))
        else:
            raise RuntimeError("SESSION_BACKFILL_METODO_INVALIDO:" + str(rid))
        derivadas_meta.append({
            "rid": rid, "session_id": item["session_id"], "changeset_id": cid,
            "gsh_derivado": gsh, "metodo": metodo, "marcador": MARCADOR,
            "supersede": {"session_id": item["session_id"], "rid": rid,
                          "campo": "gsh_al_cierre", "valor_anterior": None},
        })
    legacy_meta = []
    for item in legado:
        rid = item["rid"]
        fila = conn.execute(
            "SELECT session_id,ts_fin,gsh_al_cierre,alcance FROM audit_sessions WHERE rowid=?",
            (rid,)).fetchone()
        if not fila or fila[0] != item.get("session_id") or fila[2] is not None \
                or fila[1] != item.get("ts_fin") or fila[3] != item.get("alcance"):
            raise RuntimeError("SESSION_BACKFILL_LEGACY_MISMATCH:" + str(rid))
        legacy_meta.append({"rid": rid, "session_id": item["session_id"]})
    unique = ambiguos = sin_match = 0
    for (_gsh, n) in conn.execute(
            "SELECT gsh_al_cierre,COUNT(*) FROM audit_sessions WHERE gsh_al_cierre IS NOT NULL "
            "GROUP BY gsh_al_cierre"):
        matches = conn.execute(
            "SELECT COUNT(*) FROM changesets WHERE estado='aplicado' AND state_hash_after=?",
            (_gsh,)).fetchone()[0]
        if matches == 1:
            unique += n
        elif matches > 1:
            ambiguos += n
        else:
            sin_match += n
    resumen_real = {
        "sesiones": n_ses, "con_gsh": n_ses - n_null, "sin_gsh": n_null,
        "con_gsh_hash_match": unique + ambiguos, "con_gsh_hash_unico": unique,
        "con_gsh_hash_ambiguo": ambiguos, "con_gsh_sin_match": sin_match,
        "derivadas": len(derivadas), "legado": len(legado),
        "tasa_derivacion_pct": round(100.0 * len(derivadas) / n_null, 2) if n_null else 0.0,
    }
    for clave, valor in resumen_real.items():
        if control.get("resumen", {}).get(clave) != valor:
            raise RuntimeError("SESSION_BACKFILL_RESUMEN_MISMATCH:" + clave)
    query = control.get("query")
    if not isinstance(query, str) or not query.strip():
        raise RuntimeError("SESSION_BACKFILL_QUERY_INVALIDA")
    max_rid = int(conn.execute("SELECT COALESCE(MAX(rowid),0) FROM audit_sessions").fetchone()[0])
    derivacion = {"base": base, "query": query, "derivadas": derivadas, "legado": legado}
    return {
        "formato": 1, "adr": ADR, "marcador": MARCADOR, "control_sha256": control_sha,
        "query": query, "query_sha256": hashlib.sha256(query.encode("utf-8")).hexdigest(),
        "derivacion_sha256": hashlib.sha256(_canon(derivacion).encode("utf-8")).hexdigest(),
        "base": {"gsh": gsh_actual, "changeset": base["changeset"]},
        "corte": {"rowid": max_rid, "rowid_max_derivado": max((x["rid"] for x in derivadas), default=0),
                  "changeset_id": base["changeset"], "gsh": gsh_actual, **resumen_real},
        "derivadas": sorted(derivadas_meta, key=lambda x: x["rid"]),
        "legado": sorted(legacy_meta, key=lambda x: x["rid"]),
        "no_derivados": _hash_no_derivados(conn, (x["rid"] for x in derivadas), max_rid),
        "supersedes": [x["supersede"] for x in sorted(derivadas_meta, key=lambda x: x["rid"])],
    }


def validar_estado_backfill(conn, metadata):
    """Idempotencia fail-closed: no reescribe valores ni acepta metadata divergente."""
    if not isinstance(metadata, dict) or metadata.get("formato") != 1 \
            or metadata.get("adr") != ADR or metadata.get("marcador") != MARCADOR \
            or not isinstance(metadata.get("query"), str) \
            or not isinstance(metadata.get("derivadas"), list) \
            or not isinstance(metadata.get("legado"), list) \
            or not HEX64.fullmatch(str(metadata.get("query_sha256", ""))) \
            or not HEX64.fullmatch(str(metadata.get("derivacion_sha256", ""))) \
            or not HEX64.fullmatch(str(metadata.get("control_sha256", ""))):
        raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA")
    if hashlib.sha256(metadata["query"].encode("utf-8")).hexdigest() != metadata["query_sha256"]:
        raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA")
    for item in metadata.get("derivadas", []):
        fila = conn.execute("SELECT gsh_al_cierre FROM audit_sessions WHERE rowid=? AND session_id=?",
                            (item.get("rid"), item.get("session_id"))).fetchone()
        if not fila or fila[0] != item.get("gsh_derivado") or item.get("marcador") != MARCADOR:
            raise RuntimeError("SESSION_BACKFILL_METADATA_DRIFT:" + str(item.get("rid")))
    for item in metadata.get("legado", []):
        fila = conn.execute("SELECT gsh_al_cierre FROM audit_sessions WHERE rowid=? AND session_id=?",
                            (item.get("rid"), item.get("session_id"))).fetchone()
        if not fila or fila[0] is not None:
            raise RuntimeError("SESSION_BACKFILL_LEGACY_DRIFT:" + str(item.get("rid")))
    if metadata.get("no_derivados") != _hash_no_derivados(
            conn, (x.get("rid") for x in metadata.get("derivadas", [])),
            (metadata.get("corte") or {}).get("rowid")):
        raise RuntimeError("SESSION_BACKFILL_NO_DERIVADOS_DRIFT")


def _anclar_metadata(conn, metadata):
    lista = metadata.get("legado")
    if not isinstance(lista, list):
        raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA")
    set_sha = hashlib.sha256(_canon(lista).encode("utf-8")).hexdigest()
    for key, value in (
            ("CHECKPOINT_LEGACY_CONTROL_SHA256", metadata.get("control_sha256")),
            ("CHECKPOINT_LEGACY_SET_SHA256", set_sha),
            ("CHECKPOINT_LEGACY_COUNT", str(len(lista)))):
        if not isinstance(value, str) or not value:
            raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA")
        conn.execute("INSERT OR REPLACE INTO ssot_meta (key,value) VALUES (?,?)", (key, value))


def aplicar_backfill(conn, control_sesiones=None):
    """Aplica el backfill dentro de la TX; devuelve metadata validada por CORE."""
    if not conn.in_transaction:
        raise RuntimeError("CHECKPOINT_TX_REQUIRED")
    existente = conn.execute("SELECT value FROM ssot_meta WHERE key=?", (META_KEY,)).fetchone()
    if existente:
        try:
            metadata = json.loads(existente[0])
        except (TypeError, ValueError) as exc:
            raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA") from exc
        validar_estado_backfill(conn, metadata)
        if control_sesiones is not None:
            control, sha = cargar_control(control_sesiones)
            if metadata.get("control_sha256") != sha:
                raise RuntimeError("SESSION_BACKFILL_CONTROL_DRIFT")
        import tgd_checkpoints as _cp
        if _cp.read_legacy_metadata(conn) != metadata:
            raise RuntimeError("SESSION_BACKFILL_CORE_METADATA_MISMATCH")
        _anclar_metadata(conn, metadata)
        return metadata
    n_ses = conn.execute("SELECT COUNT(*) FROM audit_sessions").fetchone()[0]
    if control_sesiones is None:
        if n_ses:
            raise RuntimeError("SESSION_BACKFILL_CONTROL_REQUIRED")
        control = _control_vacio(conn)
        control_sha = hashlib.sha256(_canon(control).encode("utf-8")).hexdigest()
    else:
        control, control_sha = cargar_control(control_sesiones)
    metadata = construir_metadata(conn, control, control_sha)
    for item in metadata["derivadas"]:
        cur = conn.execute(
            "UPDATE audit_sessions SET gsh_al_cierre=? WHERE rowid=? AND session_id=? "
            "AND gsh_al_cierre IS NULL",
            (item["gsh_derivado"], item["rid"], item["session_id"]))
        if cur.rowcount != 1:
            raise RuntimeError("SESSION_BACKFILL_REWRITE_BLOQUEADA:" + str(item["rid"]))
    conn.execute("INSERT INTO ssot_meta (key,value) VALUES (?,?)", (META_KEY, _canon(metadata)))
    _anclar_metadata(conn, metadata)
    import tgd_checkpoints as _cp
    if _cp.read_legacy_metadata(conn) != metadata:
        raise RuntimeError("SESSION_BACKFILL_CORE_METADATA_MISMATCH")
    return metadata

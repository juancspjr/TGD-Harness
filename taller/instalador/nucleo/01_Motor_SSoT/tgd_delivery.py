#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: ninguna (opera con cur de la transacción; no abre SQL).
"""Alta de entregables v10+ sin sobrescribir historia.

V17 (EVAL3/N6): el entregable puede declarar dominio y RECIBO EXTERNO. El
recibo es la respuesta de la plataforma de subida (asset_id, url, digest,
created_at); sin recibo el estado es NO_VERIFICADO y N6 no lo cuenta. Un
campo 'subida' escrito por el agente no es recibo (ADR-050 §3).
"""
import datetime
import hashlib
import json
import re
import zipfile
from pathlib import Path


def preparar_schema_v17(conn):
    """Migración v17: columnas de recibo externo en deliverables. Idempotente;
    la versión solo sube. Corre DENTRO de la tx de la enmienda."""
    import tgd_common as C
    if not conn.in_transaction:
        raise RuntimeError("DELIVERY_SCHEMA_TX_REQUIRED")
    cols = {r[1] for r in conn.execute("PRAGMA table_info(deliverables)")}
    for col, ddl in (("dominio", "dominio TEXT"),
                     ("recibo", "recibo TEXT"),
                     ("estado", "estado TEXT NOT NULL DEFAULT 'NO_VERIFICADO'")):
        if col not in cols:
            C._DDL_PERMITIDO += 1
            try:
                conn.execute(f"ALTER TABLE deliverables ADD COLUMN {ddl}")
            finally:
                C._DDL_PERMITIDO -= 1
    v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if v is None or not str(v[0]).isdigit() or int(v[0]) < 17:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','17')")


def _validar_recibo(raw):
    """Recibo externo verificable. Fail-closed: cualquier campo inventado o
    incompleto aborta; la ausencia de recibo NO es error (es NO_VERIFICADO)."""
    if raw is None:
        return None, "NO_VERIFICADO"
    if isinstance(raw, dict):
        r = raw
    elif isinstance(raw, str):
        try:
            r = json.loads(raw)
        except ValueError as exc:
            raise RuntimeError(f"delivery_insert: recibo no es JSON ({exc})")
    else:
        raise RuntimeError("delivery_insert: recibo debe ser objeto JSON")
    if not isinstance(r, dict):
        raise RuntimeError("delivery_insert: recibo debe ser objeto JSON")
    faltan = [k for k in ("asset_id", "url", "digest", "created_at")
              if not str(r.get(k) or "").strip()]
    if faltan:
        raise RuntimeError(f"delivery_insert: recibo sin {faltan} (segun la ley de entregas ADR-050, valida el recibo externo)")
    if not re.match(r"^https?://", str(r["url"])):
        raise RuntimeError("delivery_insert: recibo.url no es http(s) — ruta local no es entrega")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", str(r["digest"])):
        raise RuntimeError("delivery_insert: recibo.digest no es sha256 hex64")
    try:
        datetime.datetime.fromisoformat(str(r["created_at"]).replace("Z", "+00:00"))
    except ValueError:
        raise RuntimeError("delivery_insert: recibo.created_at no es ISO-8601")
    return json.dumps(r, ensure_ascii=False, sort_keys=True), "ENTREGADO"


def op_delivery_insert(cur, op):
    raiz = Path(__file__).resolve().parents[2]
    nombre = op["nombre"]
    ruta = Path(op["ruta"]) if op.get("ruta") else raiz / str(nombre)
    if not ruta.is_absolute():
        ruta = raiz / ruta
    if not ruta.is_file():
        raise RuntimeError(f"delivery_insert: ZIP {nombre!r} ausente")
    sha = hashlib.sha256(ruta.read_bytes()).hexdigest()
    if sha != str(op["sha256"]).lower():
        raise RuntimeError(f"delivery_insert: sha256 no coincide ({sha[:12]}?)")
    with zipfile.ZipFile(ruta) as z:
        d = json.loads(z.read("taller/02_Base_Datos/STATE_MANIFEST.json"))
    gsh = (d.get("anclajes") or {}).get("global_state_hash")
    if not gsh or str(op.get("gsh")) != str(gsh):
        raise RuntimeError("delivery_insert: GSH del manifiesto no coteja")
    if cur.execute("SELECT 1 FROM deliverables WHERE id=?", (op["id"],)).fetchone():
        raise RuntimeError("delivery_insert: id ya existe")
    preparar_schema_v17(cur.connection)
    recibo, estado = _validar_recibo(op.get("recibo"))
    cur.execute("INSERT INTO deliverables (id,nombre,sha256,gsh,changeset_id,"
                "dominio,recibo,estado) VALUES (?,?,?,?,?,?,?,?)",
                (op["id"], nombre, sha, gsh, op.get("changeset_id"),
                 op.get("dominio"), recibo, estado))

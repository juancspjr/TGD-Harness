# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (DDL v12 y seed por la puerta)
"""C2 · registro de capacidades (ADR-074): DDL v12, seed y upsert.
Vive en el motor (01_Motor_SSoT) para que la op de la puerta y la migracion
sean ciudadanos del nucleo contratado. NO lee llaves."""

DDL = """
CREATE TABLE IF NOT EXISTS capabilities (
  id TEXT PRIMARY KEY, nombre TEXT, capa INTEGER, adr_autoriza TEXT,
  estado TEXT, funcional TEXT, evidencia TEXT, gsh_prueba TEXT, ventana TEXT,
  motivo_estado TEXT, elements_ref TEXT
);
CREATE TABLE IF NOT EXISTS capability_criteria (
  capability_id TEXT, criterion_code TEXT, PRIMARY KEY (capability_id, criterion_code)
);
CREATE TABLE IF NOT EXISTS capability_modules (
  capability_id TEXT, ruta_archivo TEXT, PRIMARY KEY (capability_id, ruta_archivo)
);
CREATE TABLE IF NOT EXISTS capability_ops (
  capability_id TEXT, op TEXT, PRIMARY KEY (capability_id, op)
);
CREATE TABLE IF NOT EXISTS capability_checks (
  capability_id TEXT, check_code TEXT, PRIMARY KEY (capability_id, check_code)
);
CREATE TABLE IF NOT EXISTS capability_edges (
  origen TEXT, destino TEXT, tipo TEXT, PRIMARY KEY (origen, destino, tipo)
);
CREATE TABLE IF NOT EXISTS capability_coverage (
  capability_id TEXT, lenguaje TEXT, dominio TEXT, cubierto INTEGER, total INTEGER,
  PRIMARY KEY (capability_id, lenguaje, dominio)
);
"""


def preparar_schema_v12(conn):
    """Migracion v11->v12: 7 tablas del registro + 2 columnas de negativa en criteria.
    Idempotente; la version solo sube (A12-N01)."""
    import tgd_common as _C
    cur = conn.cursor()
    # DDL sentencia a sentencia dentro de la ventana del authorizer (patron v7/v10;
    # executescript queda DENEGADO por el authorizer de tgd_common.connect()).
    _C._DDL_PERMITIDO += 1
    try:
        for _stmt in DDL.split(";"):
            _s = _stmt.strip()
            if _s:
                cur.execute(_s)
        cols = [r[1] for r in cur.execute("PRAGMA table_info(criteria)")]
        if "contraejemplo_estado" not in cols:
            cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_estado TEXT")
        if "contraejemplo_fuente" not in cols:
            cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_fuente TEXT")
    finally:
        _C._DDL_PERMITIDO -= 1
    v = cur.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if v is None or int(v[0]) < 12:
        cur.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','12')")


def upsert(cur, cap):
    """Inserta/reemplaza una capacidad y sus junctions (N:N). No borra nada de elements."""
    cur.execute("INSERT OR REPLACE INTO capabilities VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
        cap["id"], cap.get("nombre"), cap.get("capa"), ",".join(cap.get("adrs", [])),
        cap.get("estado"), cap.get("funcional"), cap.get("evidencia"), cap.get("gsh_prueba"),
        cap.get("ventana"), cap.get("motivo_estado"), cap.get("elements_ref")))
    for c in cap.get("criteria", []):
        cur.execute("INSERT OR IGNORE INTO capability_criteria VALUES (?,?)", (cap["id"], c))
    for m in cap.get("modules", []):
        cur.execute("INSERT OR IGNORE INTO capability_modules VALUES (?,?)", (cap["id"], m))
    for o in cap.get("ops", []):
        cur.execute("INSERT OR IGNORE INTO capability_ops VALUES (?,?)", (cap["id"], o))
    for ch in cap.get("checks", []):
        cur.execute("INSERT OR IGNORE INTO capability_checks VALUES (?,?)", (cap["id"], ch))
    for e in cap.get("edges", []):
        cur.execute("INSERT OR IGNORE INTO capability_edges VALUES (?,?,?)", (cap["id"], e, "depende_de"))


def sembrar_criterios(cur, estados):
    """Siembra el contraejemplo_estado/fuente de los criterios existentes (212 en C2).
    `estados`: {code: [estado, fuente]} — datos de C1.7, no inventados."""
    for code, par in estados.items():
        cur.execute("UPDATE criteria SET contraejemplo_estado=?, contraejemplo_fuente=? WHERE code=?",
                    (par[0], par[1], code))


def sembrar_desde_fuente(cur, ruta, sha_esperado=None):
    """Lee el seed de un archivo de datos del taller y lo aplica. Fail-closed:
    si sha_esperado no coincide, aborta (el spec solo cita la fuente y su sha,
    nunca rutas del motor)."""
    import hashlib as _h
    import json as _j
    from pathlib import Path as _P
    base = _P(__file__).resolve().parent.parent
    p = (base / ruta).resolve()
    data = p.read_bytes()
    h = _h.sha256(data).hexdigest()
    if sha_esperado and h != sha_esperado:
        raise RuntimeError(f"CAPACIDADES_FUENTE_SHA: {ruta} sha {h[:12]} != {sha_esperado[:12]}")
    seed = _j.loads(data.decode("utf-8"))
    for cap in seed.get("capacidades", []):
        upsert(cur, cap)
    if seed.get("criterios_estado"):
        sembrar_criterios(cur, seed["criterios_estado"])

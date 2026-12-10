#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (diario cache_entries/cache_access).
"""Caché determinista con clave reobtenible, contexto vigente y journal de consumo."""
import hashlib
import json

import tgd_common as C

DDL = """
CREATE TABLE IF NOT EXISTS cache_entries (
  particion TEXT NOT NULL,
  clave TEXT NOT NULL,
  contexto_hash TEXT NOT NULL,
  salida_sha256 TEXT NOT NULL,
  salida_json TEXT NOT NULL,
  obsoleto INTEGER NOT NULL DEFAULT 0,
  creada TEXT NOT NULL,
  actualizada TEXT NOT NULL,
  PRIMARY KEY (particion, clave)
);
CREATE TABLE IF NOT EXISTS cache_access (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  particion TEXT NOT NULL,
  clave TEXT NOT NULL,
  contexto_hash TEXT NOT NULL,
  estado TEXT NOT NULL,
  ts TEXT NOT NULL
);
"""


class CacheError(RuntimeError):
    pass


def _canon(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def clave_determinista(particion, herramienta, consulta, parametros, contexto_hash,
                       version_esquema, version_motor):
    return hashlib.sha256(_canon({"particion": particion, "herramienta": herramienta,
                                  "consulta": consulta, "parametros": parametros,
                                  "version_esquema": version_esquema,
                                  "version_motor": version_motor}).encode("utf-8")).hexdigest()


def preparar_schema(conn):
    C._DDL_PERMITIDO += 1
    try:
        for sentencia in DDL.split(";"):
            if sentencia.strip():
                conn.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    C.crear_guard_triggers(conn)


def almacenar(cur, particion, herramienta, consulta, parametros, contexto_hash,
              salida, version_esquema="1", version_motor="0"):
    clave = clave_determinista(particion, herramienta, consulta, parametros,
                               contexto_hash, version_esquema, version_motor)
    salida_canon = _canon(salida)
    sh = hashlib.sha256(salida_canon.encode("utf-8")).hexdigest()
    previa = cur.execute("SELECT salida_sha256,contexto_hash FROM cache_entries "
                         "WHERE particion=? AND clave=?", (particion, clave)).fetchone()
    if previa and previa[0] != sh:
        raise CacheError("CACHE_KEY_AMBIGUOUS: la clave ya tiene otra salida")
    cur.execute("INSERT INTO cache_entries (particion,clave,contexto_hash,salida_sha256,"
                "salida_json,obsoleto,creada,actualizada) VALUES (?,?,?,?,?,0,"
                "datetime('now'),datetime('now')) ON CONFLICT(particion,clave) DO UPDATE SET "
                "contexto_hash=excluded.contexto_hash,salida_sha256=excluded.salida_sha256,"
                "salida_json=excluded.salida_json,obsoleto=0,actualizada=datetime('now')",
                (particion, clave, contexto_hash, sh, salida_canon))
    return clave


def resolver(cur, particion, herramienta, consulta, parametros, contexto_hash,
             version_esquema="1", version_motor="0"):
    clave = clave_determinista(particion, herramienta, consulta, parametros,
                               contexto_hash, version_esquema, version_motor)
    fila = cur.execute("SELECT contexto_hash,salida_sha256,salida_json,obsoleto "
                       "FROM cache_entries WHERE particion=? AND clave=?",
                       (particion, clave)).fetchone()
    if not fila:
        estado = "MISS"
        salida = None
    elif fila[3] or fila[0] != contexto_hash:
        estado = "CACHE_STALE"
        salida = None
        cur.execute("UPDATE cache_entries SET obsoleto=1 WHERE particion=? AND clave=?",
                    (particion, clave))
    else:
        salida = json.loads(fila[2])
        if hashlib.sha256(_canon(salida).encode("utf-8")).hexdigest() != fila[1]:
            estado = "CACHE_KEY_AMBIGUOUS"
            salida = None
        else:
            estado = "HIT"
    cur.execute("INSERT INTO cache_access (particion,clave,contexto_hash,estado,ts) "
                "VALUES (?,?,?,?,datetime('now'))", (particion, clave, contexto_hash, estado))
    return {"estado": estado, "salida": salida, "clave": clave}


def invalidar(cur, particion, contexto_hash):
    cur.execute("UPDATE cache_entries SET obsoleto=1 WHERE particion=? AND contexto_hash<>?",
                (particion, contexto_hash))


def verificar(cur):
    problemas = []
    total = cur.execute("SELECT COUNT(*) FROM cache_entries").fetchone()[0]
    if total == 0:
        problemas.append("CACHE_POBLACION_VACIA")
    mal = cur.execute("SELECT COUNT(*) FROM cache_entries WHERE LENGTH(clave)<>64 OR "
                      "LENGTH(contexto_hash)<>64 OR LENGTH(salida_sha256)<>64").fetchone()[0]
    if mal:
        problemas.append(f"CACHE_KEY_MALFORMADA:{mal}")
    stale = cur.execute("SELECT COUNT(*) FROM cache_access WHERE estado='CACHE_STALE'").fetchone()[0]
    ambiguos = cur.execute("SELECT COUNT(*) FROM cache_access WHERE estado='CACHE_KEY_AMBIGUOUS'").fetchone()[0]
    if stale:
        problemas.append(f"CACHE_STALE_CONSUMIDO:{stale}")
    if ambiguos:
        problemas.append(f"CACHE_KEY_AMBIGUOUS_CONSUMIDO:{ambiguos}")
    return problemas


def poblar_desde_bateria(cur, gsh):
    """Población real: selección actual de la batería gobernada."""
    import tgd_battery as B
    import tgd_testsel as TS
    tests = [{"id": pid, "estado": "active"} for pid, _, _ in B.PRUEBAS]
    impacto = {"grafo_ok": True, "impacto_hash": gsh,
               "seleccion": [t["id"] for t in tests]}
    seleccion = TS.seleccionar(tests, impacto)
    version = C.file_sha256(TS.__file__)[:12]
    return almacenar(cur, "bateria", "tgd_package", "seleccion", {}, gsh,
                     seleccion["seleccion"], "1", version)

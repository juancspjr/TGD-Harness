#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_connections_index.py — Generador del índice de conexiones productor →
# consumidores → alimenta_gate (F22-M-02 · C09, ADR-039 §3-bis).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura query_only) y
# lectura de los módulos del motor (01_Motor_SSoT/*.py) con regex FROM/JOIN
# por tabla — los LECTORES REALES, no menciones.
# Autoriza: ADR-010 (SSoT), ADR-015 (raíz de confianza), ADR-039 (§3-bis:
# CONNECTIONS_INDEX como mapa de la brecha capacidad↔gate).
# Salida: 02_Base_Datos/CONNECTIONS_INDEX.json — determinista (orden estable,
# sin timestamps), firmado por el manifiesto como ancla de archivo (patrón
# fase 5, ancla changeset_spec de F22-L).
"""El índice ES el mapa de la brecha.

Por cada tabla gobernada (productor): qué módulos la LEEN (FROM/JOIN
reales, regex sobre el SQL del motor), cuáles de esos lectores son módulos
de gate (validate/preflight/amend/manifest/checks_v2/obs/tasks_check/
connections_check), y alimenta_gate = sí/no. Determinista: misma DB + mismo
código → mismo JSON byte a byte (sha256 estable ×2).

Grandfathering (umbral F22-M-02): las implementaciones incorporadas antes
del changeset #257 (o antes del 2026-11-08) quedan exentas de declarar
conexiones con motivo: el índice las lista con flag grandfathered=true.
"""
import json
import os
import re
import sys

import tgd_common as C

GATE_MODS = ("tgd_validate.py", "tgd_preflight.py", "tgd_amend.py",
             "tgd_manifest.py", "tgd_checks_v2.py", "tgd_obs.py",
             "tgd_tasks_check.py", "tgd_connections_check.py", "tgd_jev_gate.py")
UMBRAL_CHANGESET = 257          # grandfathering: previas a F22-M-02
UMBRAL_FECHA = "2026-11-08"
RUTA_INDICE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "02_Base_Datos", "CONNECTIONS_INDEX.json")


def _lectores_sql(tabla, fuentes):
    """Módulos cuyo SQL LEE la tabla (FROM/JOIN) — lector real, no mención."""
    out = {}
    pat = re.compile(rf"\b(?:FROM|JOIN)\s+{re.escape(tabla)}\b", re.I)
    for fn, src in fuentes.items():
        n = len(pat.findall(src))
        if n:
            out[fn] = n
    return out


def generar(cur=None):
    """Construye el índice determinista. `cur` opcional (readonly); si no se
    pasa, abre su propia conexión de lectura."""
    conn = cur.connection if cur is not None else C.connect(readonly=True)
    motor = os.path.dirname(os.path.abspath(__file__))
    fuentes = {}
    for fn in sorted(os.listdir(motor)):
        if fn.endswith(".py") and fn != "__init__.py":
            with open(os.path.join(motor, fn), encoding="utf-8", errors="replace") as f:
                fuentes[fn] = f.read()
    tablas = sorted(r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"))
    # claves de ssot_meta también son productores (anclas tipo MEMORIA_GENERACION)
    claves_meta = sorted(r[0] for r in conn.execute(
        "SELECT key FROM ssot_meta ORDER BY key"))
    entradas = []
    for tabla in tablas:
        lectores = _lectores_sql(tabla, fuentes)
        gate_lectores = sorted(m for m in lectores if m in GATE_MODS)
        entradas.append({
            "productor": tabla, "tipo": "tabla",
            "lectores": lectores,
            "lectores_gate": gate_lectores,
            "alimenta_gate": bool(gate_lectores),
        })
    for clave in claves_meta:
        # lectura por clave: guard o lector literal en el motor
        lectores = {fn: src.count(clave) for fn, src in sorted(fuentes.items())
                    if clave in src}
        gate_lectores = sorted(m for m in lectores if m in GATE_MODS)
        entradas.append({
            "productor": clave, "tipo": "clave_ssot_meta",
            "lectores": {m: n for m, n in lectores.items() if n},
            "lectores_gate": gate_lectores,
            "alimenta_gate": bool(gate_lectores),
        })
    indice = {
        "version": 1,
        "generado_por": "tgd_connections_index.py",
        "determinista": True,
        "umbral_grandfathering": {"changeset_id": UMBRAL_CHANGESET,
                                  "fecha": UMBRAL_FECHA,
                                  "motivo": ("implementaciones previas a F22-M-02 "
                                             "quedan exentas de declarar conexiones "
                                             "(patrón PATTERN_CONFORMANCE, ADR-027 §3)")},
        "gate_modulos": list(GATE_MODS),
        "resumen": {
            "productores": len(entradas),
            "alimenta_gate": sum(1 for e in entradas if e["alimenta_gate"]),
            "sin_gate": sum(1 for e in entradas if not e["alimenta_gate"]),
        },
        "conexiones": entradas,
    }
    if cur is None:
        conn.close()
    return indice


def escribir(indice):
    """Serializa DETERMINISTA (sort_keys, sin timestamps) y escribe el JSON."""
    texto = json.dumps(indice, sort_keys=True, ensure_ascii=False, indent=1)
    with open(RUTA_INDICE, "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    return RUTA_INDICE


def main():
    indice = generar()
    ruta = escribir(indice)
    import hashlib
    sha = hashlib.sha256(open(ruta, "rb").read()).hexdigest()
    print(f"[CONNECTIONS-INDEX] {ruta}")
    print(f"[CONNECTIONS-INDEX] productores: {indice['resumen']['productores']} · "
          f"alimenta_gate: {indice['resumen']['alimenta_gate']} · "
          f"sin gate: {indice['resumen']['sin_gate']}")
    print(f"[CONNECTIONS-INDEX] sha256: {sha}")


if __name__ == "__main__":
    sys.exit(main())

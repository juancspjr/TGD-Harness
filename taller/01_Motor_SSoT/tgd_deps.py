#!/usr/bin/env python3
# Autoriza: ADR-031 (impacto declarado), ADR-037 (derivacion usa)
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (solo lectura,
# via tgd_common); tgd_common -> conexion read-only. No escribe nada.
"""tgd_deps.py — dependencias de un nodo en segundos, para el agente ANTES de tocar nada.

Uso: python3 -B 01_Motor_SSoT/tgd_deps.py <nodo|archivo.py> [--json]

Para el nodo dado (ej. tgd_battery.py, ADR-033) imprime, desde dependencies
activas y contracts:
  INFERIORES  de que depende el nodo (salientes directas, por tipo de arista)
  SUPERIORES  quien depende del nodo (entrantes directas + cierre transitivo:
              esto es lo que tu cambio puede romper; debe ir entero en el
              impacto.nodos de la spec, ADR-031)
  HORIZONTALES nodos al mismo nivel: comparten una dependencia con el nodo
              (co-dependen de lo mismo) o comparten un dependiente
Es la consulta rapida previa a escribir la spec: la pared de preflight
exige el impacto completo; esto lo da en una llamada.
"""
import argparse
import json
import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

_ACT = "COALESCE(estado,'active')='active'"


def _resolver(cur, q):
    """(nodo_exacto | None, candidatos) sobre extremos de dependencies activas."""
    filas = cur.execute(
        f"SELECT DISTINCT origen FROM dependencies WHERE {_ACT} "
        f"UNION SELECT DISTINCT destino FROM dependencies WHERE {_ACT}").fetchall()
    universo = {r[0] for r in filas}
    if q in universo:
        return q, []
    cand = sorted(n for n in universo if q.lower() in n.lower())[:10]
    return None, cand


def dependencias(cur, nodo):
    salientes = cur.execute(
        f"SELECT destino, tipo_arista FROM dependencies WHERE origen=? AND {_ACT} "
        "ORDER BY destino, tipo_arista", (nodo,)).fetchall()
    entrantes = cur.execute(
        f"SELECT origen, tipo_arista FROM dependencies WHERE destino=? AND {_ACT} "
        "ORDER BY origen, tipo_arista", (nodo,)).fetchall()
    # cierre transitivo de dependientes (quien depende, de quien depende...)
    vistos = {nodo}
    cola = deque([(nodo, 0)])
    transitivos = []
    while cola:
        actual, nivel = cola.popleft()
        for (origen,) in cur.execute(
                f"SELECT origen FROM dependencies WHERE destino=? AND {_ACT}", (actual,)).fetchall():
            if origen not in vistos:
                vistos.add(origen)
                transitivos.append({"nodo": origen, "nivel": nivel + 1})
                cola.append((origen, nivel + 1))
    # horizontales: comparten saliente (co-dependen de lo mismo) o comparten entrante
    horiz = {}
    for destino, _tipo in salientes:
        for (hermano,) in cur.execute(
                f"SELECT origen FROM dependencies WHERE destino=? AND {_ACT} AND origen<>?",
                (destino, nodo)).fetchall():
            horiz.setdefault(hermano, set()).add(f"co-depende de {destino}")
    for origen, _tipo in entrantes:
        for (hermano,) in cur.execute(
                f"SELECT destino FROM dependencies WHERE origen=? AND {_ACT} AND destino<>?",
                (origen, nodo)).fetchall():
            horiz.setdefault(hermano, set()).add(f"comparte dependiente {origen}")
    conexiones = []
    if nodo.endswith(".py"):
        for (ruta, conex) in cur.execute(
                "SELECT ruta_archivo, conexiones FROM contracts WHERE ruta_archivo LIKE ?",
                ("%" + nodo,)).fetchall():
            conexiones = [c for c in (conex or "").split() if c]
    return {
        "nodo": nodo,
        "inferiores": [{"hacia": d, "tipo": t} for d, t in salientes],
        "superiores_directos": [{"desde": o, "tipo": t} for o, t in entrantes],
        "superiores_transitivos": transitivos,
        "horizontales": [{"nodo": h, "via": sorted(v)} for h, v in sorted(horiz.items())],
        "conexiones_contrato": conexiones,
    }


def main():
    ap = argparse.ArgumentParser(description="dependencias de un nodo (superiores/inferiores/horizontales)")
    ap.add_argument("nodo")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    conn = C.connect(readonly=True)
    cur = conn.cursor()
    nodo, candidatos = _resolver(cur, a.nodo)
    if nodo is None:
        if a.json:
            print(json.dumps({"nodo": a.nodo, "encontrado": False, "candidatos": candidatos},
                             ensure_ascii=False, indent=1))
        else:
            print(f"tgd_deps: nodo no encontrado: {a.nodo}")
            if candidatos:
                print("candidatos:")
                for c in candidatos:
                    print(f"  {c}")
        C.cerrar_lector(conn)
        return 2
    d = dependencias(cur, nodo)
    C.cerrar_lector(conn)
    if a.json:
        d["encontrado"] = True
        print(json.dumps(d, ensure_ascii=False, indent=1))
        return 0
    print(f"NODO {d['nodo']}")
    print(f"[INFERIORES] depende de ({len(d['inferiores'])} directas):")
    for e in d["inferiores"]:
        print(f"  -[{e['tipo']}]-> {e['hacia']}")
    print(f"[SUPERIORES] dependen de el ({len(d['superiores_directos'])} directas, "
          f"{len(d['superiores_transitivos'])} transitivas en total):")
    for e in d["superiores_directos"]:
        print(f"  -[{e['tipo']}]-> {e['desde']}")
    if d["superiores_transitivos"]:
        print("  transitivos (nivel>1 o indirectos): "
              + ", ".join(f"{t['nodo']}(n{t['nivel']})" for t in d["superiores_transitivos"][:40])
              + (" …" if len(d["superiores_transitivos"]) > 40 else ""))
    print(f"[HORIZONTALES] al mismo nivel ({len(d['horizontales'])}):")
    for h in d["horizontales"][:40]:
        print(f"  {h['nodo']} ({'; '.join(h['via'][:2])})")
    if d["conexiones_contrato"]:
        print(f"[CONTRATO] conexiones declaradas: {', '.join(d['conexiones_contrato'])}")
    print("Uso en la spec: SUPERIORES (directos+transitivos) deben estar en impacto.nodos (ADR-031).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

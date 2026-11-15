# -*- coding: utf-8 -*-
"""C1.5 · canary (capability_declare) + OBS-2 (95 vs 97) evidencia."""
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("=== contracts generador=capability_declare ===")
for r in c.execute("SELECT ruta_archivo, generador, hash_codigo, refs_nivel1, conexiones, ts_sincronizado FROM contracts WHERE generador='capability_declare' ORDER BY ruta_archivo"):
    print(dict(r))
print("\n=== contracts por generador ===")
for r in c.execute("SELECT generador, COUNT(*) n FROM contracts GROUP BY generador"):
    print(tuple(r))
print("\n=== OBS-2: conexiones declaradas vs aristas usa ===")
conex = []
for r in c.execute("SELECT ruta_archivo, conexiones FROM contracts"):
    base = r["ruta_archivo"].split("/")[-1]
    for imp in (r["conexiones"] or "").split():
        conex.append((base, imp))
print("conexiones declaradas (tokens):", len(conex))
usa = [(r["origen"], r["destino"]) for r in c.execute(
    "SELECT origen, destino FROM dependencies WHERE tipo_arista='usa' AND COALESCE(estado,'active')='active'")]
print("aristas usa activas:", len(usa))
declaradas = set(conex); reales = set(usa)
print("declaradas sin arista (faltan):", sorted(declaradas - reales))
print("aristas usa NO declaradas por contracts:", sorted(reales - declaradas))
print("\n=== jev_evaluations detalle ===")
for r in c.execute("SELECT ts, agente_id, veredicto, score, banda, modelo, estado_jev FROM jev_evaluations ORDER BY ts DESC LIMIT 4"):
    print(dict(r))
c.close()

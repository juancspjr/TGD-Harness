# -*- coding: utf-8 -*-
"""V01 · B01: evidencia del doble prefijo en ids de nodo (read-only)."""
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
print("graph_derivations:", c.execute("SELECT COUNT(*) FROM graph_derivations").fetchone()[0])
for r in c.execute("SELECT * FROM graph_derivations ORDER BY rowid DESC LIMIT 6"):
    print([str(x)[:90] for x in r])
print("deps con crit:CRIT:", c.execute("SELECT COUNT(*) FROM dependencies WHERE origen LIKE 'crit:CRIT:%' OR destino LIKE 'crit:CRIT:%'").fetchone()[0])
for r in c.execute("SELECT origen, destino, tipo_arista FROM dependencies WHERE origen LIKE 'crit:CRIT:%' OR destino LIKE 'crit:CRIT:%' LIMIT 8"):
    print(tuple(r))
c.close()

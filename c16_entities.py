# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
print("entities con capacidad:")
for r in c.execute("SELECT id, kind, name, substr(descripcion,1,100) FROM entities WHERE descripcion LIKE '%capacidad%' OR name LIKE '%capacidad%'"):
    print(tuple(r))
print("ssot_meta keys con CAP/capability/capacidad:")
for r in c.execute("SELECT key FROM ssot_meta WHERE key LIKE '%CAP%' OR value LIKE '%capability%' OR value LIKE '%capacidad%'"):
    print(r[0])
c.close()

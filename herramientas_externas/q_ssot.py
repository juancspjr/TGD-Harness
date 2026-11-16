# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
q = ("SELECT code, decision_id, contraejemplo_estado, substr(cotejo,1,100) FROM criteria "
     "WHERE cotejo LIKE '%SSOT_META_STALE%' OR criterion LIKE '%SSOT_META_STALE%'")
for r in x.execute(q):
    print(tuple(r))
print("--- H02 criterios ---")
for r in x.execute("SELECT code, decision_id, contraejemplo_estado, substr(cotejo,1,80) FROM criteria WHERE cotejo LIKE '%H02%'"):
    print(tuple(r))
x.close()

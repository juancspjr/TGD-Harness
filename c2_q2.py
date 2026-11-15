# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
print("deudas abiertas:", c.execute("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'").fetchone()[0])
for r in c.execute("SELECT id, substr(hallazgo,1,90), estado FROM debts WHERE hallazgo LIKE '%audit%' OR hallazgo LIKE '%evidencia%' OR id LIKE '%LOG%' OR hallazgo LIKE '%log%'"):
    print(" ", tuple(r))
c.close()

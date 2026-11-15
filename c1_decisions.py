# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
for r in c.execute("SELECT id, title FROM decisions ORDER BY id"):
    print(f"{r[0]:28s} {r[1][:110]}")
c.close()

# -*- coding: utf-8 -*-
import sqlite3
x = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
q = "SELECT ruta_archivo, simbolos, conexiones, limite_exports, limite_fanout FROM contracts WHERE ruta_archivo LIKE ?"
for f in ("tgd_validate.py", "tgd_common.py", "tgd_memory.py", "tgd_diagnostic_check.py", "tgd_json_out.py", "tgd_spec_gob.py"):
    r = x.execute(q, ("%" + f,)).fetchone()
    if not r:
        print(f, "| (sin contrato)")
        continue
    sim = len([l for l in (r[1] or "").split("\n") if l.strip()])
    con = len([l for l in (r[2] or "").split("\n") if l.strip()])
    print(f"{f:26s} simbolos={sim:3d} conexiones={con:2d} caps={r[3]}/{r[4]}")
x.close()

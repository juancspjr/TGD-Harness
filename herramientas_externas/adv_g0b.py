# -*- coding: utf-8 -*-
import sqlite3, json
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("contracts:", [r[1] for r in c.execute("PRAGMA table_info(contracts)")])
print("contrato ejemplo:", c.execute("SELECT * FROM contracts WHERE ruta_archivo LIKE '%generate_views%'").fetchone())
print("changesets.cambios ejemplo:", c.execute("SELECT id, substr(cambios,1,200) FROM changesets WHERE id=526").fetchone())
print("outcome:", [r[1] for r in c.execute("PRAGMA table_info(changeset_outcome)")])
print("preflight imports:")
import ast
s = (T/"01_Motor_SSoT"/"tgd_preflight.py").read_text(encoding="utf-8")
t = ast.parse(s)
for n in t.body:
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        print("  ", ast.unparse(n))
print("fanout_actual (modulos importados unicos):", len({(n.module or n.names[0].name).split('.')[0] for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom))}))
c.close()

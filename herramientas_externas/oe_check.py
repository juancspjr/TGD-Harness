# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
D = Path(r"C:\Users\juancarlos\TGD\sandbox\OE_FIX")
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("max:", x.execute("SELECT MAX(id) FROM changesets").fetchone()[0])
for r in x.execute("SELECT id, substr(motivo,1,70) FROM changesets WHERE id>534 ORDER BY id"):
    print(" ", tuple(r))
for r in x.execute("SELECT id, fase, changeset_id FROM tasks WHERE id LIKE 'ARBITER-%' OR id LIKE 'OE-%' ORDER BY id"):
    print("  task:", tuple(r))
x.close()

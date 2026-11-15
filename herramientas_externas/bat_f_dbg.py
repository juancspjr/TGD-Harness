# -*- coding: utf-8 -*-
import sqlite3, datetime, os
from pathlib import Path
D = Path(r"C:\Users\juancarlos\TGD\sandbox\BAT_fix")
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
for r in x.execute("SELECT id, ts, estado, substr(state_hash_before,1,12), substr(state_hash_after,1,12) FROM changesets ORDER BY id DESC LIMIT 4"):
    print(tuple(r))
print("now local:", datetime.datetime.now(), "| epoch", datetime.datetime.now().timestamp())
p = D / "04_Evidencia_Correcciones" / "BATTERY_BAT_F.log"
print("mtime:", datetime.datetime.fromtimestamp(p.stat().st_mtime), "| epoch", p.stat().st_mtime)
x.close()

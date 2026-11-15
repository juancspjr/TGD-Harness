# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
for nombre, p in (("taller", Path(r"C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db")),
                  ("sandbox", Path(r"C:\Users\juancarlos\TGD\sandbox\BAT_JSON\02_Base_Datos\tgd_core.db"))):
    c = sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)
    print(nombre, c.execute("SELECT MAX(id) FROM changesets").fetchone()[0],
          c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0][:16])
    for r in c.execute("SELECT id, ts, estado, substr(motivo,1,60) FROM changesets ORDER BY id DESC LIMIT 3"):
        print("   ", tuple(r))
    c.close()

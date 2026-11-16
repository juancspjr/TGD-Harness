# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
print("crit 08x:", x.execute("SELECT code, decision_id FROM criteria WHERE code LIKE 'CRIT-08%'").fetchall())
print("max cs:", x.execute("SELECT MAX(id) FROM changesets").fetchone()[0])
print("gsh:", x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0][:16])
print("ultimos:", x.execute("SELECT id, estado, substr(motivo,1,60) FROM changesets ORDER BY id DESC LIMIT 3").fetchall())
x.close()

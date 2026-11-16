# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
print("GSH vivo:", x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0][:16])
print("max:", x.execute("SELECT MAX(id) FROM changesets").fetchone()[0])
print("C22:", x.execute("SELECT estado, substr(evidencia,1,50) FROM capabilities WHERE id='C22'").fetchone())
x.close()

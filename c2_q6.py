# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
for nombre, p in (("work", R / "sandbox" / "BATERIA_A1_A10" / "02_Base_Datos" / "tgd_core.db"),
                  ("pristine", R / "sandbox" / "_pristine_a10.db")):
    c = sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)
    print(nombre, p.stat().st_size)
    print("  changesets:", c.execute("SELECT id, substr(motivo,1,45) FROM changesets ORDER BY id DESC LIMIT 3").fetchall())
    print("  specs:", c.execute("SELECT changeset_id FROM changeset_spec ORDER BY changeset_id DESC LIMIT 3").fetchall())
    c.close()

# -*- coding: utf-8 -*-
"""O-A' · que traen las 18 propuestas: mapean patron -> op_type?"""
import json, sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
for pid, est, prop in x.execute("SELECT id, estado, proposal FROM pattern_proposals ORDER BY id"):
    try:
        d = json.loads(prop)
    except Exception:
        d = {}
    print(f"{pid:3d} {est:9s} patron={str(d.get('patron_id'))[:24]:24s} op_type={d.get('operation_type')} "
          f"campos={str(d.get('campos_divergentes'))[:40]}")
x.close()

# -*- coding: utf-8 -*-
"""P04 · inspeccion de system_patterns (mode=ro)."""
import sqlite3, json
from pathlib import Path

DB = Path(r"C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db")
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, patron_id, tipo, operation_type, pattern_type, canonical_shape, disparador FROM system_patterns WHERE pattern_type='operation' ORDER BY id").fetchall()
print("total operation:", len(rows))
for r in rows[:10]:
    d = dict(r)
    d["canonical_shape"] = (d["canonical_shape"] or "")[:70]
    d["disparador"] = (d["disparador"] or "")[:50]
    print(json.dumps(d, ensure_ascii=False))
print("--- operation_type distintos ---")
for r in c.execute("SELECT operation_type, COUNT(*) n FROM system_patterns GROUP BY operation_type"):
    print(tuple(r))
print("--- patron_id muestra (operation) ---")
for r in c.execute("SELECT patron_id, tipo FROM system_patterns WHERE pattern_type='operation' ORDER BY id LIMIT 40"):
    print(tuple(r))
c.close()

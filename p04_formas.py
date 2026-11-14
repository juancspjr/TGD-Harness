# -*- coding: utf-8 -*-
"""P04 · detalle de los 4 patrones de forma (mode=ro)."""
import sqlite3, json
from pathlib import Path
DB = Path(r"C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db")
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
for r in c.execute("SELECT * FROM system_patterns WHERE patron_id LIKE 'PAT-FORM-%' OR tipo='forma_operacion' ORDER BY patron_id"):
    d = dict(r)
    print("=" * 70)
    for k in ("id", "patron_id", "tipo", "operation_type", "pattern_type", "estado", "canonical_shape", "semantic_rules", "hash_codigo", "origen"):
        v = d.get(k)
        print(f"{k}: {str(v)[:300]}")
c.close()

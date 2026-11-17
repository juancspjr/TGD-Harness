# -*- coding: utf-8 -*-
"""Inspección: filas de forma 'operation' registradas (solo lectura)."""
import json, sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
cols = [r[1] for r in x.execute("PRAGMA table_info(system_patterns)")]
for r in x.execute("SELECT * FROM system_patterns WHERE pattern_type='operation' "
                   "AND operation_type IS NOT NULL"):
    print(json.dumps(dict(zip(cols, r)), ensure_ascii=False, indent=1))
x.close()

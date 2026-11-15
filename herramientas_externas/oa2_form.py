# -*- coding: utf-8 -*-
"""O-A' · existen los PAT-FORM-* en system_patterns? que son los 6 procedure?"""
import sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("PAT-FORM en system_patterns:", x.execute(
    "SELECT patron_id, pattern_type, operation_type, length(canonical_shape) FROM system_patterns "
    "WHERE patron_id LIKE 'PAT-FORM%'").fetchall())
print("procedure:", x.execute(
    "SELECT patron_id, operation_type, length(canonical_shape) FROM system_patterns "
    "WHERE pattern_type='procedure' ORDER BY patron_id").fetchall())
print("los 36 ids:", [r[0] for r in x.execute(
    "SELECT patron_id FROM system_patterns WHERE pattern_type='operation' ORDER BY patron_id")][:12], "...")
x.close()

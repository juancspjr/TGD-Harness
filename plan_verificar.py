# -*- coding: utf-8 -*-
"""Verificación de checkpoint: GSH vivo, db sha256, conteos clave. Read-only."""
import sqlite3, hashlib
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
DB = ROOT / "taller" / "02_Base_Datos" / "tgd_core.db"
b = DB.read_bytes()
print("db_sha256", hashlib.sha256(b).hexdigest())
print("db_bytes", len(b))
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
print("gsh", c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0])
print("changesets", c.execute("SELECT COUNT(*) FROM changesets").fetchone()[0])
print("defect_log", c.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0])
c.close()

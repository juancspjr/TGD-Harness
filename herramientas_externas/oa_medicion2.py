# -*- coding: utf-8 -*-
"""O-A · segunda via: --resolver y esquema; de donde saldria operation_type."""
import json, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "PAT_MED"
def q(sql):
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    try:
        return x.execute(sql).fetchall()
    finally:
        x.close()
print("cols system_patterns:", [r[1] for r in q("PRAGMA table_info(system_patterns)")])
print("propuestas:", q("SELECT COUNT(*) FROM pattern_propuestas") if q("SELECT name FROM sqlite_master WHERE name='pattern_propuestas'") else "sin tabla")
print("con operation_type:", q("SELECT COUNT(*) FROM system_patterns WHERE operation_type IS NOT NULL"))
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_pattern_arbiter.py", "--resolver"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
print("resolver:", r.returncode, "|", (r.stdout or "").strip()[-200:])
print("con operation_type tras resolver:", q("SELECT COUNT(*) FROM system_patterns WHERE operation_type IS NOT NULL"))
print("ejemplo patron:", q("SELECT id, operation_type, substr(solucion,1,120) FROM system_patterns LIMIT 1"))

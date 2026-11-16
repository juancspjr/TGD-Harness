# -*- coding: utf-8 -*-
"""Diagnostico P29-P32: que sub-test falla y con que error (sin instrumentar modulos)."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "DIAG_P29"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

code = r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
# localizar la familia P29-P32
for pid, desc, fn in B.PRUEBAS:
    if pid in ("P29", "P30", "P31", "P32"):
        print(pid, "->", fn.__name__, fn.__module__)
        break
'''
(D / "_diag.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_diag.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=1200)
print(r.stdout[:400], r.stderr[-300:])

# -*- coding: utf-8 -*-
"""O2 · fix por identidad de copia: f15/f16 hacen el snapshot INLINE (sin importar
tgd_battery, que arrastra tgd_common REAL al cache y rompe P28.04)."""
import shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "F15FIX"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
INLINE = '''    import sqlite3 as _s
    _o = os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db")
    _d = os.path.join(d, "taller", "02_Base_Datos", "tgd_core.db")
    if os.path.isfile(_o):
        _a = _s.connect("file:" + _o.replace("\\\\", "/") + "?mode=ro", uri=True)
        _b = _s.connect(_d)
        try:
            _a.backup(_b)
        finally:
            _b.close()
            _a.close()
'''
for f in ("tgd_battery_f15.py", "tgd_battery_f16.py"):
    P = D / "01_Motor_SSoT" / f
    s = P.read_text(encoding="utf-8")
    old = '    import tgd_battery as _B\n    _B._snapshot_db(RAIZ, os.path.join(d, "taller"))\n'
    assert old in s, f
    P.write_text(s.replace(old, INLINE, 1), encoding="utf-8")
    print(f, "snapshot inline")
# P28.04 x2 en la copia
r = subprocess.run([sys.executable, "-B", "-c",
                    "import sys,os; sys.path.insert(0,'01_Motor_SSoT'); "
                    "import tgd_battery_f15 as F; "
                    "print(F._p28_04()); print(F._p28_04())"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
print(r.stdout.strip()[:600])
print(r.stderr[-300:])

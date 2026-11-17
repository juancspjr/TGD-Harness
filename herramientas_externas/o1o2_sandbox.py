# -*- coding: utf-8 -*-
"""Crea sandbox/O1O2 desde el vivo con copia WAL-safe y aplica el parche O1+O2."""
import shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "O1O2"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db"))
src.backup(dst)
dst.close(); src.close()
print("sandbox listo:", D)
r = subprocess.run([sys.executable, "-B", str(R / "herramientas_externas" / "o1o2_patch.py"),
                    str(D), "--apply"], capture_output=True, text=True, encoding="utf-8")
print(r.stdout)
print(r.stderr[-1500:] if r.returncode else "")
files = ["tgd_manifest.py", "tgd_battery_f16.py", "tgd_memory.py", "tgd_battery.py",
         "tgd_battery_f8.py", "tgd_battery_f10.py", "tgd_battery_f11b.py",
         "tgd_battery_f11d.py", "tgd_microtest_f11.py", "tgd_evolve.py",
         "tgd_sanitize.py", "tgd_orchestrator.py", "tgd_package.py",
         "tgd_generate_views.py"]
bad = []
for f in files:
    p = D / "01_Motor_SSoT" / f
    c = subprocess.run([sys.executable, "-B", "-m", "py_compile", str(p)],
                       capture_output=True, text=True)
    if c.returncode:
        bad.append((f, c.stderr[-200:]))
p = D / "06_Herramientas_Auditor" / "tgd_cierre_sesion.py"
c = subprocess.run([sys.executable, "-B", "-m", "py_compile", str(p)], capture_output=True, text=True)
if c.returncode:
    bad.append(("tgd_cierre_sesion.py", c.stderr[-200:]))
print("COMPILA:", "SI" if not bad else bad)

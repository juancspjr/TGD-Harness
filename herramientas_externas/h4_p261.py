# -*- coding: utf-8 -*-
"""H4 · P26.1 en copia fresca: ¿excepción de Python o código de pared? Traza COMPLETA."""
import os, shutil, sqlite3, sys, traceback
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "P26_1"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db"))
src.backup(dst)
dst.close(); src.close()
os.chdir(D)
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_battery_f11c as F
try:
    ok, det = F._p26_1()
    print("RESULTADO:", ok, "|", str(det)[:400])
except Exception:
    print("EXCEPCION_COMPLETA:")
    traceback.print_exc()

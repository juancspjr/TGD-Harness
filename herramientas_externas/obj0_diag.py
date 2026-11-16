# -*- coding: utf-8 -*-
"""OBJETIVO 0 · ¿H-A (defecto del broker) o H-B (falta prerrequisito)?
En copia: absorber por la puerta (helper) y pedir token; imprimir la respuesta literal."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B2_DIAG"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

# el fixture de P26: herramienta física + absorción por la puerta (helper)
code = r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery_f11c as F
copia = os.getcwd()
F._sembrar_herramienta(copia)
import subprocess
r = subprocess.run([sys.executable, os.path.join("01_Motor_SSoT", "tgd_broker.py"),
                    "solicitar", "--herramienta", F.HERRAMIENTA,
                    "--comando", "regenerar vista", "--agente", "diag"],
                   cwd=copia, capture_output=True, text=True)
print("EXIT", r.returncode)
print("STDOUT", (r.stdout or "").strip()[:600])
print("STDERR", (r.stderr or "").strip()[-300:])
'''
(D / "_diag0.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_diag0.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=1800)
print((r.stdout or "")[:1200])
print((r.stderr or "")[-300:])

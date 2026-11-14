# -*- coding: utf-8 -*-
"""P01 · re-correr validate en copia fresca y capturar el detalle EXACTO de NEW-02."""
import subprocess, shutil
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
dst = SB / "P01"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(TALLER, dst)
r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(dst),
                   capture_output=True, text=True, timeout=180, encoding="utf-8", errors="replace")
out = (r.stdout or "") + (r.stderr or "")
lines = out.splitlines()
for i, l in enumerate(lines):
    if "NEW-02" in l:
        print("LINEA:", l)
        print("DETALLE:", lines[i+1] if i+1 < len(lines) else "")
for l in lines:
    if l.startswith("VEREDICTO"): print("VEREDICTO:", l)
print("exit:", r.returncode)

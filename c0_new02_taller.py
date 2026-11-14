# -*- coding: utf-8 -*-
"""C0 · verifica NEW-02 en TALLER (no en la copia) y el conteo de evidencia."""
import sys, os, json, subprocess
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_checks_v2 as chk
man = json.loads((T/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
firm = man["anclajes"]["evidencia"]["archivos"]
calc = chk._hash_evidencia_estable()
print("evidencia firmada:", len(firm), "| calculada:", len(calc))
print("sobran (firmado - calculado):", sorted(set(firm)-set(calc))[:6])
print("faltan (calculado - firmado):", sorted(set(calc)-set(firm))[:6])
print("distintos:", sorted(k for k in set(firm)&set(calc) if firm[k]!=calc[k])[:6])
r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(T),
                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
ls = ((r.stdout or "")+(r.stderr or "")).splitlines()
for i,l in enumerate(ls):
    if "NEW-02" in l: print("VALIDA:", l.strip()); print("   ", ls[i+1].strip()[:200])
print([l for l in ls if l.startswith("VEREDICTO")])

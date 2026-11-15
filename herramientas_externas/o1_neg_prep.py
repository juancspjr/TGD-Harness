# -*- coding: utf-8 -*-
"""Negativa de integridad de P24.8: si el manifiesto dejara de rehusar con drift, el test DEBE fallar.
Se inyecta el defecto en una copia aparte (no en el sandbox ya usado)."""
import json, shutil, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
SRC = R / "sandbox" / "BAT1_F10"
D = R / "sandbox" / "BAT1_F10_NEG"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(SRC, D)
M = D / "01_Motor_SSoT" / "tgd_manifest.py"
s = M.read_text(encoding="utf-8")
i = s.find("CONTRACT_DRIFT_PUBLICACION")
print("contexto:", s[max(0, i - 400):i + 120].splitlines()[-6:])
# neutralizar la comprobacion de drift: el manifiesto firmaria con drift
cand = [l for l in s.splitlines() if "CONTRACT_DRIFT" in l]
print("lineas:", cand[:4])

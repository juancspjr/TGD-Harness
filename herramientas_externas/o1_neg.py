# -*- coding: utf-8 -*-
"""Inyecta el defecto (manifiesto que firma con drift) y corre P24.8: debe FALLAR."""
import json, subprocess, sys
from pathlib import Path
D = Path(r"C:\Users\juancarlos\TGD\sandbox\BAT1_F10_NEG")
M = D / "01_Motor_SSoT" / "tgd_manifest.py"
s = M.read_text(encoding="utf-8")
old = "    if _drifts:\n"
new = "    if False and _drifts:  # DEFECTO INYECTADO (negativa de integridad P24.8)\n"
if old not in s:
    raise SystemExit("ABORT: no se encontro el guard")
M.write_text(s.replace(old, new, 1), encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_run_p248.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=2400)
print((r.stdout or "").strip()[:400])

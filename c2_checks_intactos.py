# -*- coding: utf-8 -*-
"""SIN_AMNISTIAS: los checks previos (baseline 3352818) siguen intactos, en orden, y solo se anaden CAP-01..05."""
import importlib.util, subprocess, sys, tempfile
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
MOTOR = R / "taller" / "01_Motor_SSoT"
BASE = "3352818"
sys.path.insert(0, str(MOTOR))

import tgd_validate as actual
ids_actual = [c[0] for c in actual.CHECKS]
ids_desc = {c[0]: c[1] for c in actual.CHECKS}

src = subprocess.run(["git", "show", f"{BASE}:taller/01_Motor_SSoT/tgd_validate.py"],
                     cwd=str(R), capture_output=True, text=True, encoding="utf-8")
tmp = Path(tempfile.mkdtemp(prefix="tgd_base_")) / "base_validate.py"
tmp.write_text(src.stdout, encoding="utf-8")
spec = importlib.util.spec_from_file_location("base_validate", str(tmp))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ids_base = [c[0] for c in base.CHECKS]

print(f"baseline {BASE}: {len(ids_base)} checks | ahora: {len(ids_actual)}")
print("prefijo identico (mismos ids, mismo orden):", ids_actual[:len(ids_base)] == ids_base)
print("anadidos al final:", ids_actual[len(ids_base):])
print("descripciones intactas:", all(ids_desc[i] == d for i, d in
      zip(ids_base, [c[1] for c in base.CHECKS])))

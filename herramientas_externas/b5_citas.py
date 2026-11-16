# -*- coding: utf-8 -*-
"""Las 8 citas: linea identica a GIT (no se tocaron)."""
import subprocess
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
CITAS = {"tgd_check_54.py": [3, 4, 18, 68, 237],
         "tgd_diagnostic_check.py": [674],
         "tgd_validate.py": [806, 808]}
ok = True
for f, lineas in CITAS.items():
    vivo = (R / "taller" / "01_Motor_SSoT" / f).read_text(encoding="utf-8").splitlines()
    git = subprocess.run(["git", "show", f"HEAD:taller/01_Motor_SSoT/{f}"], cwd=str(R),
                         capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    for n in lineas:
        a = vivo[n - 1] if n <= len(vivo) else "(falta)"
        b = git[n - 1] if n <= len(git) else "(falta)"
        igual = a == b
        ok = ok and igual
        print(f"{f}:{n} {'OK ' if igual else 'DIF'} | {a.strip()[:90]}")
print("8 citas intactas:", ok)

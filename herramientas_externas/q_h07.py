# -*- coding: utf-8 -*-
import json, subprocess, sys
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"],
                   cwd=str(T), capture_output=True, text=True, encoding="utf-8", errors="replace")
d = None
for line in reversed((r.stdout or "").splitlines()):
    if line.strip().startswith("{"):
        try:
            d = json.loads(line); break
        except Exception:
            pass
print("EXIT", r.returncode, "VER", (d or {}).get("veredicto"))
for x in (d or {}).get("rojos", []):
    print(x.get("code"), ":", x.get("detalle", "")[:600])

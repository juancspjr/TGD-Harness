# -*- coding: utf-8 -*-
"""O1 · el codigo exacto: correr el PREFLIGHT sobre la spec de absorcion del fixture."""
import json, os, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B2_F11C_FINAL"
code = r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery_f11c as F
copia = os.getcwd()
# construir la spec de absorcion sin aplicarla
import tgd_spec_gob as G
import sqlite3
F._spec = lambda c, n, obj: open(os.path.join(c, n), "w", encoding="utf-8").write(json.dumps(obj, ensure_ascii=False))
try:
    F._sembrar_herramienta(copia)
except Exception as exc:
    print("ABORTO:", str(exc)[:200])
# la spec quedo escrita? correr preflight sobre ella
p = os.path.join(copia, "_p26_absorcion.json")
if os.path.isfile(p):
    r = subprocess.run([sys.executable, os.path.join("01_Motor_SSoT", "tgd_preflight.py"), p],
                       cwd=copia, capture_output=True, text=True)
    print("EXIT", r.returncode)
    print((r.stdout or "")[-700:])
'''
(D / "_o1.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_o1.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=1800)
print((r.stdout or "")[-1200:])
print((r.stderr or "")[-300:])

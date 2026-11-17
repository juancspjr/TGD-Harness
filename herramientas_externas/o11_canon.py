# -*- coding: utf-8 -*-
"""O2 · D1 canon: op_capability_retire usa C.canon en vez de .replace(os.sep)."""
import hashlib, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
B = R / "custodia" / "backup_o11"
p = T / "01_Motor_SSoT" / "tgd_telemetry.py"
s = p.read_text(encoding="utf-8")
old = '        clave = _os.path.relpath(ruta, _os.path.dirname(_S.C.DB_PATH)).replace(_os.sep, "/")'
new = '        clave = _S.C.canon(_os.path.relpath(ruta, _os.path.dirname(_S.C.DB_PATH)))'
print("occurrences:", s.count(old))
assert s.count(old) == 1
B.mkdir(parents=True, exist_ok=True)
shutil.copy2(p, B / "tgd_telemetry.py")
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("sha:", hashlib.sha256(p.read_bytes()).hexdigest()[:16], "bytes:", p.stat().st_size)
c = subprocess.run([sys.executable, "-B", "-m", "py_compile", str(p)], capture_output=True, text=True)
print("COMPILA", c.returncode == 0)

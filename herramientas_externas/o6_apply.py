# -*- coding: utf-8 -*-
"""O6 · traspaso byte a byte sandbox->vivo de los 3 archivos probados, con backup."""
import hashlib, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "O6"
B = R / "custodia" / "backup_o6"
files = ["01_Motor_SSoT/tgd_battery_f11c.py", "01_Motor_SSoT/tgd_telemetry.py",
         "01_Motor_SSoT/tgd_broker.py"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for rel in files:
    (B / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(T / rel, B / rel)
    shutil.copy2(S / rel, T / rel)
    a, b = sha(T / rel), sha(S / rel)
    print(rel, "OK" if a == b else "DIFIERE", a[:16], (T / rel).stat().st_size, "B")
    assert a == b
bad = []
for rel in files:
    c = subprocess.run([sys.executable, "-B", "-m", "py_compile", str(T / rel)],
                       capture_output=True, text=True)
    if c.returncode:
        bad.append((rel, c.stderr[-200:]))
print("COMPILA:", "SI" if not bad else bad)

# -*- coding: utf-8 -*-
"""FIX · traspaso de los 3 archivos y arranque del proof (bateria) en el vivo."""
import hashlib, shutil, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "F15FIX"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for rel in ("01_Motor_SSoT/tgd_battery.py", "01_Motor_SSoT/tgd_battery_f15.py",
            "01_Motor_SSoT/tgd_battery_f16.py"):
    b = R / "custodia" / "backup_f15fix" / rel
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(T / rel, b)
    shutil.copy2(S / rel, T / rel)
    assert sha(T / rel) == sha(S / rel), rel
    print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")

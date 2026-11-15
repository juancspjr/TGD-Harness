# -*- coding: utf-8 -*-
"""C2 · G3 transfer: 8 archivos byte a byte desde sandbox\C2_lote al taller, con backup y sha256."""
import hashlib, shutil
from datetime import datetime
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
SRC = R / "sandbox" / "C2_lote"
T = R / "taller"
ARCH = [
 "01_Motor_SSoT/tgd_capability_check.py",
 "01_Motor_SSoT/tgd_capability_registry.py",
 "01_Motor_SSoT/tgd_diagnostic_check.py",
 "01_Motor_SSoT/tgd_telemetry.py",
 "01_Motor_SSoT/tgd_amend.py",
 "01_Motor_SSoT/tgd_validate.py",
 "01_Motor_SSoT/tgd_common.py",
 "01_Motor_SSoT/tgd_contract_scan.py",
]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
backup = R / "custodia" / ("backup_c2_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
print("backup:", backup)
rows = []
for rel in ARCH:
    s, d = SRC / rel, T / rel
    antes = sha(d) if d.is_file() else None
    if d.is_file():
        (backup / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d, backup / rel)
    shutil.copy2(s, d)
    despues = sha(d)
    ok = despues == sha(s)
    rows.append({"archivo": rel, "sha_antes_taller": (antes or "(nuevo)")[:16],
                 "sha_sandbox": sha(s)[:16], "sha_despues": despues[:16], "iguales": ok})
    print(f"{'OK' if ok else 'FALLA'} {rel:46s} {antes[:12] if antes else '(nuevo)':12s} -> {despues[:12]}")
    if not ok: raise SystemExit("ABORT: sha distinto tras copiar " + rel)
(R / "estado" / "C2_G3_TRANSFER.json").write_text(
  __import__("json").dumps({"backup": str(backup.relative_to(R)), "archivos": rows}, ensure_ascii=False, indent=1),
  encoding="utf-8")
print("transfer OK:", len(rows), "archivos")

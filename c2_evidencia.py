# -*- coding: utf-8 -*-
"""C2 · evidencia final: sha256 de los archivos traspasados (taller vs sandbox) + checks intactos."""
import hashlib, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
EV = R / "estado" / "C2_G3_EVIDENCIA"
EV.mkdir(parents=True, exist_ok=True)

ARCH = [
 ("01_Motor_SSoT/tgd_capability_check.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_capability_registry.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_diagnostic_check.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_telemetry.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_amend.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_validate.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_common.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_contract_scan.py", "sandbox/C2_lote"),
 ("01_Motor_SSoT/tgd_generate_views.py", "sandbox/C2_fix_d2"),
]
rows = []
for rel, sb in ARCH:
    a, b = T / rel, R / sb / rel
    ha = hashlib.sha256(a.read_bytes()).hexdigest()
    hb = hashlib.sha256(b.read_bytes()).hexdigest()
    rows.append({"archivo": rel, "sandbox": sb, "sha256": ha, "iguales": ha == hb, "bytes": a.stat().st_size})
    print(f"{'OK ' if ha == hb else 'NO '} {rel:44s} {ha[:16]} {a.stat().st_size:6d} B  {sb}")
(EV / "C2_SHA256_TRASPASO.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
print("todos iguales:", all(r["iguales"] for r in rows), "|", len(rows), "archivos")

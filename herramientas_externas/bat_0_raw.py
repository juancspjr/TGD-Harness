# -*- coding: utf-8 -*-
"""BAT-0 · extrae las 21 fallas con su detalle medido del log de la bateria aplicada."""
import json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
LOG = R / "taller" / "04_Evidencia_Correcciones" / "BATTERY_ADV_FIX.log"
t = LOG.read_text(encoding="utf-8", errors="ignore").splitlines()
filas = []
for i, l in enumerate(t):
    if l.startswith("[FALLA]"):
        cab = l[len("[FALLA]"):].strip()
        det = t[i + 1].strip() if i + 1 < len(t) and not t[i + 1].startswith("[") else ""
        filas.append({"test": cab.split(" · ")[0], "nombre": cab.split(" · ", 1)[-1], "detalle": det[:400]})
print("fallas:", len(filas))
for f in filas:
    print(f"{f['test']:8s} {f['nombre'][:70]}")
    print("        ", f["detalle"][:220])
(R / "estado" / "BAT_0_RAW.json").write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")

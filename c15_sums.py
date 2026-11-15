# -*- coding: utf-8 -*-
"""C1.5 · actualiza C1_HUECOS y genera C1_5_SHA256SUMS."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
C = json.loads((E / "C1_CAPACIDADES.json").read_text(encoding="utf-8"))
(E / "C1_HUECOS.json").write_text(json.dumps(C["huecos"], ensure_ascii=False, indent=1), encoding="utf-8")

files = [E / "C1_5_CORRECCIONES.json", E / "C1_MAPA.md", E / "C1_CAPACIDADES.json",
         E / "C1_HUECOS.json", E / "C1_EVIDENCIA.json", E / "C0_5_COMPLEMENTO.json"]
files += sorted((E / "C1_5_CONTRAEJEMPLOS").glob("*.txt"))
files += [R / "c15_discover.py", R / "c15_obs_canary.py", R / "c15_evidence2.py",
          R / "c15_counterexamples.py", R / "c15_finalize.py"]
lines = []
for f in files:
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    lines.append(f"{h}  {f.stat().st_size}  {f.relative_to(R).as_posix()}")
    print(f"{f.relative_to(R).as_posix():52s} {f.stat().st_size:7d}  {h}")
(E / "C1_5_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("C1_5_SHA256SUMS.txt:", len(lines), "archivos")
print("sin_juez_adrs:", C["huecos"].get("sin_juez_adrs_n"))

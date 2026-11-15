# -*- coding: utf-8 -*-
"""C1 · SHA256SUMS de los artefactos C0.5/C1."""
import hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
files = [E / "C0_5_COMPLEMENTO.json", E / "C1_CAPACIDADES.json", E / "C1_MAPA.md",
         E / "C1_HUECOS.json", E / "C1_EVIDENCIA.json",
         R / "c05_complemento.py", R / "c05_fix.py", R / "c1_evidence.py",
         R / "c1_mapping.py", R / "c1_fix.py"]
files += sorted((E / "C1_EVIDENCIA").glob("*.txt"))
lines = []
for f in files:
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    lines.append(f"{h}  {f.stat().st_size}  {f.relative_to(R).as_posix()}")
    print(f"{f.relative_to(R).as_posix():46s} {f.stat().st_size:7d}  {h}")
(E / "C1_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("C1_SHA256SUMS.txt:", len(lines), "archivos")

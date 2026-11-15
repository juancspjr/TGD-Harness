# -*- coding: utf-8 -*-
"""C1.6 · los 5 manuales de ADR-067: buscar en durables y zips (read-only)."""
import zipfile, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
NOMBRES = ["CARGA_IDEAS", "VISION_HOLISTICA", "EVASION", "WINDOWS_11"]
CUSTODIA = ["MANUAL_CUSTODIA", "CUSTODIA.md", "CUSTODIA_"]
zips = sorted(p for p in R.rglob("*.zip") if "sandbox" not in p.parts)
print("zips escaneados:", len(zips))
hallazgos = []
for z in zips:
    try:
        with zipfile.ZipFile(z) as f:
            for n in f.namelist():
                up = n.upper()
                for nombre in NOMBRES + CUSTODIA:
                    if nombre in up:
                        data = f.read(n)
                        hallazgos.append({"zip": str(z.relative_to(R)), "miembro": n,
                                          "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    except Exception as e:
        print("ZIP ILEGIBLE:", z.relative_to(R), type(e).__name__, e)
print("hallazgos en zips:", len(hallazgos))
for h in hallazgos: print(h)

# busqueda en el arbol (nombres de archivo)
print("\narchivos en el arbol con esos nombres:")
for p in R.rglob("*"):
    if not p.is_file() or "sandbox" in p.parts: continue
    up = p.name.upper()
    if any(n in up for n in NOMBRES + CUSTODIA):
        print(p.relative_to(R), p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()[:16])

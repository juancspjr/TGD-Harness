# -*- coding: utf-8 -*-
"""P01 · deriva REAL de evidencia estable (claves relativas a 04_Evidencia_Correcciones)."""
import json, hashlib
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
man = json.loads((T/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
arch = man["anclajes"]["evidencia"]["archivos"]
base = T/"04_Evidencia_Correcciones"
drift, missing = [], []
for rel, sha_man in arch.items():
    p = base / rel
    if not p.is_file():
        missing.append(rel); continue
    sha_disk = hashlib.sha256(p.read_bytes()).hexdigest()
    if sha_disk != sha_man:
        drift.append({"clave": rel, "manifest": sha_man[:12], "disco": sha_disk[:12]})
print("anclados:", len(arch), "| drift:", len(drift), "| missing:", len(missing))
for d in drift: print("  DRIFT:", d)
for m in missing[:10]: print("  MISSING:", m)
print("--- archivo del manifiesto que coincide con la clave 'STATE_MANIFEST.json' ---")
p = base/"STATE_MANIFEST.json"
print("existe en 04_Evidencia:", p.is_file(), "| sha:", hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.is_file() else None)
print("manifest dice:", arch.get("STATE_MANIFEST.json"))

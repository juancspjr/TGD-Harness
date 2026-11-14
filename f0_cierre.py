# -*- coding: utf-8 -*-
"""F0 CIERRE — verifica taller intacto + genera SHA256SUMS de los artefactos F0."""
import hashlib, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
ESTADO = ROOT / "estado"

# 1) taller intacto
db_bytes = (TALLER/"02_Base_Datos"/"tgd_core.db").read_bytes()
db_sha = hashlib.sha256(db_bytes).hexdigest()
import sqlite3
c = sqlite3.connect(f"file:{(TALLER/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
defect = c.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]
c.close()
baseline = "fa4fee357bfdc13d98e1d910d47fa482f9bc871d0a36fff39033d229a70d9d7b"
taller_intacto = (db_sha == baseline) and (defect == 48930)
print("taller db_sha256:", db_sha)
print("taller defect_log:", defect)
print("TALLER_INTACTO:", taller_intacto)

# 2) artefactos F0
arts = sorted(ESTADO.glob("F0_*.json"))
sums = {}
for a in arts:
    b = a.read_bytes()
    sums[a.name] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    print(f"{a.name:30s} {len(b):7d} bytes  {sums[a.name]['sha256']}")

(ESTADO/"F0_SHA256SUMS.txt").write_text(
    "\n".join(f"{v['sha256']}  {v['bytes']}  {k}" for k, v in sums.items()) + "\n", encoding="utf-8")
print("\nF0_SHA256SUMS.txt escrito con", len(sums), "artefactos (el acta se suma al final)")

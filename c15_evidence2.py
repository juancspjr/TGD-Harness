# -*- coding: utf-8 -*-
"""C1.5 · evidencia para contraejemplos: deliverables, manuales, JEV API, MMD."""
import sqlite3, json, zipfile
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("=== deliverables ===")
for r in c.execute("SELECT * FROM deliverables"):
    print(dict(r))
print("\n=== elements CAP:EXTRACTOR ===")
for r in c.execute("SELECT id, estado, ref_decision, regla FROM elements WHERE id LIKE 'CAP:%' ORDER BY id"):
    print(dict(r))
print("\n=== elements total ===", c.execute("SELECT COUNT(*) FROM elements").fetchone()[0])
c.close()
print("\n=== manuales ADR-067 en taller ===")
for nombre in ("CARGA_IDEAS", "VISION_HOLISTICA", "EVASION", "CUSTODIA", "WINDOWS_11"):
    hits = [p for p in T.rglob("*") if nombre.lower() in p.name.lower()]
    print(nombre, "->", [str(p.relative_to(T)) for p in hits][:3])
print("\n=== manuales en el zip ===")
z = R / "custodia" / "TGD_V86_LOTE.zip"
with zipfile.ZipFile(z) as f:
    names = f.namelist()
for nombre in ("CARGA_IDEAS", "VISION_HOLISTICA", "EVASION", "CUSTODIA", "WINDOWS_11", "DOCUMENTACION"):
    hits = [n for n in names if nombre.lower() in n.lower()]
    print(nombre, "->", hits[:4])

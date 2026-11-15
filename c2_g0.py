# -*- coding: utf-8 -*-
"""C2 · G0: medir esquema real de elements y capability_declare. HIPOTESIS DECLARADA ANTES."""
import sqlite3, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
print("HIPOTESIS (declarada antes de consultar):")
print("  H1: elements = (id, formato_dominio, regla, ref_decision, estado)")
print("  H2: capability_declare escribe contracts (generador='capability_declare'), NO elements")
print("  H3: las 3 CAP:EXTRACTOR_* viven en elements (active, ADR-071) y nacieron por element_insert (#499)")
print("  H4: no existe tabla capabilities")
print()
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("=== elements columnas ===")
print([r["name"] for r in c.execute("PRAGMA table_info(elements)")])
print("=== contracts columnas ===")
print([r["name"] for r in c.execute("PRAGMA table_info(contracts)")])
print("=== las 3 CAP:EXTRACTOR_* ===")
for r in c.execute("SELECT id, formato_dominio, estado, ref_decision, substr(regla,1,80) r FROM elements WHERE id LIKE 'CAP:%'"):
    print(dict(r))
print("=== #499 spec ops ===")
r = c.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=499").fetchone()
if r:
    d = json.loads(r[0]); print([op.get("op") for op in d.get("operations", [])])
print("=== capability_declare: contratos ===")
for r in c.execute("SELECT ruta_archivo, generador, refs_nivel1 FROM contracts WHERE generador='capability_declare'"):
    print(dict(r))
print("=== existe capabilities? ===")
print([r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%capabil%'")])
print("=== tamano tgd_validate ===")
print((T/'01_Motor_SSoT'/'tgd_validate.py').stat().st_size, "bytes (cap 53248)")
c.close()

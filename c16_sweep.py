# -*- coding: utf-8 -*-
"""C1.6 · barrido de tablas donde pueda haber capacidad declarada (read-only)."""
import sqlite3, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row

tablas = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("tablas:", len(tablas))
hits = {}
for t in tablas:
    cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})")]
    textcols = []
    for col in cols:
        try:
            n = c.execute(f"SELECT COUNT(*) FROM {t} WHERE CAST({col} AS TEXT) LIKE '%CAP:%' OR "
                          f"CAST({col} AS TEXT) LIKE '%capability%' OR CAST({col} AS TEXT) LIKE '%capacidad%'").fetchone()[0]
            if n: textcols.append((col, n))
        except Exception:
            pass
    if textcols:
        hits[t] = {"columnas": textcols, "filas": c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]}
for t, h in hits.items(): print(t, "->", h)

print("\n=== elements (46) ===")
for r in c.execute("SELECT * FROM elements ORDER BY id"):
    d = dict(r)
    print(d)
print("\n=== contracts generador=capability_declare ===")
for r in c.execute("SELECT ruta_archivo, generador, refs_nivel1, hash_codigo FROM contracts WHERE generador='capability_declare'"):
    print(dict(r))
print("\n=== entities con kind/name cap ===")
for r in c.execute("SELECT id, kind, name, ref_decision FROM entities WHERE id LIKE 'CAP:%' OR kind LIKE '%cap%' OR name LIKE '%cap%' LIMIT 20"):
    print(dict(r))
print("\n=== op_capability_declare destino (codigo) ===")
src = (T/"01_Motor_SSoT"/"tgd_amend.py").read_text(encoding="utf-8")
i = src.find("def op_capability_declare")
print(src[i:i+1200])
c.close()

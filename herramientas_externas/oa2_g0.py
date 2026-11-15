# -*- coding: utf-8 -*-
"""O-A' · G0 read-only: nombres reales de tablas pattern* + API publica del arbitro."""
import ast
import sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
tablas = [r[0] for r in x.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'pattern%'")]
idx = [r[0] for r in x.execute("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'pattern%'")]
x.close()
print("TABLAS pattern*:", tablas)
print("INDICES pattern*:", idx)

src = (T / "01_Motor_SSoT" / "tgd_pattern_arbiter.py").read_text(encoding="utf-8")
arbol = ast.parse(src)
defs = [n.name for n in arbol.body if isinstance(n, ast.FunctionDef)]
print("FUNCIONES del arbitro:", defs)
for nombre in ("extraer_forma", "modulo_de_op", "clasificar_op", "campos_leidos"):
    print(f"  {nombre}:", "SI" if nombre in defs else "NO")

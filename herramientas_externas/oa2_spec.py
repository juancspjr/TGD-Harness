# -*- coding: utf-8 -*-
"""O-A' · como se construye la propuesta/spec de un patron de forma."""
import ast, sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
src = (T / "01_Motor_SSoT" / "tgd_pattern_arbiter.py").read_text(encoding="utf-8")
s = src.splitlines()
arbol = ast.parse(src)
for n in arbol.body:
    if isinstance(n, ast.FunctionDef) and n.name in ("_spec_patron", "_fijar_propuesta", "resolver"):
        print(f"--- {n.name} ({n.lineno}-{n.end_lineno}) ---")
        print("\n".join(s[n.lineno - 1:n.end_lineno][:34]))
        print()
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("proposals por estado:", x.execute("SELECT estado, COUNT(*) FROM pattern_proposals GROUP BY 1").fetchall())
print("cols:", [r[1] for r in x.execute("PRAGMA table_info(pattern_proposals)")])
print("ejemplo:", x.execute("SELECT * FROM pattern_proposals LIMIT 1").fetchone())
x.close()

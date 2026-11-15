# -*- coding: utf-8 -*-
"""O-A'' · el juez de formas: cotejar_conformidad y _comparar (texto literal)."""
import ast
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
src = (T / "01_Motor_SSoT" / "tgd_pattern_arbiter.py").read_text(encoding="utf-8")
s = src.splitlines()
arbol = ast.parse(src)
for n in arbol.body:
    if isinstance(n, ast.FunctionDef) and n.name in ("cotejar_conformidad", "_comparar", "_formas_activas"):
        print(f"===== {n.name} ({n.lineno}-{n.end_lineno}) =====")
        print("\n".join(s[n.lineno - 1:n.end_lineno]))
        print()

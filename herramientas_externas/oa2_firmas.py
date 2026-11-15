# -*- coding: utf-8 -*-
"""O-A' · firmas y cuerpos cortos de las funciones publicas del arbitro."""
import ast
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
src = (T / "01_Motor_SSoT" / "tgd_pattern_arbiter.py").read_text(encoding="utf-8")
s = src.splitlines()
arbol = ast.parse(src)
for n in arbol.body:
    if isinstance(n, ast.FunctionDef) and n.name in ("modulo_de_op", "extraer_forma", "campos_leidos", "clasificar_op"):
        print(f"--- {n.name} (linea {n.lineno}-{n.end_lineno}) ---")
        print("\n".join(s[n.lineno - 1:n.end_lineno][:26]))

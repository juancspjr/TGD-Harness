# -*- coding: utf-8 -*-
"""B5 · refinamiento: un id EMBEBIDO EN PROSA es cita; un id COMO VALOR (igual o en ruta) es rastro.
Se reemplaza _rastros_en_codigo por la version AST-sobre-constantes."""
import re
from pathlib import Path
P = Path(r"C:\Users\juancarlos\TGD\sandbox\B5\01_Motor_SSoT\tgd_evolve.py")
s = P.read_text(encoding="utf-8")
i = s.find("def _rastros_en_codigo(texto):")
j = s.find("\n\ndef _correr(cmd, cwd):", i)
assert i > 0 and j > i
NEW = '''def _rastros_en_codigo(texto):
    """B5 (ADR-081): CITAR la ley vs CABLEAR el proyecto.
    Cita = el id dentro de un comentario, un docstring o una PROSA (literal con
    palabras). Rastro = el id COMO VALOR: literal que es el id, o lo lleva como
    segmento de ruta/identificador de dominio. Devuelve [(id, linea)]."""
    import ast as _a
    fuera = []
    try:
        arbol = _a.parse(texto)
    except SyntaxError:
        for i, linea in enumerate(texto.splitlines(), 1):
            for rx in RASTRO_TALLER:
                for m in rx.finditer(linea):
                    fuera.append((m.group(0), i))
        return fuera
    doc = set()
    for nodo in _a.walk(arbol):
        if isinstance(nodo, (_a.Module, _a.FunctionDef, _a.AsyncFunctionDef, _a.ClassDef)):
            cuerpo = getattr(nodo, "body", []) or []
            if (cuerpo and isinstance(cuerpo[0], _a.Expr)
                    and isinstance(cuerpo[0].value, _a.Constant)
                    and isinstance(cuerpo[0].value.value, str)):
                c = cuerpo[0].value
                for ln in range(c.lineno, (getattr(c, "end_lineno", None) or c.lineno) + 1):
                    doc.add(ln)
    for nodo in _a.walk(arbol):
        if not (isinstance(nodo, _a.Constant) and isinstance(nodo.value, str)):
            continue
        if nodo.lineno in doc:
            continue
        val = nodo.value.strip()
        for rx in RASTRO_TALLER:
            for m in rx.finditer(val):
                ident = m.group(0)
                resto = len(val) - len(ident)
                prosa = resto > 5 and (" " in val or "," in val or "·" in val or ":" in val)
                if prosa:
                    continue  # cita dentro de una descripcion legible
                fuera.append((ident, nodo.lineno))
    return fuera
'''
P.write_text(s[:i] + NEW + s[j:], encoding="utf-8")
print("helper reemplazado | bytes:", P.stat().st_size)

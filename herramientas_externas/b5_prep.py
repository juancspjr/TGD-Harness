# -*- coding: utf-8 -*-
"""CS1/B5 · sandbox: el detector distingue CITAR (comentario/docstring) de CABLEAR (valor).
Dos lados medidos. No toca las 8 citas."""
import hashlib, re, shutil
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "B5"
if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
E = S / "01_Motor_SSoT" / "tgd_evolve.py"
s = E.read_text(encoding="utf-8")

HELPER = '''

def _rastros_en_codigo(texto):
    """B5 (ADR-081): separa CITAR la ley de CABLEAR el proyecto.
    Devuelve [(id, linea)] de los ADR/PDR que aparecen FUERA de comentarios y de
    docstrings: un id como VALOR (constante, ruta, dominio) es rastro; una cita en
    comentario o docstring es procedencia de la ley y pasa."""
    import ast as _a
    import io as _io
    import tokenize as _tk
    doc = set()
    try:
        arbol = _a.parse(texto)
    except SyntaxError:
        arbol = None
    if arbol is not None:
        for nodo in _a.walk(arbol):
            if isinstance(nodo, (_a.Module, _a.FunctionDef, _a.AsyncFunctionDef, _a.ClassDef)):
                cuerpo = getattr(nodo, "body", []) or []
                if (cuerpo and isinstance(cuerpo[0], _a.Expr)
                        and isinstance(cuerpo[0].value, _a.Constant)
                        and isinstance(cuerpo[0].value.value, str)):
                    c = cuerpo[0].value
                    for ln in range(c.lineno, (getattr(c, "end_lineno", None) or c.lineno) + 1):
                        doc.add(ln)
    fuera = []
    for i, linea in enumerate(texto.splitlines(), 1):
        if i in doc:
            continue
        corte = linea.find("#")
        visible = linea if corte < 0 else linea[:corte]
        for rx in RASTRO_TALLER:
            for m in rx.finditer(visible):
                fuera.append((m.group(0), i))
    return fuera
'''
s = s.replace("\n\ndef _correr(cmd, cwd):", HELPER + "\n\ndef _correr(cmd, cwd):", 1)

OLD = '''                        if permitir and re.fullmatch(r"(ADR|PDR)-0\\d\\d", m.group(0)):
                            continue
                        raise RuntimeError(f"NEW-E: rastro del taller en {nombre}: "
                                           f"{m.group(0)!r} — el núcleo es universal")'''
NEW = '''                        if m.group(0) not in _ids_en_codigo:
                            continue  # cita en comentario/docstring: procedencia, no rastro
                        if permitir and re.fullmatch(r"(ADR|PDR)-0\\d\\d", m.group(0)):
                            continue
                        raise RuntimeError(f"NEW-E: rastro del taller en {nombre}: "
                                           f"{m.group(0)!r} — valor de código, no cita (B5)")'''
assert OLD in s, "no se encontro el raise de NEW-E"
s = s.replace(OLD, NEW, 1)
# calcular los ids-en-codigo una vez por archivo, antes del bucle de regex
s = s.replace("                        for m in ", "                        _ids_en_codigo = {i for i, _l in _rastros_en_codigo(texto)}\n                        for m in ", 1)
E.write_text(s, encoding="utf-8")
print("evolve parcheado:", E.stat().st_size, "B | helper:", "_rastros_en_codigo" in s,
      "| ids_en_codigo:", "_ids_en_codigo" in s)

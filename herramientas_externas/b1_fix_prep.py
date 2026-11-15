# -*- coding: utf-8 -*-
"""B1 AUTORIZADO · copia: condicionalidad (declara contratados OR drift real) + referencia fechada
(PATTERN_FORMAS_DESDE) + mapeo ABORT-002 fuera. Mide N/M y los dos lados."""
import json, os, re, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B1_FIX"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

A = D / "01_Motor_SSoT" / "tgd_pattern_arbiter.py"
s = A.read_text(encoding="utf-8")

# (1) ventana de la referencia
s = s.replace(
    '    umbral = int(fila[0])\n    problemas = []',
    '    umbral = int(fila[0])\n'
    '    _fd = cur.execute("SELECT value FROM ssot_meta WHERE key=\'PATTERN_FORMAS_DESDE\'").fetchone()\n'
    '    desde_formas = int(_fd[0]) if _fd and str(_fd[0]).lstrip("#").isdigit() else umbral\n'
    '    umbral = max(umbral, desde_formas)  # la referencia tambien tiene ventana (B1)\n'
    '    problemas = []', 1)

# (2) condicionalidad del proof: declarado OR drift real
s = s.replace(
    '    n_ops = 0\n    n_unidades = 0',
    '    import os as _os\n'
    '    from tgd_contract_scan import ast_sha256 as _ast\n'
    '    _contratados = {_os.path.basename(r[0]) for r in cur.execute("SELECT ruta_archivo FROM contracts")}\n'
    '    _drift = False\n'
    '    for _ruta, _h in cur.execute("SELECT ruta_archivo, hash_codigo FROM contracts"):\n'
    '        _p = _os.path.join(C.BASE_DIR, _os.path.basename(_ruta))\n'
    '        if _os.path.isfile(_p) and _ast(_p) != _h:\n'
    '            _drift = True\n'
    '            break\n'
    '    n_ops = 0\n    n_unidades = 0', 1)

s = s.replace(
    '            for pid, shape in mapa[otype]:\n                nl, dv, fa = _comparar(op, otype, shape)',
    '            for pid, shape in mapa[otype]:\n'
    '                _sh = shape\n'
    '                if otype == "spec":\n'
    '                    _imp = spec.get("impacto") or {}\n'
    '                    _mods = {x for x in list(_imp.get("nodos", [])) + list(_imp.get("no_visibles", []))\n'
    '                             if x in _contratados}\n'
    '                    if not _mods and not _drift:\n'
    '                        _req = [c for c in shape.get("requeridos", []) if c != "battery_proof"]\n'
    '                        _opt = sorted(set(shape.get("opcionales", [])) |\n'
    '                                      ({"battery_proof"} if "battery_proof" in shape.get("requeridos", []) else set()))\n'
    '                        _sh = {"requeridos": _req, "opcionales": _opt, "subcampos": shape.get("subcampos", {})}\n'
    '                nl, dv, fa = _comparar(op, otype, _sh)', 1)
A.write_text(s, encoding="utf-8")
print("arbiter parcheado:", A.stat().st_size, "B | condicional:", "_drift" in s, "| ventana:", "PATTERN_FORMAS_DESDE" in s)

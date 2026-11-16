# -*- coding: utf-8 -*-
"""O2b · denominador de ITERACION (specs examinadas) + O3 barrido AST de la clase."""
import ast
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
P = D / "01_Motor_SSoT" / "tgd_capability_check.py"
s = P.read_text(encoding="utf-8")
# materializar y contar
s = s.replace("    malos, amnistia = [], []\n    for cid, sj in cur.execute(",
              "    malos, amnistia = [], []\n    _filas = cur.execute(", 1)
s = s.replace('"SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)).fetchall():',
              '"SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)).fetchall()\n'
              '    n_specs = len(_filas)\n    for cid, sj in _filas:', 1)
s = s.replace('return False, f"CAP-05 CRITERIO-SIN-NEGATIVA: {malos[:5]} sin contraejemplo EJECUTADO (changeset aplicado)"',
              'return False, (f"CAP-05 CRITERIO-SIN-NEGATIVA: {malos[:5]} sin contraejemplo EJECUTADO "'
              '(changeset aplicado; {n_specs} specs examinadas)")')
s = s.replace('f"({len(aplicados)} aplicados evaluados; pre-existentes exentos)")',
              'f"({n_specs} specs examinadas post-{desde}, {len(aplicados)} aplicados en la base; pre-existentes exentos)")')
P.write_text(s, encoding="utf-8")
import py_compile
py_compile.compile(str(P), doraise=True)
print("denominador de iteracion anadido | compila")

# O3 · barrido AST: for ... in cur.execute(...) con cur.execute(...) anidado
M = D / "01_Motor_SSoT"
hallazgos, iteran = [], 0
for f in sorted(M.glob("*.py")):
    try:
        arbol = ast.parse(f.read_text(encoding="utf-8", errors="ignore"))
    except SyntaxError:
        continue
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.For):
            continue
        it = nodo.iter
        es_exec = (isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute)
                   and it.func.attr in ("execute", "fetchall", "fetchone"))
        if not es_exec:
            continue
        # ¿itera sobre un cursor? (heuristica: contiene 'cur' o 'cursor')
        src = ast.unparse(it)
        if "cur" not in src and "cursor" not in src:
            continue
        iteran += 1
        anidado = [n for n in ast.walk(nodo)
                   if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and n.func.attr == "execute" and n is not it]
        if anidado:
            hallazgos.append({"archivo": f.name, "linea": nodo.lineno,
                              "bucle": ast.unparse(it)[:80],
                              "anidado": ast.unparse(anidado[0])[:80]})
res = {"checks_que_iteran": iteran, "con_execute_anidado": len(hallazgos), "hallazgos": hallazgos[:20]}
(R / "estado" / "CAP05_O3_CLASE.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:1200])

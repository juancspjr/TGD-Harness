# -*- coding: utf-8 -*-
"""O2/O3 · denominador limpio del inventario y atribucion de PATTERN (read-only AST)."""
import ast, json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
M = R / "taller" / "01_Motor_SSoT"
filas = []
for f in sorted(M.glob("*.py")):
    try:
        arbol = ast.parse(f.read_text(encoding="utf-8", errors="ignore"))
    except SyntaxError:
        continue
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.For):
            continue
        it = ast.unparse(nodo.iter)
        if not (("cur.execute" in it or "cursor.execute" in it)):
            continue
        tiene_fetchall = ".fetchall()" in it
        anidados = [ast.unparse(n) for n in ast.walk(nodo)
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "execute" and ast.unparse(n) != it]
        if not anidados:
            clase, razon = "c_falso_positivo", "sin execute en el cuerpo"
        elif tiene_fetchall:
            clase, razon = "a_seguro", "bucle materializado con .fetchall()"
        else:
            clase, razon = "b_truncado", "execute interno sobre el MISMO cursor sin fetchall"
        filas.append({"archivo": f.name, "linea": nodo.lineno, "clase": clase, "razon": razon,
                      "iter": it[:90], "anidado": (anidados[0] if anidados else "")[:90]})
from collections import Counter
c = Counter(x["clase"] for x in filas)
res = {"flaggados": len(filas), "por_clase": dict(c),
       "truncados": [x for x in filas if x["clase"] == "b_truncado"],
       "sitios": filas}
(R / "estado" / "CLASE_CURSOR_DENOM.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("flaggados:", len(filas), "|", dict(c))
for x in filas:
    print(f"  {x['clase']:18s} {x['archivo']}:{x['linea']}  {x['razon']}")
# O3 · check 38: quien implementa y si trunca
arb = (M / "tgd_pattern_arbiter.py").read_text(encoding="utf-8").splitlines()
i = next(i for i, l in enumerate(arb) if "def cotejar_conformidad" in l)
j = next(j for j in range(i, len(arb)) if "SELECT c.id, s.spec_json" in arb[j])
print("check38 implementado en tgd_pattern_arbiter.cotejar_conformidad, bucle linea", j + 1)
print("  fetchall:", ".fetchall()" in arb[j])
print("  execute interno:", any("cur.execute(" in l for l in arb[j:j + 40]))

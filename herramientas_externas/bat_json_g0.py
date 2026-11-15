# -*- coding: utf-8 -*-
"""BAT-JSON · G0: los 41 sitios de parseo — que extraen, de que salida, que deberian extraer."""
import ast, json, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
M = R / "taller" / "01_Motor_SSoT"
TOK = ("VEREDICTO", "VERDE", "ROJO", "CONFORME", "FALLA", "defecto(s)", "verificaciones conformes")
sitios = []
for p in sorted(M.glob("tgd_battery*.py")):
    src = p.read_text(encoding="utf-8", errors="ignore")
    lineas = src.splitlines()
    arbol = ast.parse(src)
    for n in ast.walk(arbol):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            if any(t in n.value for t in TOK) and len(n.value) < 400:
                ln = n.lineno
                ctx = lineas[ln - 1].strip()
                sitios.append({"archivo": p.name, "linea": ln, "literal": n.value[:80], "contexto": ctx[:110]})
print("sitios:", len(sitios))
# clasificacion mecanica
def tipo(s):
    c = (s["contexto"] + " " + s["literal"]).lower()
    if "split('verdicto:')" in c or 'split("verdicto:")' in c:
        return "BUG: split con token mal escrito"
    if "startswith(\"veredicto" in c or "startswith('veredicto" in c:
        return "aserción/lectura de linea VEREDICTO"
    if "in vs" in c or "in salida" in c or "in out" in c:
        return "aserción por subcadena"
    if "re.compile" in c or "re.search" in c or "fullmatch" in c:
        return "conteo por regex (correcto si el regex es correcto)"
    if "== " in c or "!= " in c:
        return "comparación literal"
    return "diagnóstico/eco de texto"
for s in sitios:
    s["tipo"] = tipo(s)
    s["json_equivalente"] = ("d['veredicto']" if "veredicto" in (s["literal"] + s["contexto"]).lower()
                             else "d['rojos']/d['n_total']")
from collections import Counter
c = Counter(s["tipo"] for s in sitios)
res = {"total": len(sitios), "por_tipo": dict(c), "sitios": sitios,
       "nota": ("la clase es 'los tests leen texto'; el numero que importa es cuantos dependen del texto "
                "para AFIRMAR (no para diagnosticar)")}
(R / "estado" / "BAT_JSON_G0.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in c.items():
    print(f"{v:3d}  {k}")
print("ejemplos BUG:", [f"{s['archivo']}:{s['linea']}" for s in sitios if s["tipo"].startswith("BUG")])

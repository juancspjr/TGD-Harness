# -*- coding: utf-8 -*-
"""F0-02 — inventario canónico único (read-only). Resuelve 74/55 vs 60 vs 133/73/68."""
import ast, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
ESTADO = ROOT / "estado"

ZONAS = {"01_Motor_SSoT": "motor", "06_Herramientas_Auditor": "herramienta",
         "07_Mecanismos_Dominio": "dominio", "08_Hijo": "hijo", "09_Ejemplos": "ejemplo",
         "04_Evidencia_Correcciones": "evidencia"}

def analizar(p):
    src = p.read_bytes()
    try:
        tree = ast.parse(src.decode("utf-8"))
    except Exception as e:
        return {"error": str(e)[:80], "flags": [], "ops": [], "checks": [], "main": False}
    main, flags, ops, checks = False, [], [], []
    for n in ast.walk(tree):
        if isinstance(n, ast.If) and "__main__" in ast.dump(n.test):
            main = True
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
            for a in n.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    flags.append(a.value)
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if n.name.startswith("op_"): ops.append(n.name[3:])
            elif n.name.startswith("check_"): checks.append(n.name[6:])
    return {"flags": sorted(set(flags)), "ops": sorted(ops), "checks": sorted(checks), "main": main}

# walk completo (excl __pycache__)
todos = [p for p in sorted(TALLER.rglob("*.py")) if "__pycache__" not in str(p)]
por_dir = {}
for p in todos:
    d = p.parent.relative_to(TALLER).as_posix() or "."
    por_dir.setdefault(d, []).append(p)

# clasificar cada .py
mods = {}
for p in todos:
    rel = p.relative_to(TALLER).as_posix()
    zona = ZONAS.get(rel.split("/")[0], "otro")
    a = analizar(p)
    invocable = a["main"] or bool(a["flags"])
    mods[rel] = {"zona": zona, "flags": a["flags"], "ops": a["ops"], "checks": a["checks"],
                 "main": a["main"], "invocable": invocable}

# alcance gobernado-no-hijo-no-ejemplo (definicion de catalogo_tgd.py)
gobernado = {r: m for r, m in mods.items() if m["zona"] not in ("hijo", "ejemplo")}
invocables_gob = [r for r, m in gobernado.items() if m["invocable"]]

# ops de la puerta: solo tgd_amend.py + tgd_telemetry.py
def ops_de(f):
    return analizar(TALLER / f)["ops"]
ops_amend = ops_de("01_Motor_SSoT/tgd_amend.py")
ops_telemetry = ops_de("01_Motor_SSoT/tgd_telemetry.py")
ops_puerta = sorted(set(ops_amend) | set(ops_telemetry))

f0_02 = {
  "corrida": "primera",
  "alcance_declarado": {
      "denominador_arbol": "todo .py bajo taller\\ EXCEPTO __pycache__ (compilado). 08_Hijo y 09_Ejemplos ENTRAN al denominador del arbol pero NO al inventario de organos del motor.",
      "08_Hijo": "EXCLUIDO del inventario de organos: es una replica de taller anidada (53 .py con su propio 01_Motor_SSoT); cuenta en el denominador del arbol.",
      "09_Ejemplos": "EXCLUIDO del inventario de organos: ejemplos, no organos del harness; cuenta en el denominador.",
      "04_Evidencia_Correcciones": "EXCLUIDO del inventario de organos (1 .py de evidencia/correccion); cuenta en el denominador.",
      "__pycache__": "EXCLUIDO siempre (4 .pyc contados aparte como compilados).",
      "inventario_organos": "01_Motor_SSoT (44) + 06_Herramientas_Auditor (23 incl. kit_dominios 6) + 07_Mecanismos_Dominio (6) = 73 modulos",
  },
  "denominador_arbol": {"total_py": len(todos)},
  "por_directorio": {d: len(ps) for d, ps in sorted(por_dir.items())},
  "cifras_previas_explicadas": {
      "catalogo_tgd_74": "74 = .py EXCLUYENDO __pycache__ y EXCLUYENDO zona hijo+ejemplo (44+1 evidencia+23+6). Origen: herramientas_externas/catalogo_tgd.py lineas 38-42 (ZONAS + skip hijo/ejemplo).",
      "catalogo_tgd_55": "55 = invocables (main o add_argument) dentro de esos 74. Definicion catalogo lineas 20/32: invocable = __main__ or flags.",
      "informe2_60": "60 = ERRATA del informe 2 (conteo mal cerrado por el autor). NO corresponde a ninguna definicion.",
      "probe_tools_133": "133 = todo .py bajo taller EXCL __pycache__ (denominador del arbol).",
      "probe_tools_73": "73 = 44 motor + 23 auditor + 6 mecanismos (organos del harness; excluye 04_Evidencia 1 y excluye hijo/ejemplos).",
      "probe_tools_68": "68 = archivos .py con add_argument en TODO el arbol (incl. hijo/ejemplos/evidencia).",
  },
  "modulos_gobernados": len(gobernado),
  "invocables_gobernados": len(invocables_gob),
  "modulos_con_add_argument_todo_arbol": sum(1 for m in mods.values() if m["flags"]),
  "organos_harness": {"motor": sum(1 for m in mods.values() if m["zona"]=="motor"),
                       "herramienta": sum(1 for m in mods.values() if m["zona"]=="herramienta"),
                       "dominio": sum(1 for m in mods.values() if m["zona"]=="dominio"),
                       "evidencia": sum(1 for m in mods.values() if m["zona"]=="evidencia"),
                       "hijo": sum(1 for m in mods.values() if m["zona"]=="hijo"),
                       "ejemplo": sum(1 for m in mods.values() if m["zona"]=="ejemplo"),
                       "otro": sum(1 for m in mods.values() if m["zona"]=="otro")},
  "ops_puerta_ast": ops_puerta,
  "ops_amend": ops_amend,
  "ops_telemetry": ops_telemetry,
  "n_ops_puerta": len(ops_puerta),
}
(ESTADO/"F0_02_INVENTARIO.json").write_text(json.dumps(f0_02, ensure_ascii=False, indent=1), encoding="utf-8")

print("total_py:", len(todos))
print("por_directorio:", {d: len(ps) for d, ps in sorted(por_dir.items())})
print("modulos_gobernados (74-def):", len(gobernado))
print("invocables_gobernados (55-def):", len(invocables_gob))
print("con add_argument todo arbol:", sum(1 for m in mods.values() if m["flags"]))
print("organos:", f0_02["organos_harness"])
print("n_ops_puerta:", len(ops_puerta))
print("ops_puerta:", ops_puerta)

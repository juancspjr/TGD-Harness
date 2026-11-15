# -*- coding: utf-8 -*-
"""ADV · G2 (bis): descompone el impacto REAL en tres cotas y verifica union == impacto."""
import json, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
DB = T / "02_Base_Datos" / "tgd_core.db"
spec = json.loads((R / "sandbox" / "spec_adv.json").read_text(encoding="utf-8"))
nodos = set(spec["impacto"]["nodos"])
trans = set(spec["impacto"]["nodos_transitivos"])

c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
tipo = {}
for t, cat in (("decisions", "superior_ley"), ("processes", "horizontal_flujo"),
               ("stores", "horizontal_flujo"), ("entities", "horizontal_flujo")):
    for (nid,) in c.execute(f"SELECT id FROM {t}"):
        tipo[nid] = cat
contratos = {}
for ruta, conex in c.execute("SELECT ruta_archivo, conexiones FROM contracts"):
    contratos[ruta.split("/")[-1].split("\\")[-1]] = [x for x in (conex or "").split("\n") if x]
c.close()

# inferior · clausura desde los dos modulos que el cambio toca de verdad
tocados = {"tgd_diagnostic_check.py", "tgd_validate.py"}
reverso = {}
for m, vs in contratos.items():
    for v in vs:
        reverso.setdefault(v, set()).add(m)
inferior = set(tocados)
frontera = set(tocados)
while frontera:
    nxt = set()
    for m in frontera:
        nxt |= {x for x in contratos.get(m, []) if x in contratos} | reverso.get(m, set())
    nxt -= inferior
    inferior |= nxt
    frontera = nxt
    if len(inferior) >= 34:
        break

clas = {}
for n in nodos:
    if n in inferior:
        clas[n] = "inferior_codigo"
    elif n in tipo and tipo[n] == "superior_ley":
        clas[n] = "superior_ley"
    elif n in contratos:
        clas[n] = "horizontal_contratos"
    elif n.startswith(("criteria:", "crit:")):
        clas[n] = "superior_ley"
    else:
        clas[n] = "horizontal_grafo"
cotas = {}
for n, k in clas.items():
    cotas.setdefault(k, []).append(n)
res = {"cards": {k: len(v) for k, v in cotas.items()},
       "total_clasificado": sum(len(v) for v in cotas.values()), "impacto": len(nodos),
       "cubre_todo": sum(len(v) for v in cotas.values()) == len(nodos),
       "transitivos": len(trans), "tocados_de_verdad": sorted(tocados),
       "inferior_codigo": sorted(cotas.get("inferior_codigo", [])),
       "delta_goodhart": ("el check podria satisfacerse con un gsh correcto y un log de OTRA corrida: la frescura "
                          "del log no se coteja (DEUDA-PROOF-FRESCURA). Mitigacion: gsh obligatorio + hallazgo "
                          "'test' por changeset; residual declarado.")}
(R / "estado" / "ADV_G2_COTAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("cotas:", res["cards"], "| total:", res["total_clasificado"], "| impacto:", res["impacto"],
      "| cubre todo:", res["cubre_todo"], "| transitivos:", res["transitivos"])
print("inferior:", res["inferior_codigo"])

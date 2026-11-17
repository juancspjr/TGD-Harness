# -*- coding: utf-8 -*-
"""Cierre O10: gobernador (c) para O10A/O10B y verificacion del set estable."""
import hashlib, json, os
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
gov_p = E / "GOBERNADOR.json"
gov = json.loads(gov_p.read_text(encoding="utf-8"))
gov["fases"] = [f for f in gov["fases"] if f.get("fase") not in ("O10A-F10", "O10B-F9")]
gov["fases"].append({"fase": "O10A-F10", "changeset": 559, "resultado": "c",
                     "nota": "P23.12/P24.8 llegan a su asercion (impacto+proof; P24.8 mutacion "
                             "AST); bateria 88->90"})
gov["fases"].append({"fase": "O10B-F9", "changeset": 561, "resultado": "c",
                     "nota": "P24.9 llega a su asercion (impacto+proof); bateria 90->91"})
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
gov_p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")

man = json.loads((T / "02_Base_Datos" / "STATE_MANIFEST.json").read_text(encoding="utf-8"))
firm = man["anclajes"]["evidencia"]["archivos"]
VIVAS = ["tgd_logs_v6_fix", "tgd_logs_v7_5", "tgd_logs_v10", "preflight_rejected.jsonl",
         "microtest_scoreboard.json", "log_microtest_onboardeado.txt"]
EV = T / "04_Evidencia_Correcciones"
n = 0
dif = []
for raiz, _d, archivos in os.walk(EV):
    comp = os.path.relpath(raiz, EV).split(os.sep)
    if any(v in comp for v in VIVAS):
        continue
    for a in archivos:
        if a in VIVAS:
            continue
        n += 1
        rel = os.path.relpath(Path(raiz) / a, EV).replace(os.sep, "/")
        h = hashlib.sha256((Path(raiz) / a).read_bytes()).hexdigest()
        if firm.get(rel) != h:
            dif.append(rel)
print(json.dumps({"gobernador": {"sin_pago": sin, "dispara": gov["dispara"]},
                  "set_estable": n, "firmados": len(firm), "diferencias": dif[:5]},
                 ensure_ascii=False, indent=1))

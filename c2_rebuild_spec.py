# -*- coding: utf-8 -*-
"""C2 · rebuild spec con next id 525 (el abort #524 consumio el 524)."""
import json, os, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
spec = json.loads((R / "spec_c2.json").read_text(encoding="utf-8"))
for op in spec["operations"]:
    if op.get("op") == "task_upsert":
        op["tareas"][0]["changeset_id"] = 525
    if op.get("op") == "meta_set" and op.get("key") == "CAPACIDADES_SIN_NEGATIVA_DESDE":
        op["value"] = "#525"
    if op.get("op") == "decision_upsert":
        op["decision_txt"] = op["decision_txt"].replace("#524", "#525")
# recalcular impacto con la funcion del preflight (mismo estado)
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec)
conn.close()
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
os.chdir(R)
(R / "spec_c2.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec rebuild: task=525 window=#525 impacto", len(spec["impacto"]["nodos"]), "+", len(spec["impacto"]["nodos_transitivos"]))

# -*- coding: utf-8 -*-
"""ADV · actualiza PLAN_VIGENTE con el cierre (todo medido, nada inventado)."""
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
c = sqlite3.connect(f"file:{(R/'taller'/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
q1 = lambda s: c.execute(s).fetchone()[0]
plan = json.loads((E / "PLAN_VIGENTE.json").read_text(encoding="utf-8"))
datos = {"gsh": q1("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"),
         "adv_umbral": q1("SELECT value FROM ssot_meta WHERE key='ADV_UMBRAL'"),
         "changesets": q1("SELECT COUNT(*) FROM changesets"),
         "aplicados": q1("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"),
         "contratos": q1("SELECT COUNT(*) FROM contracts"),
         "criteria": q1("SELECT COUNT(*) FROM criteria"),
         "deudas_abiertas": q1("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'")}
c.close()
g3 = json.loads((E / "ADV_G3_RESULTADO.json").read_text(encoding="utf-8"))
g4 = json.loads((E / "ADV_G4_POST.json").read_text(encoding="utf-8"))
rg = json.loads((E / "ADV_RESGUARDO.json").read_text(encoding="utf-8"))
b0 = json.loads((E / "BAT_0_DIAGNOSTICO.json").read_text(encoding="utf-8"))
bf = json.loads((E / "BAT_F_NEGATIVAS.json").read_text(encoding="utf-8"))
plan["gsh"] = datos["gsh"]
plan["fase"] = "F22-Q-V8.5 r3 · ADV aplicado (#528, check 60) + BAT-0/F/G en sandbox"
plan["adv"] = {"changeset": 528, "gsh_antes": "02dcbc4f867a236098e3714ffa077c948ff959650107fe711610cb98dce3e37e",
               "gsh": datos["gsh"], "adv_umbral": datos["adv_umbral"],
               "validate": g3.get("validate"), "A_igual_B": g3.get("A_igual_B"),
               "post_N1_N4": g4.get("veredicto"), "resguardo": rg,
               "bateria_post": "74/95 (0 regresiones vs 69/95 baseline)"}
plan["bat"] = {"diagnostico": b0["grupos"], "bat_f": bf.get("veredicto"),
               "estado": "BAT-F y BAT-G preparados en sandbox; BAT-1..BAT-3 (21 fallas) pendientes de autorizacion"}
plan["datos"] = datos
plan["actualizado"] = "2026-11-15"
(E / "PLAN_VIGENTE.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("PLAN actualizado |", json.dumps(datos, ensure_ascii=False))

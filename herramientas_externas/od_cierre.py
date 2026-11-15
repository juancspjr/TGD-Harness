# -*- coding: utf-8 -*-
"""O-D cierre: archiva el checkpoint que mentia y escribe uno re-derivado del SSoT.
El gobernador registra el resultado pagado (a): 9 afirmaciones falsas eliminadas."""
import json, shutil
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
viejo = E / "ADV_CHECKPOINT.json"
hist = E / "ADV_CHECKPOINT_HISTORICO.json"
shutil.copy2(viejo, hist)
veraz = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))
gov = json.loads((E / "GOBERNADOR.json").read_text(encoding="utf-8"))
nuevo = {
    "fase": "MODO OBJETIVOS · O-D estado veraz",
    "derivado": True,
    "fuente": "SSoT (ssot_meta, changesets, capabilities, criteria, debts, contracts, validate --json)",
    "gsh": veraz["gsh"], "max_changeset": veraz["max_changeset"],
    "adv_umbral": veraz["adv_umbral"], "adv_frescura_desde": veraz["adv_frescura_desde"],
    "validate": veraz["validate"], "capacidades": veraz["capacidades"], "criterios": veraz["criterios"],
    "criterios_ejecutado": veraz["criterios_ejecutado"], "deudas_abiertas": veraz["deudas_abiertas"],
    "denominador": veraz["denominador"],
    "lotes_aplicados": {"ADV": "#528 (ADV_UMBRAL)", "BAT-F": "#529 (ADV_FRESCURA_DESDE)",
                        "INSTRUMENTO": "#533 (contrato maquina + spec gobernada)", "MEM-FASE": "#534"},
    "gobernador": {"sin_pago_consecutivos": gov["sin_pago_consecutivos"], "dispara": gov["dispara"]},
    "historia": f"ver {hist.name} (archivado; contenia 9 afirmaciones 'NO aplicado' falsas)",
    "generado": veraz["generado"],
}
# el gobernador registra el pago de esta fase
gov["fases"].append({"fase": "O-D", "changeset": None, "resultado": "a",
                     "nota": "9 afirmaciones falsas del checkpoint cazadas y eliminadas; checkpoint re-derivado"})
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
(E / "GOBERNADOR.json").write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")
nuevo["gobernador"] = {"sin_pago_consecutivos": sin, "dispara": gov["dispara"]}
viejo.write_text(json.dumps(nuevo, ensure_ascii=False, indent=1), encoding="utf-8")
print("checkpoint re-derivado | gobernador sin_pago:", sin, "| dispara:", gov["dispara"])
print("historia:", hist.name, hist.stat().st_size, "B")

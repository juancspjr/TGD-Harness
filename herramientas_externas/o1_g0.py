# -*- coding: utf-8 -*-
"""O1 · G0: las 21 fallas como 'preguntas que no llegan a su asercion'.
R4: expected_code (lo que la pregunta debe cazar) vs fired_code (lo que realmente paso)."""
import json, re
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
LOG = R / "taller" / "04_Evidencia_Correcciones" / "BATTERY_INSTR.log"
t = LOG.read_text(encoding="utf-8", errors="ignore").splitlines()
filas = []
for i, l in enumerate(t):
    if not l.startswith("[FALLA]"):
        continue
    cab = l[len("[FALLA]"):].strip()
    det = t[i + 1].strip() if i + 1 < len(t) and not t[i + 1].startswith("[") else ""
    d = det.lower()
    if "preflight_impacto_exigido" in d:
        fired, clase, resuelve = "PREFLIGHT_IMPACTO_EXIGIDO", "SETUP_ABORT", True
    elif "preflight_battery_exigida" in d:
        fired, clase, resuelve = "PREFLIGHT_BATTERY_EXIGIDA", "SETUP_ABORT", True
    elif "light_gate_obligatorio" in d or "preflight_gate_obligatorio" in d:
        fired, clase, resuelve = "PREFLIGHT_GATE_OBLIGATORIO", "SETUP_ABORT", True
    elif "veredicto: rojo" in d or "defecto(s) bloqueante" in d:
        fired, clase, resuelve = "VALIDATE_NO_VERDE", "ASERCION", "parcial"
    elif "cifra:" in d:
        fired, clase, resuelve = "PARSER_TOKEN_SIN_E", "PARSER", False
    elif "jev" in d:
        fired, clase, resuelve = "JEV_SIN_CONFIGURAR", "ASERCION", False
    else:
        fired, clase, resuelve = "?", "?", False
    filas.append({"test": cab.split(" · ")[0], "nombre": cab.split(" · ", 1)[-1][:70],
                  "fired_code": fired, "clase": clase, "helper_resuelve": resuelve,
                  "detalle": det[:220]})
from collections import Counter
c = Counter(f["clase"] for f in filas)
res = {"ventana": "log BATTERY_INSTR.log (74/95) escrito antes de #533; #533 solo activa --json",
       "total": len(filas), "clases": dict(c),
       "resueltas_por_helper": sum(1 for f in filas if f["helper_resuelve"] is True),
       "parciales": sum(1 for f in filas if f["helper_resuelve"] == "parcial"),
       "filas": filas}
(R / "estado" / "O1_G0_EXAMEN.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("total", res["total"], "| clases", dict(c), "| helper resuelve", res["resueltas_por_helper"], "| parciales", res["parciales"])
for f in filas:
    print(f"{f['test']:8s} {f['clase']:11s} fired={f['fired_code']:28s} helper={f['helper_resuelve']}")

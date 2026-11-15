# -*- coding: utf-8 -*-
"""BAT-0 · clasifica las 21 fallas por CAUSA (no por nombre) con evidencia medida."""
import json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
raw = json.loads((R / "estado" / "BAT_0_RAW.json").read_text(encoding="utf-8"))

# causa medida -> grupo
def clasifica(f):
    d = f["detalle"].lower()
    t = f["test"]
    if t == "P27.11":
        return "G-C", "JEV no operativo (capacidad C05 ROTA): el fail-open devuelve jev_sin_configurar"
    if "preflight_impacto_exigido" in d:
        return "G-A", "test obsoleto: construye specs sin bloque impacto (ADR-026/031, posterior al test)"
    if "preflight_battery_exigida" in d:
        return "G-A", "test obsoleto: declara modulos de motor sin battery_proof (ADR-051, posterior al test)"
    if "veredicto: rojo" in d or "defecto(s) bloqueante" in d or "(cifra:" in d:
        return "G-B", ("exige 'validate VERDE total' mientras PATTERN_SIN_FORMAS es deuda declarada viva; "
                       "verificar que los defectos extra sean efecto de PATTERN/anclas de la copia")
    if "jev" in d or "score" in d:
        return "G-C", "JEV no operativo (capacidad C05 ROTA): el fail-open devuelve jev_sin_configurar"
    return "G-D", "sin causa asignada: revisar (posible defecto real)"

filas = []
for f in raw:
    g, causa = clasifica(f)
    filas.append({**f, "grupo": g, "causa": causa,
                  "evidencia": f["detalle"][:300]})
grupos = {}
for f in filas:
    grupos.setdefault(f["grupo"], []).append(f["test"])
res = {"total": len(filas), "grupos": {k: {"n": len(v), "tests": v} for k, v in sorted(grupos.items())},
       "filas": filas,
       "nota_G_B": ("P24.6/P27.13 citan 2 y 3 defectos: hay que verificar que el 2.o/3.er ROJO sea efecto de "
                    "PATTERN (o de las anclas de la copia) y no un defecto real; si aparece un defecto real, "
                    "se reclasifica a G-D y NO se retira el test")}
(R / "estado" / "BAT_0_DIAGNOSTICO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("total:", res["total"])
for g, v in res["grupos"].items():
    print(f"{g}: {v['n']} → {', '.join(v['tests'])}")

# -*- coding: utf-8 -*-
"""P2 · R4 aplicada retroactivamente: expected_code vs fired_code en J1-J6 y N1-N4."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
p1 = json.loads((E / "BAT_JSON_P1.json").read_text(encoding="utf-8"))
adv = json.loads((E / "ADV_G4_POST.json").read_text(encoding="utf-8"))
j = json.loads((E / "BAT_JSON_NEGATIVAS.json").read_text(encoding="utf-8"))

filas = []
# J1 · positiva
filas.append({"negativa": "J1", "tipo": "positiva", "expected_code": "SIN_ERROR",
              "fired_code": "OK" if j["J1"].get("ok") else "FALLO", "armada": bool(j["J1"].get("ok"))})
# J2-a/b, J3, J5, J6 · v1 (sin codigos) y v2 (con codigos)
v1 = p1["fase_A_v1_sin_codigos"]; v2 = p1["fase_B_v2_con_codigos"]
for k in ("J2-a", "J2-b", "J3", "J5", "J6"):
    filas.append({"negativa": k, "tipo": "negativa", "expected_code": v1[k]["esperado"],
                  "fired_code_v1": v1[k]["fired"] or "(ninguno: ACEPTADO)",
                  "armada_v1": v1[k]["armada"], "fired_code_v2": v2[k]["fired"],
                  "armada_v2": v2[k]["armada"]})
# J4
filas.append({"negativa": "J4", "tipo": "negativa", "expected_code": "ERROR_ILEGIBLE",
              "fired_code": "ERROR_ILEGIBLE (DatabaseError en JSON, veredicto ROJO)",
              "armada": bool(j["J4"].get("ok"))})
# N1-N4
mapa = {"N1": ("ADV_DRIFT_SIN_DECLARACION", adv["N1"]["check60"][0] == "ROJO", adv["N1"]["check60"][1]),
        "N2": ("SIN_ERROR", adv["N2"]["check60"][0] == "VERDE", adv["N2"]["check60"][1]),
        "N3": ("ADV_PROOF_SIN_ESTADO", adv["N3"]["check60"][0] == "ROJO", adv["N3"]["check60"][1]),
        "N4": ("SIN_ERROR", adv["N4"]["check60"][0] == "VERDE", adv["N4"]["check60"][1])}
for k, (esperado, ok, det) in mapa.items():
    primero = ""
    if "ADV_DRIFT_SIN_DECLARACION" in det: primero = "ADV_DRIFT_SIN_DECLARACION"
    elif "ADV_PROOF_SIN_ESTADO" in det: primero = "ADV_PROOF_SIN_ESTADO"
    elif "ADV_PROOF_SIN_SHA" in det: primero = "ADV_PROOF_SIN_SHA"
    elif "ADV_PROOF_RANCIO" in det: primero = "ADV_PROOF_RANCIO"
    elif "ADV_PROOF_LOG_DISTINTO" in det: primero = "ADV_PROOF_LOG_DISTINTO"
    presente = esperado in det if esperado != "SIN_ERROR" else ok
    filas.append({"negativa": k, "tipo": "positiva" if esperado == "SIN_ERROR" else "negativa",
                  "expected_code": esperado, "fired_code": primero or ("VERDE" if ok else "?"),
                  "expected_presente": presente,
                  "armada": (ok if esperado == "SIN_ERROR" else (presente and primero == esperado))})

no_armadas = [f["negativa"] for f in filas if not f.get("armada", f.get("armada_v2"))]
res = {"R4": ("toda negativa declara expected_code; la evidencia registra fired_code; si difieren, NO esta armada "
              "aunque haya ROJO"),
       "filas": filas, "no_armadas": no_armadas,
       "hallazgo_N3": ("N3 disparo DRIFT primero y PROOF_SIN_ESTADO despues (co-disparo): el expected esta "
                       "presente pero no es el primario. Re-armar declarando impacto SIN mutar el modulo "
                       "(solo proof con gsh ajeno) para que el unico codigo sea PROOF_SIN_ESTADO."),
       "hallazgo_J": ("con v1 (sin codigos) ninguna negativa J es armable por identidad; con v2 las 5 lo son. "
                      "J6 ademas revela el hueco de VERDE sin denominador.")}
(E / "BAT_JSON_P2_R4.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for f in filas:
    print(f"{f['negativa']:5s} esperado={f['expected_code']:24s} fired={str(f.get('fired_code') or f.get('fired_code_v2')):34s} armada={f.get('armada', f.get('armada_v2'))}")
print("NO ARMADAS:", no_armadas)

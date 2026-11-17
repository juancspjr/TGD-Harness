# -*- coding: utf-8 -*-
"""Cierre del turno: gobernador con O11/O12/O1 y verificacion del set estable."""
import hashlib, json, os
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
gov_p = E / "GOBERNADOR.json"
gov = json.loads(gov_p.read_text(encoding="utf-8"))
gov["fases"] = [f for f in gov["fases"]
                if f.get("fase") not in ("O11-CANON", "O12-54", "O1-F8", "O1-F10",
                                         "O1-F11B", "O1-F11D")]
gov["fases"] += [
    {"fase": "O11-CANON", "changeset": 563, "resultado": "c",
     "nota": "C.canon en op_capability_retire; T3 vivo 0/pre 2; CRIT-011-1"},
    {"fase": "O12-54", "changeset": 565, "resultado": "c",
     "nota": "54 H9 sha256sum + H3 DELETE FROM; T3 vivo 0/pre 2; CRIT-069-5"},
    {"fase": "O1-F8", "changeset": 567, "resultado": "c",
     "nota": "P24.6 reporta rojos (NEW-02/PATTERN/SPEC-ANCLA/GATE-PLAN/ADV); H07 ADR-093"},
    {"fase": "O1-F10", "changeset": 569, "resultado": "a",
     "nota": "P24.7 reporta rojos; CRIT-012-1 cierra H07 ADR-093; 61/61"},
    {"fase": "O1-F11B", "changeset": 571, "resultado": "c",
     "nota": "P25.23 reporta los mismos 5 rojos; 61/61"},
    {"fase": "O1-F11D", "changeset": 573, "resultado": "c",
     "nota": "P27.13 reporta 5 + OBS-1; 61/61"},
]
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
gov_p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")

cp = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))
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
res = {"checkpoint": {"gsh": cp["gsh"], "max": cp["max_changeset"],
                      "criterios": cp["criterios"], "ejecutado": cp["criterios_ejecutado"],
                      "deudas": cp["deudas_abiertas"], "contratos": cp["contratos"],
                      "validate": cp["validate"],
                      "sha": hashlib.sha256((E / "CHECKPOINT_VERAZ.json").read_bytes()).hexdigest()},
       "manifest_sha": hashlib.sha256((T / "02_Base_Datos" / "STATE_MANIFEST.json").read_bytes()).hexdigest(),
       "set_estable": n, "firmados": len(firm), "diferencias": dif[:5],
       "gobernador": {"sin_pago": sin, "dispara": gov["dispara"],
                      "fases": len(gov["fases"])}}
(E / "FINAL_TURNO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

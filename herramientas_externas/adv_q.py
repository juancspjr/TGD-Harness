# -*- coding: utf-8 -*-
import hashlib, json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
S = R / "sandbox" / "ADV_fix"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
print("spec_adv.json      ", sha(R/"sandbox"/"spec_adv.json"), (R/"sandbox"/"spec_adv.json").stat().st_size)
for f in ("tgd_diagnostic_check.py", "tgd_validate.py"):
    print(f"{f:26s}", sha(S/"01_Motor_SSoT"/f), (S/"01_Motor_SSoT"/f).stat().st_size)
print("CRITERIOS_ADV.json ", sha(S/"02_Base_Datos"/"CRITERIOS_ADV.json"), (S/"02_Base_Datos"/"CRITERIOS_ADV.json").stat().st_size)
print("battery log        ", sha(S/"04_Evidencia_Correcciones"/"tgd_logs_v7_5"/"11_pruebas_activas_v7_5.log"))
n = json.loads((R/"estado"/"ADV_G1_NEGATIVAS.json").read_text(encoding="utf-8"))
for k in ("N1","N2","N3","N4"):
    print(k, n[k]["check60"][0], "|", (n[k].get("detalle") or "")[:150])
print("limpia", n["limpia"]["check60"])

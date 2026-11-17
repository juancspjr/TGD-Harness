# -*- coding: utf-8 -*-
"""V2 · O9 cita literal: severidad, H9 y H3 + salida del detector pre-#557."""
import json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
src = (R / "taller" / "01_Motor_SSoT" / "tgd_check_54.py").read_text(encoding="utf-8").splitlines()

def rango(a, b):
    return [{"n": i, "txt": src[i - 1]} for i in range(a, b + 1)]

ev = json.loads((R / "estado" / "O8_O9_O5_EVIDENCIA.json").read_text(encoding="utf-8"))
out = {
    "H9": rango(160, 167),
    "H3_toca": rango(196, 204),
    "severidad": rango(258, 260),
    "detector_pre_557": ev["O9"]["salida"],
    "lectura": "H3/H9 estan en la lista de BLOQUEANTES (258-260). La salida dice "
               "0 bloqueantes y 88 avisos H7/H8/H10; H3/H9 no estan en H7/H8/H10. "
               "Por tanto el detector NO LOS ENCUENTRA (no es un problema de severidad).",
}
(R / "estado" / "V2_O9_LITERAL.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                encoding="utf-8")
for k in ("H9", "H3_toca", "severidad"):
    print("==", k)
    for l in out[k]:
        print(f"{l['n']}: {l['txt']}")
print("DETECTOR:", out["detector_pre_557"])

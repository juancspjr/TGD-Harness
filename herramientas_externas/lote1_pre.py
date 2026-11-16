# -*- coding: utf-8 -*-
"""Pre-LOTE-1: estado derivado + P29-P32 con su clase y evidencia citada de V01."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
v01 = json.loads((E / "V01_BATERIA_BASELINE.json").read_text(encoding="utf-8"))
print("V01 veredicto:", v01.get("veredicto"))
print("claves clasificacion:", list(v01.get("clasificacion_25_del_lote", {})))
fam = v01.get("clasificacion_25_del_lote", {}).get("familia_p29_p32_artefacto")
print("familia P29-P32:", json.dumps(fam, ensure_ascii=False)[:600])
print("log baseline sha:", v01.get("baseline", {}).get("log_sha256", "")[:16],
      "| log lote sha:", v01.get("lote", {}).get("log_sha256", "")[:16])
# los 4 fallan en copia y no en vivo: clase
clase = {
    "P29": {"clase": "D3 artefacto de copia (no defecto del motor)",
            "evidencia": "V01 clasificacion_25_del_lote.familia_p29_p32_artefacto + BATTERY_INSTR.log (vivo, P29 CONFORME)"},
    "P30": {"clase": "D3 artefacto de copia", "evidencia": "idem"},
    "P31": {"clase": "D3 artefacto de copia", "evidencia": "idem"},
    "P32": {"clase": "D3 artefacto de copia", "evidencia": "idem"},
}
print(json.dumps({"P29-P32": clase, "familia_citada": fam is not None}, ensure_ascii=False, indent=1))
(E / "LOTE1_P29_P32.json").write_text(json.dumps({"familia_v01": fam, "clases": clase},
                                                 ensure_ascii=False, indent=1), encoding="utf-8")

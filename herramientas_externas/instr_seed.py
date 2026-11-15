# -*- coding: utf-8 -*-
"""Seed de criterios: agrega CRIT-077-1 y CRIT-078-1 (EJECUTADO) al archivo del sandbox."""
import hashlib, json
from pathlib import Path
p = Path(r"C:\Users\juancarlos\TGD\sandbox\JSON2\02_Base_Datos\CRITERIOS_ADV.json")
d = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"criterios_estado": {}}
d["criterios_estado"].update({"CRIT-075-1": ["EJECUTADO", "N1 (ADV_G1)"],
                              "CRIT-076-1": ["EJECUTADO", "F2/F3/F4 + UTC naive (BAT_F)"],
                              "CRIT-077-1": ["EJECUTADO", "J1-J6 (JSON2_NEGATIVAS)"],
                              "CRIT-078-1": ["EJECUTADO", "M1-M3 (MEMFASE_NEGATIVAS)"]})
d["nota"] = "ADV + BAT-F + INSTRUMENTO: criterios con negativa ejecutada"
raw = json.dumps(d, ensure_ascii=False, indent=1).encode("utf-8")
p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16], "| criterios:", list(d["criterios_estado"]))

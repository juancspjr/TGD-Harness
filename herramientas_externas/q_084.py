# -*- coding: utf-8 -*-
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
print("CRIT-084-1:", x.execute("SELECT code, decision_id, contraejemplo_estado, contraejemplo_fuente FROM criteria WHERE code='CRIT-084-1'").fetchall())
print("seed keys:", list(json.loads((T / "02_Base_Datos" / "CRITERIOS_ADV.json").read_text(encoding="utf-8"))["criterios_estado"]))
x.close()

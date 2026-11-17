# -*- coding: utf-8 -*-
import json
from pathlib import Path

E = Path(r"C:\Users\juancarlos\TGD\estado")
p = E / "GOBERNADOR.json"
gov = json.loads(p.read_text(encoding="utf-8"))
gov["fases"] = [f for f in gov["fases"] if f.get("fase") != "OBS-A"]
gov["fases"].append({"fase": "OBS-A", "changeset": 575, "resultado": "c",
                     "nota": "OBS-1 sha real del entregable en f11d; P27.13 rojos 5 sin "
                             "OBS-1; CRIT-013-1"})
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")
print("OBS-A phase; fases:", len(gov["fases"]), "sin_pago:", sin)

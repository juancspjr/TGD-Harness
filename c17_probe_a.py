# -*- coding: utf-8 -*-
"""C1.7 · calibra el grupo A (negativa ya escrita en el cotejo)."""
import json, re
from pathlib import Path

E = Path(r"C:\Users\juancarlos\TGD\estado")
d = json.loads((E / "C1_6_FORMAS.json").read_text(encoding="utf-8"))
crits = d["criterios"]
MARK = re.compile(r"ROJO|ABORTA|ABORT|NEGATIVA|CAZADA|P2\d\.\d|AT-\d|BATER[IÍ]A|TEST|DETECTA|FALLA|RECHAZA", re.I)
n = 0
for x in crits:
    t = (x["cotejo"] or "") + " " + (x["criterion"] or "")
    if MARK.search(t):
        n += 1
        if n <= 25:
            m = MARK.search(t)
            seg = t[max(0, m.start()-80):m.start()+120].replace("\n", " ")
            print(f"{x['code']:28s} [{x['forma_propuesta']:22s}] ...{seg}")
print("total con marca:", n, "/", len(crits))

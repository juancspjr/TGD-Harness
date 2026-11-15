# -*- coding: utf-8 -*-
import json
from pathlib import Path
d = json.loads(Path(r"C:\Users\juancarlos\TGD\estado\C2_G3_EVIDENCIA\C2_SHA256_TRASPASO.json").read_text(encoding="utf-8"))
for r in d:
    print(r["sha256"], " ", r["bytes"], " ", r["archivo"])
print("resguardo:", json.loads(Path(r"C:\Users\juancarlos\TGD\estado\C2_RESGUARDO.json").read_text(encoding="utf-8")))
a = json.loads(Path(r"C:\Users\juancarlos\TGD\estado\C2_BATERIA_A1A10.json").read_text(encoding="utf-8"))
print("A1A10:", a["armados"], "/", a["total"], "no_armables:", a["no_armables"])

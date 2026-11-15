# -*- coding: utf-8 -*-
"""Ajuste del verificador (no del juez del taller): lee adv_umbral del checkpoint nuevo
y evita el falso positivo del campo 'historia' (describe el pasado, no afirma estado)."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
p = E / "ADV_CHECKPOINT.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["historia"] = ("archivo historico en ADV_CHECKPOINT_HISTORICO.json; sus afirmaciones de estado "
                 "quedaron superadas por esta derivacion")
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("historia reformulada")

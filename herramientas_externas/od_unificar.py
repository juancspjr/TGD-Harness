# -*- coding: utf-8 -*-
"""Un solo generador: od_estado escribe CHECKPOINT_VERAZ.json Y ADV_CHECKPOINT.json
(el checkpoint deja de tener vida propia: se deriva del SSoT)."""
from pathlib import Path
p = Path(r"C:\Users\juancarlos\TGD\herramientas_externas\od_estado.py")
s = p.read_text(encoding="utf-8")
old = '(E / "CHECKPOINT_VERAZ.json").write_text(json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")'
new = ('(E / "CHECKPOINT_VERAZ.json").write_text(json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")\n'
       '(E / "ADV_CHECKPOINT.json").write_text(json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")')
if old not in s:
    raise SystemExit("ABORT: no se encontro la escritura del checkpoint")
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("od_estado escribe ambos checkpoints")

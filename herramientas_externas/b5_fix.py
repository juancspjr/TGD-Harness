# -*- coding: utf-8 -*-
"""Fix B5: definir _ids_en_codigo en el mismo scope (antes del uso)."""
from pathlib import Path
P = Path(r"C:\Users\juancarlos\TGD\sandbox\B5\01_Motor_SSoT\tgd_evolve.py")
s = P.read_text(encoding="utf-8")
old = "                        # uso de decisiones como VALOR de dominio.\n                        if m.group(0) not in _ids_en_codigo:"
new = ("                        # uso de decisiones como VALOR de dominio.\n"
       "                        _ids_en_codigo = {i for i, _l in _rastros_en_codigo(texto)}\n"
       "                        if m.group(0) not in _ids_en_codigo:")
assert old in s
P.write_text(s.replace(old, new, 1), encoding="utf-8")
print("definido en scope:", "_ids_en_codigo = {" in s)

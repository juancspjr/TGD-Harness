# -*- coding: utf-8 -*-
"""Ajuste del verificador: lee adv_umbral del checkpoint nuevo (evita falso ESTADO_FALSO)."""
from pathlib import Path
p = Path(r"C:\Users\juancarlos\TGD\herramientas_externas\od_estado.py")
s = p.read_text(encoding="utf-8")
old = 'if (ult.get("ADV_UMBRAL") is None) and real["adv_umbral"]:'
new = 'if (ult.get("adv_umbral") or ult.get("ADV_UMBRAL")) is None and real["adv_umbral"]:'
if old in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("verificador ajustado")
else:
    print("ya ajustado o no encontrado")

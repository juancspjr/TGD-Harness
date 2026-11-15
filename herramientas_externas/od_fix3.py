# -*- coding: utf-8 -*-
"""El checkpoint nuevo no tiene 'ultimo': el verificador debe leer la raiz."""
from pathlib import Path
p = Path(r"C:\Users\juancarlos\TGD\herramientas_externas\od_estado.py")
s = p.read_text(encoding="utf-8")
old = 'ult = viejo.get("ultimo") or {}'
new = 'ult = viejo.get("ultimo") or viejo'
if old in s:
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print("ult corregido")
else:
    print("no encontrado")

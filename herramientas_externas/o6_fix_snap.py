# -*- coding: utf-8 -*-
"""O6/D5 · snapshot del broker con claves POSIX (el test y los consumidores usan /).
La aserción no cambia: el snapshot sigue guardando el sha256 exacto por archivo."""
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O6\01_Motor_SSoT\tgd_broker.py")
s = p.read_text(encoding="utf-8")
old = "            rel = os.path.relpath(ruta, copia)"
new = '            rel = os.path.relpath(ruta, copia).replace(os.sep, "/")'
assert s.count(old) == 1, s.count(old)
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("broker snapshot POSIX")

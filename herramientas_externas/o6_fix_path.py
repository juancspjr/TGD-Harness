# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O6\01_Motor_SSoT\tgd_telemetry.py")
s = p.read_text(encoding="utf-8")
old = "        clave = _os.path.relpath(ruta, _os.path.dirname(_S.C.DB_PATH))"
new = ('        clave = _os.path.relpath(ruta, _os.path.dirname(_S.C.DB_PATH))'
       '.replace(_os.sep, "/")')
print("ocurrencias:", s.count(old))
if s.count(old) == 1:
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print("normalizado")

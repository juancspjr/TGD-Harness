# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"C:\Users\juancarlos\TGD\sandbox\DET\01_Motor_SSoT\tgd_battery.py")
s = p.read_text(encoding="utf-8")
old = '    o = os.path.join(origen, "02_Base_Datos", "tgd_core.db")'
new = '    import sqlite3\n    o = os.path.join(origen, "02_Base_Datos", "tgd_core.db")'
if "    import sqlite3\n    o = os.path.join(origen" in s:
    print("ya estaba")
else:
    assert old in s
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print("import local anadido")

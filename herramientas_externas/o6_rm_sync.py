# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O6\01_Motor_SSoT\tgd_battery_f11c.py")
s = p.read_text(encoding="utf-8")
old = '"contract_sync": True}'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, "}", 1)
p.write_text(s, encoding="utf-8")
print("contract_sync de absorcion retirado")

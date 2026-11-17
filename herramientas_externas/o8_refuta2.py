# -*- coding: utf-8 -*-
import re
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O6\01_Motor_SSoT\tgd_battery_f11c.py")
s = p.read_text(encoding="utf-8")
pat = re.compile(r'("composicion": json\.dumps\(contrato, ensure_ascii=False\)\}\],\s*\n\s*)\}')
s2, n = pat.subn(r'\1"contract_sync": True}', s, count=1)
print("matches:", n)
assert n == 1
p.write_text(s2, encoding="utf-8")
print("contract_sync:True restaurado")

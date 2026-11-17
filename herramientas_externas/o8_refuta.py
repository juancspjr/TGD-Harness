# -*- coding: utf-8 -*-
"""Refutación de O8: ¿contract_sync borra el contrato del tool, o era el relpath de Windows?
Restaura contract_sync:True en la spec de absorción del sandbox y corre P26.1."""
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O6\01_Motor_SSoT\tgd_battery_f11c.py")
s = p.read_text(encoding="utf-8")
old = 'json.dumps(contrato, ensure_ascii=False)}]}'
new = 'json.dumps(contrato, ensure_ascii=False)}], "contract_sync": True}'
assert s.count(old) == 1, s.count(old)
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("contract_sync:True restaurado en el sandbox")

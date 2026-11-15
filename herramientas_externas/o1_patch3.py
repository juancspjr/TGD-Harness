# -*- coding: utf-8 -*-
"""Adaptacion 2: el sync de P24.8 declara prueba (el preflight la exige si hay modulos)."""
from pathlib import Path
F = Path(r"C:\Users\juancarlos\TGD\sandbox\BAT1_F10\01_Motor_SSoT\tgd_battery_f10.py")
t = F.read_text(encoding="utf-8")
old = "id_tarea='P248-SYNC', contract_sync=True)\\n"
new = ("id_tarea='P248-SYNC', contract_sync=True, "
       "prueba={'log': 'BATTERY_INSTR.log', 'bateria': 'P24.8'})\\n")
if old not in t:
    raise SystemExit("ABORT: no se encontro la llamada")
F.write_text(t.replace(old, new, 1), encoding="utf-8")
print("prueba declarada:", "prueba={'log': 'BATTERY_INSTR.log'" in t)

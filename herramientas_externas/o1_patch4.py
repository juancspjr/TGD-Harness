# -*- coding: utf-8 -*-
"""Hallazgo: P24.8 muta con un COMENTARIO (invisible al AST desde ADR-066) → el manifiesto
firma con razon. Se corrige el fixture (no la asercion): mutacion que cambia el AST."""
from pathlib import Path
F = Path(r"C:\Users\juancarlos\TGD\sandbox\BAT1_F10\01_Motor_SSoT\tgd_battery_f10.py")
t = F.read_text(encoding="utf-8")
old = 'f.write("\\n# mutacion clandestina P24.8 (sin contract_sync)\\n")'
new = 'f.write("\\n_P248_MUTACION_CLANDESTINA = 1\\n")'
if old not in t:
    raise SystemExit("ABORT: no se encontro la mutacion")
F.write_text(t.replace(old, new, 1), encoding="utf-8")
print("mutacion AST:", "_P248_MUTACION_CLANDESTINA" in t)

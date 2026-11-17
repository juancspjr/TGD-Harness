# -*- coding: utf-8 -*-
"""O10/P24.8: la mutación debe cambiar el AST (el hash de contrato es AST, ADR-066);
un comentario no es drift. La aserción (el manifiesto rehúsa) no cambia."""
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O10\01_Motor_SSoT\tgd_battery_f10.py")
s = p.read_text(encoding="utf-8")
old = '            f.write("\\n# mutacion clandestina P24.8 (sin contract_sync)\\n")'
new = ('            f.write("\\n\\ndef _p248_mutacion_clandestina():\\n    return 1\\n")')
assert s.count(old) == 1, s.count(old)
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("P24.8 mutacion AST")

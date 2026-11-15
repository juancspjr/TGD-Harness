# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"C:\Users\juancarlos\TGD\sandbox\JSON2\01_Motor_SSoT\tgd_memory.py")
s = p.read_text(encoding="utf-8").splitlines()
for n, l in enumerate(s, 1):
    if "confirmar_consulta" in l or "add_argument" in l and "fase" in l:
        print(n, l[:140])

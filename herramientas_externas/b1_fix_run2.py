# -*- coding: utf-8 -*-
"""Adaptacion: el meta trae '#319' -> lstrip antes de int."""
from pathlib import Path
D = Path(r"C:\Users\juancarlos\TGD\sandbox\B1_FIX")
A = D / "01_Motor_SSoT" / "tgd_pattern_arbiter.py"
s = A.read_text(encoding="utf-8")
old = 'int(_fd[0]) if _fd and str(_fd[0]).lstrip("#").isdigit() else umbral'
new = 'int(str(_fd[0]).lstrip("#")) if _fd and str(_fd[0]).lstrip("#").isdigit() else umbral'
assert old in s
A.write_text(s.replace(old, new, 1), encoding="utf-8")
print("corregido")

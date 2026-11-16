# -*- coding: utf-8 -*-
"""Diff 75 vs 71 sobre el MISMO estado (#547): la bateria sigue siendo no determinista?"""
import re
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller" / "04_Evidencia_Correcciones"
def f(p):
    t = Path(p).read_text(encoding="utf-8", errors="ignore")
    return set(re.findall(r"^\[FALLA\] (P\d+(?:\.\d+)?)", t, re.M)), t
a, ta = f(T / "BATTERY_DET.log")
b, tb = f(T / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log")
print("75-run:", len(a), "| 71-run:", len(b))
print("nuevas en 71:", sorted(b - a))
print("corregidas en 71:", sorted(a - b))
for pid in sorted(b - a):
    i = tb.find("[FALLA] " + pid)
    print(pid, "->", tb[i:i + 240].replace("\n", " | ")[:240])

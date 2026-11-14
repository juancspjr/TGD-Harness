# -*- coding: utf-8 -*-
"""P01 · llamar la funcion REAL _hash_evidencia_estable() en la copia y diff vs manifiesto."""
import sys, json, os
from pathlib import Path

COPY = Path(r"C:\Users\juancarlos\TGD\sandbox\P01")
sys.path.insert(0, str(COPY / "01_Motor_SSoT"))
import tgd_checks_v2 as chk
h = chk._hash_evidencia_estable()
man = json.loads((COPY/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
firm = man["anclajes"]["evidencia"]["archivos"]
print("calculado:", len(h), "| firmado:", len(firm))
print("iguales:", h == firm)
solo_h = sorted(set(h) - set(firm)); solo_f = sorted(set(firm) - set(h))
dif = sorted(k for k in set(h) & set(firm) if h[k] != firm[k])
print("solo calculado:", solo_h[:10])
print("solo firmado:", solo_f[:10])
print("sha distinto:", [(k, firm[k][:10], h[k][:10]) for k in dif[:10]])

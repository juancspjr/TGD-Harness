# -*- coding: utf-8 -*-
import sys, os
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
def hashes(root):
    sys.path.insert(0, str(root / "01_Motor_SSoT"))
    for m in ("tgd_checks_v2", "tgd_common"):
        sys.modules.pop(m, None)
    import tgd_common as C
    import tgd_checks_v2 as V
    C.DB_PATH = str(root / "02_Base_Datos" / "tgd_core.db")
    return V._hash_evidencia_estable()
a = hashes(T)
b = hashes(T.parent / "sandbox" / "BATERIA_A1_A10")
print("taller:", len(a), "| copia:", len(b))
solo_a = sorted(set(a) - set(b)); solo_b = sorted(set(b) - set(a))
dif = sorted(k for k in set(a) & set(b) if a[k] != b[k])
print("solo taller:", solo_a[:10])
print("solo copia :", solo_b[:10])
print("distintos  :", dif[:10])

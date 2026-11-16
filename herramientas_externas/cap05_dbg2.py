# -*- coding: utf-8 -*-
"""Debug 2: que funcion corre y por que no dispara."""
import inspect, json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_capability_check as K
print("archivo:", K.__file__)
src = inspect.getsource(K.check_cap_05)
print("tiene ANTI-AMNISTIA:", "ANTI-AMNISTIA" in src, "| tiene aplicados:", "aplicados" in src)
print(src[:400])

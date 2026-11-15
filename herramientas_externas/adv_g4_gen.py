# -*- coding: utf-8 -*-
"""ADV · G4: re-corre N1-N4 sobre el estado APLICADO (copia del taller vivo)."""
import re
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
src = (R / "herramientas_externas" / "adv_g1_negativas.py").read_text(encoding="utf-8")
src = src.replace('BASE = R / "sandbox" / "ADV_fix"', 'BASE = R / "taller"')
src = src.replace('D = R / "sandbox" / f"ADV_{nombre}"', 'D = R / "sandbox" / f"ADV_POST_{nombre}"')
src = src.replace('R / "estado" / "ADV_G1_NEGATIVAS.json"', 'R / "estado" / "ADV_G4_POST.json"')
(R / "herramientas_externas" / "adv_g4_post.py").write_text(src, encoding="utf-8")
print("adv_g4_post.py generado")

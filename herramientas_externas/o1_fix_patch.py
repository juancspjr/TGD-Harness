# -*- coding: utf-8 -*-
"""Corrige o1_patch.py: filtro por modulo y --json como elemento de la lista
(no dentro de os.path.join)."""
import re
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\herramientas_externas\o1_patch.py")
s = p.read_text(encoding="utf-8")
if "SOLO =" not in s:
    s = s.replace('APPLY = "--apply" in sys.argv[2:]',
                  'APPLY = "--apply" in sys.argv[2:]\n'
                  'SOLO = next((a for a in sys.argv[2:] if not a.startswith("--")), None)', 1)
if "if SOLO and SOLO not in nombre" not in s:
    s = s.replace("for nombre, p in PATCHES.items():",
                  "for nombre, p in PATCHES.items():\n"
                  "    if SOLO and SOLO not in nombre:\n        continue", 1)
s = s.replace('\'"tgd_validate.py", "--json"],\'', '\'"tgd_validate.py"), "--json"],\'')
p.write_text(s, encoding="utf-8")
print("o1_patch corregido")

# -*- coding: utf-8 -*-
"""C2 fix: op_criteria_insert con columnas nombradas (v12 agrega 2 columnas)."""
import shutil
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
P = R / "sandbox" / "C2_lote"
T = R / "taller"
rel = "01_Motor_SSoT/tgd_amend.py"
p = P / rel
s = p.read_text(encoding="utf-8")
old = '''        cur.execute("INSERT INTO criteria VALUES (?,?,?,?,?)",
                    (c["code"], c["decision_id"], c["criterion"], c["severity"], c["cotejo"]))'''
new = '''        cur.execute("INSERT INTO criteria (code, decision_id, criterion, severity, cotejo) "
                    "VALUES (?,?,?,?,?)",
                    (c["code"], c["decision_id"], c["criterion"], c["severity"], c["cotejo"]))'''
assert old in s, "bloque op_criteria_insert no encontrado"
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("op_criteria_insert corregido en sandbox")
shutil.copy2(p, T / rel)
print("retransferido tgd_amend.py")

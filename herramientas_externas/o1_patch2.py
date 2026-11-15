# -*- coding: utf-8 -*-
"""Parche adaptativo: el helper debe poseer contract_sync ANTES de calcular impacto."""
from pathlib import Path
D = Path(r"C:\Users\juancarlos\TGD\sandbox\BAT1_F10")
H = D / "01_Motor_SSoT" / "tgd_spec_gob.py"
s = H.read_text(encoding="utf-8")
s = s.replace(
    "def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None):",
    "def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None, "
    "contract_sync=False):")
s = s.replace(
    '    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops}',
    '    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops}\n'
    '    if contract_sync:\n        spec["contract_sync"] = True')
H.write_text(s, encoding="utf-8")
F = D / "01_Motor_SSoT" / "tgd_battery_f10.py"
t = F.read_text(encoding="utf-8")
t = t.replace("id_tarea='P248-SYNC')\\n", "id_tarea='P248-SYNC', contract_sync=True)\\n")
t = t.replace("            \"spec['contract_sync'] = True\\n\"\n", "")
F.write_text(t, encoding="utf-8")
print("helper contract_sync:", "contract_sync=False" in s)
print("test usa contract_sync=True:", "contract_sync=True" in t)
print("linea suelta eliminada:", "spec['contract_sync']" not in t)

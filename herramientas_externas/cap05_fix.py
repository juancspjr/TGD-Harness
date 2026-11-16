# -*- coding: utf-8 -*-
"""H-C REFUTADA · causa real: ejecutar la consulta interna sobre el MISMO cursor
abandona la iteracion externa (el bucle evalua solo el primer criterio).
Fix: materializar con fetchall antes de iterar."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
P = D / "01_Motor_SSoT" / "tgd_capability_check.py"
s = P.read_text(encoding="utf-8")
a = 'for (sj,) in cur.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id <= ?", (desde,)):'
b = 'for (sj,) in cur.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id <= ?", (desde,)).fetchall():'
c = 'for cid, sj in cur.execute("SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)):'
d = 'for cid, sj in cur.execute("SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)).fetchall():'
assert a in s and c in s
P.write_text(s.replace(a, b, 1).replace(c, d, 1), encoding="utf-8")
print("fetchall aplicado en ambos bucles")

# -*- coding: utf-8 -*-
"""O-A'' · la unidad: claves literales del spec de #177 vs canonical_shape literal de la forma
vs extraer_forma(op_type). Mismo tipo de objeto o no."""
import json, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "PAT_SEED"
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
# unidad historica
row = x.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=177").fetchone()
unit = json.loads(row[0]) if row else {}
print("UNIDAD #177 claves:", sorted(unit.keys()))
print("UNIDAD #177 literal:", json.dumps(unit, ensure_ascii=False)[:300])
print()
for pid, otype, shape, h in x.execute(
        "SELECT patron_id, operation_type, canonical_shape, substr(hash_codigo,1,12) "
        "FROM system_patterns WHERE patron_id LIKE 'PAT-FORM%'"):
    sh = json.loads(shape) if shape else {}
    print(f"FORMA {pid}: operation_type={otype} hash={h}")
    print("   canonical_shape LITERAL:", json.dumps(sh, ensure_ascii=False)[:260])
x.close()

sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_pattern_arbiter as A
print("\nextraer_forma('spec') =", json.dumps(A.extraer_forma("spec"), ensure_ascii=False)[:260])
print("modulo_de_op('spec') =", Path(A.modulo_de_op("spec")).name)

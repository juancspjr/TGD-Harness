# -*- coding: utf-8 -*-
"""O-A' · derivacion medida: extraer_forma/campos_leidos sobre UNA op, y censo real."""
import hashlib, json, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "PAT_MED"  # copia desechable (nunca el vivo como referencia de ataque)
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_pattern_arbiter as A

x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
prop = x.execute("SELECT COUNT(*) FROM pattern_proposals").fetchone()[0]
censo = x.execute("SELECT pattern_type, COUNT(*), SUM(operation_type IS NULL) FROM system_patterns GROUP BY 1").fetchall()
x.close()

op = "meta_set"
forma = A.extraer_forma(op)
leidos = sorted(A.campos_leidos(op))
mod = A.modulo_de_op(op)
sha = hashlib.sha256(json.dumps(forma, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
print("pattern_proposals:", prop)
print("censo (tipo, total, con operation_type NULL):", censo)
print("op:", op, "| modulo:", Path(mod).name)
print("forma requeridos:", forma["requeridos"])
print("forma opcionales:", forma["opcionales"])
print("subcampos:", list(forma["subcampos"])[:6])
print("campos_leidos:", leidos)
print("sha forma:", sha[:16])
res = {"pattern_proposals": prop, "censo": censo, "op": op, "modulo": Path(mod).name,
       "forma": forma, "campos_leidos": leidos, "sha_forma": sha}
(R / "estado" / "OA2_DERIVACION.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

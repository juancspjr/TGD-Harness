# -*- coding: utf-8 -*-
"""CS2 · negativa estructural del PATTERN condicional (dos lados), en sandbox, por su juez.
Lado ROJO: op que lee un campo que el codigo no lee -> no_leidos -> PATTERN_STRUCTURAL_DIVERGENCE.
Lado VERDE: op conforme -> sin hallazgos."""
import json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "PAT_NEG"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
code = r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_pattern_arbiter as A
# el juez compara una op contra la forma de su operation_type
malo = {"op": "meta_set", "key": "X", "value": "1", "campo_fantasma": True}
bueno = {"op": "meta_set", "key": "X", "value": "1"}
forma = A.extraer_forma("meta_set")
nl_m, dv_m, fa_m = A._comparar(malo, "meta_set", forma)
nl_b, dv_b, fa_b = A._comparar(bueno, "meta_set", forma)
print(json.dumps({"malo": {"no_leidos": nl_m, "divergentes": dv_m, "faltan": fa_m},
                  "bueno": {"no_leidos": nl_b, "divergentes": dv_b, "faltan": fa_b},
                  "rojo": bool(nl_m) and "campo_fantasma" in nl_m,
                  "verde": not nl_b and not dv_b and not fa_b}, ensure_ascii=False))
'''
(D / "_neg.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_neg.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=600)
print(r.stdout.strip()[:400], r.stderr[-200:])
d = json.loads(r.stdout.strip().splitlines()[-1])
res = {"lado_rojo": {"expected": "PATTERN_STRUCTURAL_DIVERGENCE", "fired": d["malo"]["no_leidos"],
                     "armado": d["rojo"]},
       "lado_verde": {"expected": "SIN_ERROR", "fired": "sin no_leidos/divergentes/faltan",
                      "armado": d["verde"]},
       "sandbox": "sandbox/PAT_NEG (copia desechable; sin changeset vivo)"}
res["veredicto"] = res["lado_rojo"]["armado"] and res["lado_verde"]["armado"]
(R / "estado" / "PAT_NEG_LADOS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

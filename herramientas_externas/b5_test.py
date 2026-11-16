# -*- coding: utf-8 -*-
"""CS1/B5 · dos lados del detector + las 8 citas intactas."""
import hashlib, json, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B5"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import importlib.util
spec = importlib.util.spec_from_file_location("ev", str(D / "01_Motor_SSoT" / "tgd_evolve.py"))
ev = importlib.util.module_from_spec(spec)
# el modulo importa tgd_common al cargar: se ejecuta con cwd del sandbox
import os
os.chdir(D)
spec.loader.exec_module(ev)
os.chdir(R)

t54 = (D / "01_Motor_SSoT" / "tgd_check_54.py").read_text(encoding="utf-8")
citas = ev._rastros_en_codigo(t54)
valor = ev._rastros_en_codigo('X = "ADR-069"\nY = {"ref": "PDR-005"}\n')
doc = ev._rastros_en_codigo('"""Autoriza: ADR-069 (ley)."""\nX = 1\n')
coment = ev._rastros_en_codigo("# cita ADR-069\nY = 1\n")
res = {"cita_legitima_tgd_check_54": {"hits": citas, "pasa": len(citas) == 0},
       "valor_constante": {"hits": valor, "rojo": len(valor) == 2},
       "docstring": {"hits": doc, "pasa": len(doc) == 0},
       "comentario": {"hits": coment, "pasa": len(coment) == 0}}
print(json.dumps(res, ensure_ascii=False, indent=1))
# las 8 citas: sha por archivo vs GIT (no se tocaron)
import subprocess
archivos = ["tgd_check_54.py", "tgd_diagnostic_check.py", "tgd_validate.py"]
for a in archivos:
    vivo = hashlib.sha256((R / "taller" / "01_Motor_SSoT" / a).read_bytes()).hexdigest()
    git = subprocess.run(["git", "show", f"HEAD:taller/01_Motor_SSoT/{a}"], cwd=str(R),
                         capture_output=True).stdout
    print(a, "| vivo==GIT:", vivo == hashlib.sha256(git).hexdigest(), vivo[:12])
json.dump(res, open(R / "estado" / "B5_LADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
assert res["cita_legitima_tgd_check_54"]["pasa"] and res["valor_constante"]["rojo"] \
    and res["docstring"]["pasa"] and res["comentario"]["pasa"], "dos lados NO armados"
print("DOS LADOS ARMADOS")

# -*- coding: utf-8 -*-
"""P07 · 4 copias de tgd_domain_runner + SyntaxWarning \d — G0/G1 en sandbox.
NO toca taller. Fija r\"\"\" en las copias del padre y verifica py_compile limpio;
deja 08_Hijo intacto; prueba CONTRACT_DRIFT en un modulo contratado.
"""
import subprocess, shutil, hashlib, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P07"; EV.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def compilar(p):
    r = subprocess.run(["python", "-B", "-m", "py_compile", str(p)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stderr or "")

def fresh(name):
    dst = SB / name
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(TALLER, dst)
    return dst

# G0: las 4 copias + warning
copias = sorted(TALLER.rglob("tgd_domain_runner.py"))
res = {"G0": {"copias": [{"ruta": str(p.relative_to(TALLER)), "sha256": sha(p)} for p in copias]}}
print("G0 copias:", len(copias), "| shas iguales:", len({x['sha256'] for x in res['G0']['copias']}) == 1)
code, err = compilar(copias[0])
res["G0"]["py_compile_exit"] = code
res["G0"]["warning"] = err.strip().splitlines()[:2]
print("G0 py_compile exit:", code, "| warning:", err.strip().splitlines()[:1])

# G1: parche r""" en las 3 copias del padre (NO hijo)
copy = fresh("P07")
parent_copies = [copy / "06_Herramientas_Auditor" / "tgd_domain_runner.py",
                 copy / "07_Mecanismos_Dominio" / "tgd_domain_runner.py",
                 copy / "06_Herramientas_Auditor" / "kit_dominios" / "tgd_domain_runner.py"]
hijo = copy / "08_Hijo" / "07_Mecanismos_Dominio" / "tgd_domain_runner.py"
sha_hijo_antes = sha(hijo)
parcheados = []
for p in parent_copies:
    s = p.read_text(encoding="utf-8")
    target = '    """Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN'
    assert target in s, f"docstring no encontrado en {p}"
    p.write_text(s.replace(target, '    r"""Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN', 1), encoding="utf-8")
    code, err = compilar(p)
    parcheados.append({"ruta": str(p.relative_to(copy)), "py_compile_exit": code,
                       "warning": err.strip().splitlines()[:2], "sha256": sha(p)})
res["G1_parche"] = {"parcheados": parcheados, "sha_hijo_antes": sha_hijo_antes,
                    "sha_hijo_despues": sha(hijo), "hijo_intacto": sha_hijo_antes == sha(hijo)}
print("G1 parcheados:", len(parcheados), "| warnings:", [len(x["warning"]) for x in parcheados], "| hijo intacto:", res["G1_parche"]["hijo_intacto"])

# Negativa armada A: quitar la r en una copia -> vuelve el warning (causalidad)
p0 = parent_copies[0]
s = p0.read_text(encoding="utf-8")
p0.write_text(s.replace('    r"""Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN',
                        '    """Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN', 1), encoding="utf-8")
code, err = compilar(p0)
res["N_armada_A_sin_r"] = {"py_compile_exit": code, "warning_vuelve": "SyntaxWarning" in err, "stderr": err.strip().splitlines()[:2]}
print("N armada A (sin r) warning vuelve:", "SyntaxWarning" in err)

# Negativa armada B: alterar modulo contratado -> contract_scan --verificar detecta drift
copy_b = fresh("P07_b")
common = copy_b / "01_Motor_SSoT" / "tgd_common.py"
src = common.read_text(encoding="utf-8")
common.write_text(src + "\n# mutacion armada P07\n", encoding="utf-8")
r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_contract_scan.py", "--verificar"],
                   cwd=str(copy_b), capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace")
out = (r.stdout or "") + (r.stderr or "")
drift = ("DRIFT" in out.upper() or "ROJO" in out.upper() or r.returncode != 0)
res["N_armada_B_contract_drift"] = {"exit": r.returncode, "drift_detectado": drift, "salida_tail": out.strip().splitlines()[-4:]}
print("N armada B exit:", r.returncode, "| drift detectado:", drift)

res["veredicto"] = "VERDE" if (len({x['sha256'] for x in res['G0']['copias']}) == 1 and
                              all(x["py_compile_exit"] == 0 and not x["warning"] for x in parcheados) and
                              res["G1_parche"]["hijo_intacto"] and res["N_armada_A_sin_r"]["warning_vuelve"] and drift) else "ROJO"
(EV / "P07_G0_G1_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P07:", res["veredicto"])

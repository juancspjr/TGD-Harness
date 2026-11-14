# -*- coding: utf-8 -*-
"""P01 fix-2 · remedio completo en sandbox con llave de entorno:
(1) bug de separador Windows en contract_scan.verificar; (2) re-sync de contratos (AST 3.15);
(3) regenerar vistas; (4) re-firmar manifiesto; (5) NEW-02 VERDE; negativa FIX_REPORT.
La llave se hereda del entorno; NUNCA se lee ni se imprime.
"""
import subprocess, shutil, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P01"; EV.mkdir(parents=True, exist_ok=True)
dst = SB / "P01_fix2"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(TALLER, dst)

def run(args, timeout=300):
    r = subprocess.run(["python", "-B"] + args, cwd=str(dst), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

def new02(out):
    ls = out.splitlines()
    for i, l in enumerate(ls):
        if "NEW-02" in l:
            return l.strip() + " || " + (ls[i+1].strip()[:170] if i+1 < len(ls) else "")
    return "(sin NEW-02)"

res = {}
# (1) parche separador Windows en verificar()
p = dst / "01_Motor_SSoT" / "tgd_contract_scan.py"
s = p.read_text(encoding="utf-8")
old = '''    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH))
                                    for r in archivos_motor(directorio)}'''
new = '''    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH)).replace(os.sep, "/")
                                    for r in archivos_motor(directorio)}'''
assert old in s
p.write_text(s.replace(old, new, 1), encoding="utf-8")
res["patch_separador_sha"] = __import__("hashlib").sha256(p.read_bytes()).hexdigest()

# (2) re-sync de contratos (re-ancla AST en la copia)
code, out, err = run(["01_Motor_SSoT/tgd_contract_scan.py", "--sincronizar"])
res["sincronizar"] = {"exit": code, "salida_tail": (out or err).strip().splitlines()[-3:]}
print("sincronizar exit:", code, res["sincronizar"]["salida_tail"])

# (3) verificar 0 drifts
code, out, err = run(["01_Motor_SSoT/tgd_contract_scan.py", "--verificar"])
res["verificar"] = {"exit": code, "salida_tail": (out or err).strip().splitlines()[-3:]}
print("verificar exit:", code, res["verificar"]["salida_tail"][-1:])

# (4) vistas + manifiesto
code, out, err = run(["01_Motor_SSoT/tgd_generate_views.py"], timeout=300)
res["views"] = {"exit": code, "salida_tail": (out or err).strip().splitlines()[-2:]}
print("views exit:", code)
code, out, err = run(["01_Motor_SSoT/tgd_manifest.py"], timeout=300)
res["manifest"] = {"exit": code, "salida_tail": (out or err).strip().splitlines()[-4:]}
print("manifest exit:", code, res["manifest"]["salida_tail"])

# (5) NEW-02
code, out, err = run(["01_Motor_SSoT/tgd_validate.py"], timeout=300)
res["validate_post"] = {"exit": code, "new02": new02(out),
                        "veredicto": [l for l in out.splitlines() if l.startswith("VEREDICTO")]}
print("validate:", res["validate_post"]["veredicto"], "|", res["validate_post"]["new02"][:180])
verde = "[VERDE] NEW-02" in out

# (6) negativa: FIX_REPORT reescrito -> ROJO
fr = dst / "FIX_REPORT_PHASE_6.json"; b = fr.read_bytes(); fr.write_bytes(b + b"\n")
code, out, err = run(["01_Motor_SSoT/tgd_validate.py"], timeout=300)
res["N_FIX_REPORT"] = {"exit": code, "new02": new02(out)}
print("N FIX_REPORT:", res["N_FIX_REPORT"]["new02"][:170])
rojo = "[ROJO] NEW-02" in out and "EVIDENCIA_ANCLA_ROTA" in out
fr.write_bytes(b)
code, out, err = run(["01_Motor_SSoT/tgd_validate.py"], timeout=300)
res["limpia"] = {"exit": code, "new02": new02(out)}
print("limpia:", res["limpia"]["new02"][:170])

res["veredicto"] = "VERDE" if (verde and rojo and "[VERDE] NEW-02" in out) else "ROJO"
(EV/"P01_fix2_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P01 fix2:", res["veredicto"])

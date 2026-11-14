# -*- coding: utf-8 -*-
"""P01 · sandbox con llave de entorno (NUNCA se lee ni imprime la llave).
Re-publica el manifiesto en la copia (remedio de las 3 causas) y prueba NEW-02 VERDE.
Negativa obligatoria: reescribir un FIX_REPORT legitimo -> ROJO.
"""
import subprocess, shutil, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P01"; EV.mkdir(parents=True, exist_ok=True)
dst = SB / "P01_fix"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(TALLER, dst)

def run(cwd, args, timeout=240):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

def new02_line(out):
    lines = out.splitlines()
    for i, l in enumerate(lines):
        if "NEW-02" in l:
            return l.strip() + " || " + (lines[i+1].strip()[:180] if i+1 < len(lines) else "")
    return "(sin linea NEW-02)"

res = {}
# G0: estado previo
code, out, err = run(dst, ["01_Motor_SSoT/tgd_validate.py"])
res["G0_antes"] = {"exit": code, "new02": new02_line(out)}
print("G0:", res["G0_antes"]["new02"][:200])

# G1 positivo: regenerar vistas (STALE_PUBLICATION) + re-publicar (remedio) -> NEW-02 VERDE
code_v, out_v, err_v = run(dst, ["01_Motor_SSoT/tgd_generate_views.py"])
res["G1_views"] = {"exit": code_v, "salida_tail": (out_v or err_v).strip().splitlines()[-4:]}
print("G1 generate_views exit:", code_v)
for l in res["G1_views"]["salida_tail"]: print("   ", l[:150])

code_m, out_m, err_m = run(dst, ["01_Motor_SSoT/tgd_manifest.py"])
res["G1_manifest"] = {"exit": code_m, "salida_tail": (out_m or err_m).strip().splitlines()[-6:]}
print("G1 manifest exit:", code_m)
for l in res["G1_manifest"]["salida_tail"]: print("   ", l[:150])
code2, out2, err2 = run(dst, ["01_Motor_SSoT/tgd_validate.py"])
res["G1_despues"] = {"exit": code2, "new02": new02_line(out2)}
print("G1 NEW-02:", res["G1_despues"]["new02"][:200])
verde = "[VERDE] NEW-02" in out2

# Negativa obligatoria: reescribir un FIX_REPORT legitimo anclado -> ROJO
fr = dst / "FIX_REPORT_PHASE_6.json"
b = fr.read_bytes()
fr.write_bytes(b + b"\n")
code3, out3, err3 = run(dst, ["01_Motor_SSoT/tgd_validate.py"])
res["N_FIX_REPORT_reescrito"] = {"exit": code3, "new02": new02_line(out3)}
print("N FIX_REPORT:", res["N_FIX_REPORT_reescrito"]["new02"][:200])
rojo = "[ROJO] NEW-02" in out3 and "EVIDENCIA_ANCLA_ROTA" in out3
# restaurar
fr.write_bytes(b)
code4, out4, err4 = run(dst, ["01_Motor_SSoT/tgd_validate.py"])
res["LIMPIA_restaurada"] = {"exit": code4, "new02": new02_line(out4)}
print("LIMPIA:", res["LIMPIA_restaurada"]["new02"][:200])

res["veredicto"] = "VERDE" if (verde and rojo and "[VERDE] NEW-02" in out4) else "ROJO"
(EV/"P01_fix_G1_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P01 fix:", res["veredicto"])

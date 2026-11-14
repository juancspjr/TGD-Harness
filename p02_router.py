# -*- coding: utf-8 -*-
"""P02 · router KeyError 'router_conforme' — G0/G1/G4 en sandbox (MODO_AUTONOMO_SEGURO).
Crea copias frescas, reproduce el crash, aplica el parche candidato y corre
positiva + 3 negativas armadas + limpia. NO toca taller.
"""
import subprocess, shutil, hashlib, json, re
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P02"; EV.mkdir(parents=True, exist_ok=True)

def fresh(name):
    dst = SB / name
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(TALLER, dst)
    return dst

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(copy, args):
    r = subprocess.run(["python", "-B", "06_Herramientas_Auditor/tgd_router_intencion.py"] + args,
                       cwd=str(copy), capture_output=True, text=True, timeout=60,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

FIX_FROM = '''    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        if r["flujo"] is None:'''
FIX_TO = '''    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        if r["flujo"] is None:
            return 1
    else:
        if r["flujo"] is None:'''

def patch(copy):
    p = copy / "06_Herramientas_Auditor" / "tgd_router_intencion.py"
    src = p.read_text(encoding="utf-8")
    assert FIX_FROM in src, "bloque objetivo no encontrado"
    p.write_text(src.replace(FIX_FROM, FIX_TO, 1), encoding="utf-8")
    return p

res = {}
# ── G0: reproducir el crash en copia pristina ──
a = fresh("P02_a")
sha_pre = sha(a / "06_Herramientas_Auditor" / "tgd_router_intencion.py")
code, out, err = run(a, ["cuantos cambios hay", "--json"])
res["G0_repro"] = {"exit": code, "stdout_tail": out.strip().splitlines()[-2:],
                   "stderr_tail": err.strip().splitlines()[-2:], "sha_router": sha_pre}
print("G0 repro exit:", code, "| KeyError en stderr:", "KeyError" in err)

# ── G1: parche + positivas + negativas ──
p = patch(a)
sha_fix = sha(p)
code, out, err = run(a, ["cambiar el motor de validacion", "--json"])
pos_ok = code == 0 and '"router_conforme"' in out and '"conforme": true' in out
res["G1_positiva"] = {"exit": code, "ok": pos_ok, "sha_router_parcheado": sha_fix,
                      "stdout_tail": out.strip().splitlines()[-3:]}
print("G1 positiva exit:", code, "| router_conforme:", '"router_conforme"' in out, "| conforme true:", '"conforme": true' in out)

# Negativa 1: peticion vacia -> tipificado, exit 1, sin crash
code, out, err = run(a, ["", "--json"])
n1 = code == 1 and "Traceback" not in err and "no clasificable" in out
res["N1_peticion_vacia"] = {"exit": code, "ok": n1, "stdout_tail": out.strip().splitlines()[-2:]}
print("N1 vacia exit:", code, "| tipificado:", "no clasificable" in out, "| sin traceback:", "Traceback" not in err)

# Negativa 2: peticion basura unicode -> tipificado, exit 1
code, out, err = run(a, ["\u00bf\u00bf\u00bf ### 123", "--json"])
n2 = code == 1 and "Traceback" not in err
res["N2_basura"] = {"exit": code, "ok": n2, "stdout_tail": out.strip().splitlines()[-2:]}
print("N2 basura exit:", code, "| sin traceback:", "Traceback" not in err)

# Negativa 3 ARMADA: op fantasma en FLUJOS -> ROUTER-CONFORME NO, exit 1, sin crash
p2 = a / "06_Herramientas_Auditor" / "tgd_router_intencion.py"
src = p2.read_text(encoding="utf-8")
arm_from = '"ops": ["capability_declare", "criteria_insert", "task_upsert"],'
arm_to = '"ops": ["op_fantasma_armada", "criteria_insert", "task_upsert"],'
assert arm_from in src
p2.write_text(src.replace(arm_from, arm_to, 1), encoding="utf-8")
sha_arm = sha(p2)
code, out, err = run(a, ["software nuevo", "--json"])
n3 = code == 1 and "Traceback" not in err and "op_fantasma_armada" in out
res["N3_op_fantasma_armada"] = {"exit": code, "ok": n3, "sha_router_armado": sha_arm,
                                "stdout_tail": out.strip().splitlines()[-4:]}
print("N3 armada exit:", code, "| cita op fantasma:", "op_fantasma_armada" in out, "| sin traceback:", "Traceback" not in err)
# restaurar el parche limpio
p2.write_text(src.replace(arm_to, arm_from, 1), encoding="utf-8")

# Limpia intercalada: volver a positiva -> VERDE
code, out, err = run(a, ["cerrar la sesion y publicar", "--json"])
lim = code == 0 and '"conforme": true' in out
res["LIMPIA"] = {"exit": code, "ok": lim}
print("LIMPIA exit:", code, "| conforme true:", '"conforme": true' in out)

# ── A==B determinismo: segunda copia con el mismo parche ──
b = fresh("P02_b")
patch(b)
code_b, out_b, err_b = run(b, ["cambiar el motor de validacion", "--json"])
res["A_igual_B"] = {"sha_a": sha_fix, "sha_b": sha(b / "06_Herramientas_Auditor" / "tgd_router_intencion.py"),
                    "exit_a": res["G1_positiva"]["exit"], "exit_b": code_b,
                    "mismo_stdout": out_b.strip().endswith(res["G1_positiva"]["stdout_tail"][-1]) if res["G1_positiva"]["stdout_tail"] else False}
print("A==B sha:", res["A_igual_B"]["sha_a"] == res["A_igual_B"]["sha_b"], "| exit_b:", code_b)

veredicto = "VERDE" if (pos_ok and n1 and n2 and n3 and lim and res["A_igual_B"]["sha_a"] == res["A_igual_B"]["sha_b"]) else "ROJO"
res["veredicto"] = veredicto
(EV / "P02_G0_G1_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
# parche candidato persistido
(EV / "P02_patch.diff").write_text(
    "--- a/06_Herramientas_Auditor/tgd_router_intencion.py\n+++ b/06_Herramientas_Auditor/tgd_router_intencion.py\n"
    "@@ main() @@\n" + FIX_FROM.replace("\n", "\n-") + "\n" + FIX_TO.replace("\n", "\n+") + "\n",
    encoding="utf-8")
print("VEREDICTO P02:", veredicto)

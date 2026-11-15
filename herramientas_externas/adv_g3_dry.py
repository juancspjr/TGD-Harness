# -*- coding: utf-8 -*-
"""ADV · ensayo general de G3 sobre una COPIA del taller (mismo spec, mismos bytes)."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "ADV_fix"
D = R / "sandbox" / "ADV_dry"
GSH = "02dcbc4f867a236098e3714ffa077c948ff959650107fe711610cb98dce3e37e"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(args, cwd):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
for rel in ("01_Motor_SSoT/tgd_diagnostic_check.py", "01_Motor_SSoT/tgd_validate.py",
            "02_Base_Datos/CRITERIOS_ADV.json"):
    shutil.copy2(S / rel, D / rel)
shutil.copy2(S / "04_Evidencia_Correcciones/tgd_logs_v7_5/11_pruebas_activas_v7_5.log",
             D / "04_Evidencia_Correcciones" / "BATTERY_ADV_FIX.log")
c, out = run([str(R / "herramientas_externas" / "adv_spec.py"), str(D), "BATTERY_ADV_FIX.log"], R)
print(out.strip().splitlines()[-1])
sp = R / "sandbox" / "spec_adv_live.json"
c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)], D)
print("PREFLIGHT:", c, out.strip().splitlines()[-1][:100] if out.strip() else "")
if c != 0:
    print(out[-800:]); sys.exit(1)
c, out = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", GSH], D)
print("AMEND:", c, out.strip().splitlines()[-1][:130] if out.strip() else "")
if c != 0:
    print(out[-800:]); sys.exit(1)
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "ADV dry: ensayo general")
A.registrar_hallazgo(sid, "TEST-ADV-CS528", "test", "ensayo general de G3 (copia)", "x",
    "python -B adv_g3_dry", sha(D / "04_Evidencia_Correcciones" / "BATTERY_ADV_FIX.log"), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_ADV_FIX.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
for i, l in enumerate(out.splitlines()):
    if l.startswith("[ROJO]") or l.startswith("VEREDICTO") or l.startswith("[VERDE] ADV-"):
        print(l[:120])
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("ADV_UMBRAL:", x.execute("SELECT value FROM ssot_meta WHERE key='ADV_UMBRAL'").fetchone())
print("deuda:", x.execute("SELECT estado, substr(motivo,-80) FROM debts WHERE id='DEUDA-ADVERSARIAL-COBERTURA'").fetchone())
print("max cs:", x.execute("SELECT MAX(id) FROM changesets").fetchone()[0])
x.close()

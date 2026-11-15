# -*- coding: utf-8 -*-
"""O-A · MEDICION en copia desechable: sembrar formas de patron (arbiter) y ver el denominador."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "PAT_MED"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

def q(sql):
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    try:
        return x.execute(sql).fetchone()
    finally:
        x.close()

def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

antes = q("SELECT COUNT(*), SUM(operation_type IS NOT NULL) FROM system_patterns")
print("antes: patrones, con forma:", antes)
c1, o1 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"])
print("escanar:", c1, "|", o1.strip().splitlines()[-1][:120] if o1.strip() else "")
c2, o2 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"])
print("revalidar:", c2, "|", o2.strip().splitlines()[-1][:120] if o2.strip() else "")
despues = q("SELECT COUNT(*), SUM(operation_type IS NOT NULL) FROM system_patterns")
print("despues: patrones, con forma:", despues)
c3, o3 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
rojos = [l.split()[1] for l in o3.splitlines() if l.startswith("[ROJO]")]
pat = next((o3.splitlines()[i + 1].strip() for i, l in enumerate(o3.splitlines()) if l.startswith("[ROJO] PATTERN")), "")
res = {"antes": antes, "escanar": c1, "revalidar": c2, "despues": despues,
       "rojos": rojos, "pattern_detalle": pat[:400],
       "formas_sembradas": (despues[1] or 0) - (antes[1] or 0)}
(R / "estado" / "OA_MEDICION.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

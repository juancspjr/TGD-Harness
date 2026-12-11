import os, sys, json, sqlite3, subprocess
from pathlib import Path
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

snap = Path(B._snapshot_raiz())
print("snap:", snap)
# El gate del amend en la copia busca registro/ junto a la raiz (en vivo es
# TGD/registro): el snapshot no lo trae; se copia solo ese archivo.
import shutil
_reg = snap.parent / "registro"
_reg.mkdir(parents=True, exist_ok=True)
shutil.copy2(r"C:\Users\juancarlos\TGD\registro\VERIFICACIONES.jsonl", _reg / "VERIFICACIONES.jsonl")
env = dict(os.environ); env["TGD_RAIZ"] = str(snap)
PY = r"C:\Python315\python.exe"
for args in (["--escanar"], ["--revalidar"]):
    r = subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_pattern_arbiter.py"] + args,
                       cwd=str(snap), env=env, capture_output=True, text=True)
    print(args, "rc:", r.returncode)
    print((r.stdout + r.stderr)[-600:])
dbp = snap / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    "SELECT * FROM system_patterns WHERE id BETWEEN 1376 AND 1382 ORDER BY id")]
c.close()
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\arb_forms.json").write_text(
    json.dumps({"snap": str(snap), "forms": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
for r in rows:
    print(r["id"], r["hash_codigo"][:12], "revalidar:", r["requiere_revalidacion"], "estado:", r["estado"])
r = subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "PATTERN"],
                   cwd=str(snap), env=env, capture_output=True, text=True)
tail = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l or "PATTERN" in l]
print("validate solo PATTERN en copia:", tail[-2:])
print("ARB_SANDBOX_OK" if r.returncode == 0 else "ARB_SANDBOX_FALLA")

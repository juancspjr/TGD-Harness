import os, sys, json, sqlite3, subprocess, shutil, hashlib
from pathlib import Path
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

VIVO = hashlib.sha256(Path(r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\tgd_amend.py").read_bytes()).hexdigest()
snap = Path(B._snapshot_raiz())
_reg = snap.parent / "registro"
_reg.mkdir(parents=True, exist_ok=True)
shutil.copy2(r"C:\Users\juancarlos\TGD\registro\VERIFICACIONES.jsonl", _reg / "VERIFICACIONES.jsonl")
env = dict(os.environ); env["TGD_RAIZ"] = str(snap); env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
PY = r"C:\Python315\python.exe"
for args in (["--escanar"], ["--revalidar"]):
    r = subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_pattern_arbiter.py"] + args,
                       cwd=str(snap), env=env, capture_output=True, text=True)
    print(args, "rc:", r.returncode)
    print("\n".join([l for l in (r.stdout + r.stderr).splitlines() if "ARBITER" in l][:12]))
dbp = snap / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    "SELECT patron_id, canonical_shape, semantic_rules, hash_codigo FROM system_patterns "
    "WHERE hash_codigo=? AND estado='active' ORDER BY patron_id", (VIVO,))]
c.close()
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\arb2_forms_expected.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
print("formas con hash vivo en copia:", len(rows))
r = subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "PATTERN"],
                   cwd=str(snap), env=env, capture_output=True, text=True)
print("validate solo PATTERN copia rc:", r.returncode)
print("\n".join([l for l in (r.stdout + r.stderr).splitlines() if "PATTERN" in l][:3])[:1800])
_c = sqlite3.connect(f"file:{snap / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
print("hashes por prefijo:", _c.execute(
    "SELECT substr(hash_codigo,1,12), COUNT(*) FROM system_patterns WHERE estado='active' GROUP BY 1 ORDER BY 2 DESC LIMIT 6").fetchall())
_c.close()
print("ARB2_SANDBOX_OK" if r.returncode == 0 and rows else "ARB2_SANDBOX_FALLA")

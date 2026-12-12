import os, sys, json, hashlib, sqlite3, subprocess, re
from pathlib import Path
TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
dst = TGD / "estado" / "BATOPT_EXP" / "sb_c2"
sys.path.insert(0, str(TGD / "estado" / "SPECS_V62"))
os.environ.setdefault("TGD_RAIZ", str(TALLER))
import govern_slice as G

cfg = json.loads((TGD / "estado/BATOPT_EXP/cfg_C2.json").read_text(encoding="utf-8"))
key = cfg.pop("_key"); cfg.pop("_rehearsal_solo", None)
c = sqlite3.connect(f"file:{dst}/02_Base_Datos/tgd_core.db?mode=ro", uri=True)
gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
c.close()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


logp = dst / "04_Evidencia_Correcciones" / cfg["proof_log"]
G.proof = lambda n: sha(logp)
env = dict(os.environ); env["TGD_RAIZ"] = str(dst); env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
sp = TGD / "estado/BATOPT_EXP/spec_c2_manual.json"
spec = None
for it in range(5):
    spec = G.build_spec(key, mx + 1, gsh, cfg)
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_preflight.py", str(sp)],
                       cwd=str(dst), env=env, capture_output=True, text=True)
    t = r.stdout + r.stderr
    print(f"iter{it} preflight rc={r.returncode}")
    if r.returncode == 0:
        break
    if "IMPACTO" not in t:
        m = re.search(r'"detalle":\s*"([^"]+)"', t)
        print("DETALLE:", (m.group(1)[:900] if m else t[:900]))
        raise SystemExit(1)
    mm = re.search(r"detalle.*?\[([^\]]*)\]", t, re.S)
    faltan = re.findall(r"'([^']+)'", mm.group(1)) if mm else []
    clave = "extras_trans" if "TRANSITIVO" in t else "extras_nodos"
    cfg[clave] = sorted(set(cfg.get(clave) or []) | set(faltan))
    print(f"  +{clave}: {faltan}")
else:
    raise SystemExit(1)
# persistir extras convergidos en el cfg para el gobierno en vivo
(TGD / "estado/BATOPT_EXP/cfg_C2.json").write_text(
    json.dumps({**cfg, "_key": key, "_rehearsal_solo": "F09,H02,CAP-05"}, ensure_ascii=False, indent=1), encoding="utf-8")
r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh],
                   cwd=str(dst), env=env, capture_output=True, text=True)
print("amend rc:", r.returncode)
print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
if r.returncode != 0:
    print((r.stdout + r.stderr)[-1500:])
    raise SystemExit(1)
c2 = sqlite3.connect(f"file:{dst}/02_Base_Datos/tgd_core.db?mode=ro", uri=True)
print("tabla tras amend:", c2.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='capability_coverage'").fetchone()[0],
      "SCHEMA:", c2.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone())
c2.close()
r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09,H02,CAP-05"],
                   cwd=str(dst), env=env, capture_output=True, text=True)
print("validate solo copia rc:", r.returncode)
print("ENSAYO_C2_OK" if r.returncode == 0 else "ENSAYO_C2_FALLA")
raise SystemExit(0 if r.returncode == 0 else 1)

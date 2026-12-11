import os, sys, json, sqlite3, subprocess, hashlib, copy, datetime
from pathlib import Path
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

snap = Path(B._snapshot_raiz())
print("snap:", snap)
dbp = snap / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
base = None
for (sj,) in c.execute("SELECT spec_json FROM changeset_spec ORDER BY changeset_id DESC LIMIT 60"):
    cand = json.loads(sj)
    if len(((cand.get("impacto") or {}).get("nodos") or [])) >= 2 and cand.get("battery_proof"):
        base = cand
        break
nodos = sorted((base.get("impacto") or {}).get("nodos") or [])
print("nodos[0:5]:", nodos[:5], "ops:", [o.get("op") for o in base.get("operations") or []])
nodo_a = "tgd_dataset_health.py" if "tgd_dataset_health.py" in nodos else nodos[0]
vence = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)).isoformat()
s = copy.deepcopy(base)
lp = snap / "04_Evidencia_Correcciones" / "BATERIA_V62_P46PROTO.log"
lp.write_text("[CONFORME] proto p46\n", encoding="utf-8")
s["battery_proof"] = {"bateria": "p46proto", "gsh": gsh, "log": "BATERIA_V62_P46PROTO.log",
                      "log_sha256": hashlib.sha256(lp.read_bytes()).hexdigest()}
s["motivo"] = "P46 proto A"
s["ocupacion"] = {"actor": "agente-p46@test", "lane": "motor", "conjunto": [nodo_a], "vence_ts": vence}
sp = snap / "spec_p46proto.json"
sp.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
env = dict(os.environ); env["TGD_RAIZ"] = str(snap); env["TGD_AGENTE_ID"] = "agente-p46@test"
r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_preflight.py", str(sp)],
                   cwd=str(snap), env=env, capture_output=True, text=True)
print("preflight rc:", r.returncode)
if r.returncode != 0:
    print((r.stdout + r.stderr)[:1500])
else:
    r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh],
                       cwd=str(snap), env=env, capture_output=True, text=True)
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l or "Error" in l][:5])
    c2 = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
    print("ocupa:", c2.execute("SELECT key FROM ssot_meta WHERE key LIKE 'ocupacion:%'").fetchall())

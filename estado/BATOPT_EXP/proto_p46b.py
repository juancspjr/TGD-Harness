import os, sys, json, sqlite3, subprocess, hashlib, copy, datetime, re
from pathlib import Path
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

OUT = Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\proto_p46b_result.txt")
log = []
snap = Path(B._snapshot_raiz())
log.append(f"snap: {snap}")
dbp = snap / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
base = None
for (sj,) in c.execute("SELECT spec_json FROM changeset_spec ORDER BY changeset_id DESC LIMIT 60"):
    cand = json.loads(sj)
    if len(((cand.get("impacto") or {}).get("nodos") or [])) >= 2 and cand.get("battery_proof"):
        base = cand
        break
c.close()
nodos = sorted((base.get("impacto") or {}).get("nodos") or [])
nodo_a = "tgd_dataset_health.py" if "tgd_dataset_health.py" in nodos else nodos[0]
vence = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)).isoformat()
s = copy.deepcopy(base)
lp = snap / "04_Evidencia_Correcciones" / "BATERIA_V62_P46PROTO.log"
lp.write_text("[CONFORME] proto p46\n", encoding="utf-8")
s["battery_proof"] = {"bateria": "p46proto", "gsh": gsh, "log": "BATERIA_V62_P46PROTO.log",
                      "log_sha256": hashlib.sha256(lp.read_bytes()).hexdigest()}
s["motivo"] = "P46 proto A"
s["ocupacion"] = {"actor": "agente-p46@test", "lane": "motor", "conjunto": [nodo_a], "vence_ts": vence}
env = dict(os.environ); env["TGD_RAIZ"] = str(snap); env["TGD_AGENTE_ID"] = "agente-p46@test"
PY = r"C:\Python315\python.exe"
sp = snap / "spec_p46proto.json"


def run_pre():
    sp.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    return subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_preflight.py", str(sp)],
                          cwd=str(snap), env=env, capture_output=True, text=True)


for i in range(5):
    r = run_pre()
    log.append(f"preflight#{i} rc={r.returncode}")
    if r.returncode == 0:
        break
    txt = r.stdout + r.stderr
    m = re.search(r'"code":\s*"([^"]+)"', txt)
    log.append(f"  code={m.group(1) if m else '?'}")
    if "IMPACTO" not in txt:
        log.append(txt[-1500:])
        break
    mm = re.search(r"detalle.*?\[([^\]]*)\]", txt, re.S)
    faltan = re.findall(r"'([^']+)'", mm.group(1)) if mm else []
    imp = s.setdefault("impacto", {})
    clave = "nodos_transitivos" if "TRANSITIVO" in txt else "nodos"
    imp[clave] = sorted(set(imp.get(clave) or []) | set(faltan))
    log.append(f"  +{clave}: {faltan}")
r = subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh],
                   cwd=str(snap), env=env, capture_output=True, text=True)
log.append(f"amend rc={r.returncode}")
log.append((r.stdout + r.stderr)[-2500:])
c2 = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
log.append(f"ocupaciones: {c2.execute(chr(83)+'ELECT key FROM ssot_meta WHERE key LIKE '+chr(39)+'ocupacion:%'+chr(39)).fetchall()}")
OUT.write_text("\n".join(log), encoding="utf-8")
print("\n".join(log[-6:]))

import os, sys, json, sqlite3, subprocess, hashlib, re
from pathlib import Path
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

OUT = []
snap = Path(B._snapshot_raiz())
OUT.append(f"snap {snap}")
dbp = snap / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
sj = c.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=(SELECT MAX(changeset_id) FROM changeset_spec)").fetchone()[0]
dec = c.execute("SELECT id FROM decisions WHERE id='ADR-HQ-BATOPT-WORKERS'").fetchone()
c.close()
spec = json.loads(sj)
logp = snap / "04_Evidencia_Correcciones" / "BATERIA_V62_P45.log"
logp.write_text("[CONFORME] caso P45 en copia\n", encoding="utf-8")
spec["battery_proof"] = {"bateria": "p45", "gsh": gsh, "log": "BATERIA_V62_P45.log",
                         "log_sha256": hashlib.sha256(logp.read_bytes()).hexdigest()}
spec["motivo"] = "P45: abort por decision inmutable (esperado)"
spec["operations"] = [{"op": "decision_upsert", "id": dec[0], "domain": "arquitectura",
                       "title": "ATAQUE P45 titulo distinto", "estado": "accepted",
                       "fecha": "2026-12-11", "decision_txt": "ataque",
                       "proponente_id": "agente-p45@test", "evaluador_id": "otro@test"}]
imp = spec.get("impacto") or {}
imp["nodos"] = sorted(set(imp.get("nodos") or []) |
                      {"tgd_capability_registry.py", "tgd_delivery.py", "tgd_taller_write", dec[0]})
imp["nodos_transitivos"] = sorted(set(imp.get("nodos_transitivos") or []) |
                                  {"tgd_estado.py", "tgd_faro.py"})
spec["impacto"] = imp
spec.pop("ocupacion", None)
env = dict(os.environ); env["TGD_AGENTE_ID"] = "agente-p45@test"; env["TGD_RAIZ"] = str(snap)
sp = snap / "spec_p45.json"
for i in range(6):
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_preflight.py", str(sp)],
                       cwd=str(snap), env=env, capture_output=True, text=True)
    txt = r.stdout + r.stderr
    m = re.search(r'"code":\s*"([^"]+)"', txt)
    OUT.append(f"iter{i} rc={r.returncode} code={m.group(1) if m else '?'}")
    if r.returncode == 0:
        break
    if "IMPACTO" not in txt:
        OUT.append(txt[-2000:])
        break
    mm = re.search(r"detalle.*?\[([^\]]*)\]", txt, re.S)
    if not mm:
        OUT.append("SIN LISTA: " + txt[:800])
        break
    faltan = re.findall(r"'([^']+)'", mm.group(1))
    clave = "nodos_transitivos" if "TRANSITIVO" in txt else "nodos"
    imp[clave] = sorted(set(imp.get(clave) or []) | set(faltan))
    OUT.append(f"  +{clave}: {faltan}")
r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh],
                   cwd=str(snap), env=env, capture_output=True, text=True)
OUT.append(f"amend rc={r.returncode}")
OUT.append((r.stdout + r.stderr)[-2000:])
c2 = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
mx = c2.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
OUT.append(f"max={mx} fila={c2.execute('SELECT estado,agente_id FROM changesets WHERE id=?', (mx,)).fetchone()}")
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\proto_p45b_result.txt").write_text("\n".join(OUT), encoding="utf-8")
print("\n".join(OUT[-8:]))

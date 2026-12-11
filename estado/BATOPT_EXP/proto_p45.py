import os, sys, json, sqlite3, subprocess, tempfile, shutil
from pathlib import Path
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

snap = Path(B._snapshot_raiz())
print("snap:", snap)
dbp = snap / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
# spec reciente aplicada con battery_proof (log + sha reutilizables en la copia)
row = c.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=(SELECT MAX(changeset_id) FROM changeset_spec)").fetchone()
spec0 = json.loads(row[0])
dec = c.execute("SELECT id,title FROM decisions WHERE id='ADR-HQ-BATOPT-WORKERS'").fetchone()
c.close()
spec = dict(spec0)
import hashlib
_logp = snap / "04_Evidencia_Correcciones" / "BATERIA_V62_P45PROTO.log"
_logp.write_text("[CONFORME] prototipo p45 en copia\n", encoding="utf-8")
spec["battery_proof"] = {"bateria": "p45proto", "gsh": gsh, "log": "BATERIA_V62_P45PROTO.log",
                         "log_sha256": hashlib.sha256(_logp.read_bytes()).hexdigest()}
spec["motivo"] = "P45 prototipo: abort por decision inmutable"
_imp = spec.get("impacto") or {}
_imp["nodos"] = sorted(set(_imp.get("nodos") or []) |
                       {"tgd_capability_registry.py", "tgd_delivery.py", "tgd_taller_write",
                        "ADR-HQ-BATOPT-WORKERS"})
_imp["nodos_transitivos"] = sorted(set(_imp.get("nodos_transitivos") or []) |
                                   {"tgd_estado.py", "tgd_faro.py"})
spec["impacto"] = _imp
spec["operations"] = [{"op": "decision_upsert", "id": dec[0], "domain": "arquitectura",
                       "title": "ATAQUE P45 titulo distinto", "estado": "accepted",
                       "fecha": "2026-12-11", "decision_txt": "ataque",
                       "proponente_id": "agente-p45@test", "evaluador_id": "otro@test"}]
sp = snap / "spec_p45.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
env = dict(os.environ); env["TGD_RAIZ"] = str(snap); env["TGD_AGENTE_ID"] = "agente-p45@test"
r = subprocess.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_amend.py", str(sp),
                    "--expect-hash", gsh], cwd=str(snap), env=env, capture_output=True, text=True)
print("amend rc:", r.returncode)
print([l for l in (r.stdout + r.stderr).splitlines() if "ABORT" in l or "ROLLBACK" in l or "COMMIT" in l][:4])
c = sqlite3.connect(f"file:{dbp}?mode=ro", uri=True)
mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
print("filas:", c.execute("SELECT id,estado,coalesce(agente_id,'<NULL>') FROM changesets WHERE id>=? ORDER BY id", (mx - 0,)).fetchall()[-2:])
print("PROTO_OK" if c.execute("SELECT agente_id FROM changesets WHERE id=?", (mx,)).fetchone()[0] == "agente-p45@test" else "PROTO_FALLA")
c.close()

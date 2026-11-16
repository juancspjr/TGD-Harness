# -*- coding: utf-8 -*-
"""CS3 · seed (CRIT-082-1 + C05 PARCIAL) y spec; se ejecuta tras la bateria."""
import hashlib, json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
r = dict(x.execute("SELECT * FROM capabilities WHERE id='C05'").fetchone())
r["adrs"] = [a for a in (r.get("adr_autoriza") or "").split(",") if a]
r["criteria"] = [q[0] for q in x.execute("SELECT criterion_code FROM capability_criteria WHERE capability_id='C05'")]
r["modules"] = [q[0] for q in x.execute("SELECT ruta_archivo FROM capability_modules WHERE capability_id='C05'")]
r["ops"] = [q[0] for q in x.execute("SELECT op FROM capability_ops WHERE capability_id='C05'")]
r["checks"] = [q[0] for q in x.execute("SELECT check_code FROM capability_checks WHERE capability_id='C05'")]
r["edges"] = [q[0] for q in x.execute("SELECT destino FROM capability_edges WHERE origen='C05'")]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
r["estado"] = "PARCIAL"
r["funcional"] = "PARCIAL"
r["evidencia"] = "jev_ok score 0.59 (PASA) + sonda benigna 0.07 / hostil 0.99"
r["motivo_estado"] = "endpoint de decisiones operativo; config point con clave desde entorno"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-082-1"] = ["EJECUTADO", "jev_ok + par invertido"]
seed["capacidades"] = [r]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16], "| C05:", r["estado"])
print("changeset previsto:", nid)

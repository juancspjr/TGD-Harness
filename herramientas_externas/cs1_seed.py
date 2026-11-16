# -*- coding: utf-8 -*-
"""CS1 · prepara seed (CRIT-081-1 + filas C16/C17) y la spec; NO aplica."""
import hashlib, json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
def cap(cid):
    r = dict(x.execute("SELECT * FROM capabilities WHERE id=?", (cid,)).fetchone())
    r["adrs"] = [a for a in (r.get("adr_autoriza") or "").split(",") if a]
    r["criteria"] = [q[0] for q in x.execute("SELECT criterion_code FROM capability_criteria WHERE capability_id=?", (cid,))]
    r["modules"] = [q[0] for q in x.execute("SELECT ruta_archivo FROM capability_modules WHERE capability_id=?", (cid,))]
    r["ops"] = [q[0] for q in x.execute("SELECT op FROM capability_ops WHERE capability_id=?", (cid,))]
    r["checks"] = [q[0] for q in x.execute("SELECT check_code FROM capability_checks WHERE capability_id=?", (cid,))]
    r["edges"] = [q[0] for q in x.execute("SELECT destino FROM capability_edges WHERE origen=?", (cid,))]
    return r
c16, c17 = cap("C16"), cap("C17")
print("C16:", c16["estado"], "| junta:", len(c16["criteria"]), len(c16["modules"]), len(c16["ops"]), len(c16["checks"]), len(c16["edges"]))
print("C17:", c17["estado"], "| junta:", len(c17["criteria"]), len(c17["modules"]), len(c17["ops"]), len(c17["checks"]), len(c17["edges"]))
x.close()
EV = "evolve EXIT 0 + nucleo 390864 B sha 0223544c"
for c in (c16, c17):
    c["estado"] = "PARCIAL"
    c["funcional"] = "PARCIAL"
    c["evidencia"] = EV
    c["motivo_estado"] = "NEW-E ya no bloquea: detector distingue cita de valor (B5)"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-081-1"] = ["EJECUTADO", "B5 dos lados + evolve EXIT 0"]
seed["capacidades"] = [c16, c17]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16])

# -*- coding: utf-8 -*-
"""O3/O12 · spec: cobertura del 54 (H3 DELETE FROM + H9 sha256sum)."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_O12.log"
assert proof.is_file(), "falta BATTERY_O12.log"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-069-5"] = [
    "EJECUTADO", "cobertura 54: H9 incluye sha256sum y H3 cubre la sentencia de borrado; "
                 "pre-#557=2 (H9 f11c:464 + H3 telemetry:526) y vivo=0 (T3_POST_FIX)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
ops = [
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-069-5", "decision_id": "ADR-069",
        "criterion": ("el detector 54 cubre H9 sha256sum y H3 la sentencia de borrado; sobre el "
                      "pre-#557 da 2 bloqueantes y sobre el vivo 0 (cobertura, no severidad)"),
        "severity": "bloqueante",
        "cotejo": "estado/T3_POST_FIX.json + 04_Evidencia_Correcciones/BATTERY_O12.log"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "O3: cobertura 54 (H3 borrado + H9 sha256sum)",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O12-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_O12.log", "bateria": "O12"})
os.chdir(R)
sp = R / "spec_o12.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof", spec["battery_proof"])

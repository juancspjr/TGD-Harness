# -*- coding: utf-8 -*-
"""O2/O11 · spec por la puerta: C.canon en op_capability_retire (D1)."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_O11.log"
assert proof.is_file(), "falta BATTERY_O11.log"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-011-1"] = [
    "EJECUTADO", "T3_POST_FIX: detector ampliado vivo=0 (71 archivos) y pre-#557=2 "
                 "(H9 sha256sum + H3 con la sentencia de borrado); capability_retire usa C.canon"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
adr = (
    "D1: LA FRONTERA CANONICA EN capability_retire (ADR-092). El fix D5 de #557 "
    "normalizaba la clave con relpath(...).replace(os.sep, '/') — resolvio el sintoma "
    "pero esquivo C.canon, la frontera unica de identidad POSIX. El "
    "detector ampliado del 54 (H3 con la sentencia de borrado) la marcaba: 1 bloqueante en el vivo. "
    "Ahora la clave pasa por _S.C.canon(relpath(...)); el detector ampliado da 0 en el "
    "vivo y sigue dando 2 en el pre-#557 (H9 sha256sum + H3). La semantica no cambia "
    "(canon es PurePath.as_posix, la misma forma POSIX) pero la identidad tiene una sola "
    "frontera. Bateria 91/95.")
ops = [
    {"op": "decision_upsert", "id": "ADR-092", "domain": "proceso",
     "title": "D1: C.canon en op_capability_retire",
     "estado": "accepted", "fecha": "2026-11-17", "decision_txt": adr},
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-011-1", "decision_id": "ADR-092",
        "criterion": ("la clave de capability_retire pasa por C.canon; el detector ampliado "
                      "no la marca (vivo 0) y el pre-#557 sigue en 2; una clave que esquiva "
                      "canon da ROJO"),
        "severity": "bloqueante",
        "cotejo": "estado/T3_POST_FIX.json + 04_Evidencia_Correcciones/BATTERY_O11.log"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "O2: C.canon en op_capability_retire",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O11-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_O11.log", "bateria": "O11"})
os.chdir(R)
sp = R / "spec_o11.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof", spec["battery_proof"])

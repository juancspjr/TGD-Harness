# -*- coding: utf-8 -*-
"""A · spec por la puerta: OBS-1 con sha real en el fixture f11d."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_OA_OBS.log"
assert proof.is_file(), "falta BATTERY_OA_OBS.log"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-013-1"] = [
    "EJECUTADO", "OBS-1: el registro de deliverables del fixture usa el sha hex-64 del "
                 "artefacto (_ok.json); el placeholder 'fixture' daba OBS-1 y el real no "
                 "(BATTERY_OA_OBS.log + BATTERY_O1_F11D.log)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
adr = (
    "OBS-1: EL SHA DEL ENTREGABLE EN EL FIXTURE ES REAL (ADR-094). El ciclo P27.13 "
    "registraba el deliverable de la copia con sha256='fixture'; check_obs1 rechaza todo "
    "sha que no sea hex-64 (placeholder). El fixture ahora calcula el sha256 del artefacto "
    "entregado (_ok.json) y lo registra con el GSH vivo; el check OBS-1 queda verde por la "
    "causa correcta. La asercion de fondo (delivered == running) no cambia; el OBS-1 era "
    "el unico rojo propio del ciclo, separado del bloque de 5.")
ops = [
    {"op": "decision_upsert", "id": "ADR-094", "domain": "proceso",
     "title": "OBS-1: sha real del entregable en el fixture",
     "estado": "accepted", "fecha": "2026-11-17", "decision_txt": adr},
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-013-1", "decision_id": "ADR-094",
        "criterion": ("el registro de deliverables del fixture usa el sha hex-64 real; un "
                      "placeholder dispara OBS-1 y el sha real no; delivered == running"),
        "severity": "bloqueante",
        "cotejo": "04_Evidencia_Correcciones/BATTERY_OA_OBS.log + BATTERY_O1_F11D.log"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "A: OBS-1 sha real del entregable en f11d",
                     ops, fase="F22-Q-V8.5", id_tarea=f"OBS-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_OA_OBS.log", "bateria": "OA-OBS"})
os.chdir(R)
sp = R / "spec_oa_obs.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof", spec["battery_proof"])

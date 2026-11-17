# -*- coding: utf-8 -*-
"""O10B · spec por la puerta para P24.9 (f9) con constructor + proof."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
G = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))["gsh"]
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_O10B.log"
assert proof.is_file(), "falta BATTERY_O10B.log"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-010-2"] = [
    "EJECUTADO", "battery O10B (91/95): P24.9 CONFORME; ciclo declare→sync→retire con "
                 "generador preservado y sin huerfanos (04_Evidencia_Correcciones/BATTERY_O10B.log)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
adr = (
    "O10B: P24.9 LLEGA A SU ASERCION (ADR-091). El ciclo declare→sync→retire del probe se "
    "cierra con specs construidas en la copia: impacto computado y battery_proof de la copia; "
    "deja de morir en PREFLIGHT_IMPACTO_EXIGIDO. El generador='capability_declare' sobrevive "
    "al sync intermedio y el retiro no deja huerfanos. La asercion de fondo no cambia. "
    "Bateria 90/95 -> 91/95.")
ops = [
    {"op": "decision_upsert", "id": "ADR-091", "domain": "proceso",
     "title": "O10B: P24.9 con impacto+proof en la copia",
     "estado": "accepted", "fecha": "2026-11-17", "decision_txt": adr},
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-010-2", "decision_id": "ADR-091",
        "criterion": ("P24.9 llega a su asercion con expected==fired: declare, sync con marca "
                      "preservada, retire y scan sin huerfanos; el caso legitimo pasa"),
        "severity": "bloqueante",
        "cotejo": "04_Evidencia_Correcciones/BATTERY_O10B.log"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "O10B: P24.9 impacto+proof",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O10B-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_O10B.log", "bateria": "O10B"})
os.chdir(R)
sp = R / "spec_o10b.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof", spec["battery_proof"])

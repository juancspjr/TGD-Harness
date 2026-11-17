# -*- coding: utf-8 -*-
"""O10A · spec por la puerta para P23.12/P24.8 (f10) con constructor + proof."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
G = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))["gsh"]
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_O10A.log"
assert proof.is_file(), "falta BATTERY_O10A.log"
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-010-1"] = [
    "EJECUTADO", "battery O10A (90/95): P23.12 y P24.8 CONFORME; la mutacion AST de P24.8 "
                 "hace que el manifiesto rehuse con CONTRACT_DRIFT_PUBLICACION "
                 "(04_Evidencia_Correcciones/BATTERY_O10A.log)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
adr = (
    "O10: P23.12 Y P24.8 LLEGAN A SU ASERCION (ADR-090). Las specs de los fixtures se cierran "
    "con el constructor gobernado en la copia: impacto computado (no fabricado) y battery_proof "
    "de la copia. P23.12 deja de morir en PREFLIGHT_BATTERY_EXIGIDA; P24.8 deja de morir en "
    "PREFLIGHT_IMPACTO_EXIGIDO. P24.8 ademas tenia una premisa invalida: mutaba tgd_memory.py "
    "con un COMENTARIO, y el hash de contrato es AST (ADR-066) — un comentario no es drift; la "
    "mutacion pasa a una funcion nueva y el manifiesto rehuse con CONTRACT_DRIFT_PUBLICACION. "
    "La asercion de fondo (el manifiesto no firma drift) no cambia. Bateria 88/95 -> 90/95.")
ops = [
    {"op": "decision_upsert", "id": "ADR-090", "domain": "proceso",
     "title": "O10: fixtures P23.12/P24.8 con impacto+proof y mutacion AST",
     "estado": "accepted", "fecha": "2026-11-17", "decision_txt": adr},
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-010-1", "decision_id": "ADR-090",
        "criterion": ("P23.12 y P24.8 llegan a su asercion con expected==fired; la negativa de "
                      "P24.8 (manifiesto rehusa drift AST) dispara y el caso legitimo publica"),
        "severity": "bloqueante",
        "cotejo": "04_Evidencia_Correcciones/BATTERY_O10A.log"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "O10A: P23.12/P24.8 impacto+proof y mutacion AST",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O10A-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_O10A.log", "bateria": "O10A"})
os.chdir(R)
sp = R / "spec_o10a.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof", spec["battery_proof"])

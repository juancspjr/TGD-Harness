# -*- coding: utf-8 -*-
"""O1 · spec por la puerta para un fixture con --json + _rojos."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
mod, proof_name, bat = sys.argv[1], sys.argv[2], sys.argv[3]
last = "--last" in sys.argv[4:]
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / proof_name
assert proof.is_file(), f"falta {proof_name}"
seed_sha = None
ops = []
if mod == "tgd_battery_f8":
    adr = (
        "O1: LOS FIXTURES NOMBRAN SU ROJO (ADR-093). Los cuatro fixtures que hacian "
        "amend+republish+validate parseaban el texto y solo reportaban un conteo. Ahora "
        "invocan el payload legible por maquina del validador (flag explicito) y extraen "
        "el codigo de CADA rojo; la salida por defecto del validador no cambia. Un payload "
        "coherente devuelve lista vacia y pasa; uno incoherente devuelve sus codigos. "
        "Esto no arregla las preguntas: las hace diagnosticables; la clasificacion D1-D5 "
        "y la causa compartida se leen de los codigos, no del conteo.")
    ops.append({"op": "decision_upsert", "id": "ADR-093", "domain": "proceso",
                "title": "O1: fixtures nombran el codigo de cada ROJO",
                "estado": "accepted", "fecha": "2026-11-17", "decision_txt": adr})
if last:
    seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
    seed = json.loads(seed_p.read_text(encoding="utf-8"))
    seed["criterios_estado"]["CRIT-012-1"] = [
        "EJECUTADO", "los 4 fixtures reportan el codigo de cada ROJO (payload --json); "
                     "coherente -> [] y pasa, incoherente -> sus codigos; salida por defecto "
                     "intacta; evidencia BATTERY_O1_F8/F10/F11B/F11D.log"]
    raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
    seed_p.write_bytes(raw)
    seed_sha = hashlib.sha256(raw).hexdigest()
    ops.append({"op": "criteria_insert", "criteria": [{
        "code": "CRIT-012-1", "decision_id": "ADR-093",
        "criterion": ("cada fixture reporta el codigo de cada ROJO de su validate; un payload "
                      "coherente da lista vacia y pasa; uno incoherente da sus codigos; la "
                      "salida por defecto del validador no cambia"),
        "severity": "bloqueante",
        "cotejo": "04_Evidencia_Correcciones/BATTERY_O1_F8.log + BATTERY_O1_F10.log + "
                  "BATTERY_O1_F11B.log + BATTERY_O1_F11D.log"}]})
    ops.append({"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
                "fuente_sha256": seed_sha})
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), f"O1: fixture {mod} reporta el codigo de cada ROJO",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O1-{nid}", contract_sync=True,
                     prueba={"log": proof_name, "bateria": bat})
os.chdir(R)
sp = R / f"spec_o1_{mod}.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof", spec["battery_proof"])

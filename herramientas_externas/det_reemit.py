# -*- coding: utf-8 -*-
"""DET · re-emision con ADR-084 / CRIT-084-1 (083 esta tomado) y changeset 547."""
import hashlib, json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
print("ADR-08x:", x.execute("SELECT id FROM decisions WHERE id LIKE 'ADR-08%'").fetchall())
print("CRIT-084:", x.execute("SELECT code FROM criteria WHERE code LIKE 'CRIT-084%'").fetchall())
x.close()
# seed: renombrar la clave
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"].pop("CRIT-083-1", None)
seed["criterios_estado"]["CRIT-084-1"] = ["EJECUTADO", "negativa WAL: vieja 0 / nueva 10 (DET_NEGATIVA)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
spec_p = R / "spec_det.json"
s = spec_p.read_text(encoding="utf-8")
s = s.replace('"ADR-083"', '"ADR-084"').replace('"CRIT-083-1"', '"CRIT-084-1"')
s = s.replace('"changeset_id": 546', '"changeset_id": 547')
s = s.replace(hashlib.sha256(raw).hexdigest(), "SEED")
spec = json.loads(s)
spec["operations"][2]["fuente_sha256"] = hashlib.sha256(raw).hexdigest()
# recomputar impacto no hace falta: los nodos son los mismos; se conserva
spec_p.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec re-emitida:", spec_p.stat().st_size, "B | code", spec["operations"][1]["criteria"][0]["code"],
      "| task cs", spec["operations"][3]["tareas"][0]["changeset_id"])

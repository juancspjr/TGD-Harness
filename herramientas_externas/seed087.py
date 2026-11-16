# -*- coding: utf-8 -*-
"""FIX: sembrar CRIT-087-1 (el criteria_insert de #551 sin contraejemplo) — spec sin motor."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-087-1"] = [
    "EJECUTADO", "tres lados de la guarda (O2_H02_NEGATIVA + O0_DETERMINISMO)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: seed del contraejemplo de CRIT-087-1 (insertado por #551) — CAP-05 por efecto"),
    "operations": [
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-SEED087", "fase": "F22-Q-V8.5",
            "objetivo": "sembrar CRIT-087-1", "estado": "completada", "prioridad": 3,
            "changeset_id": nid, "criterio_completitud": "CAP-05 verde",
            "evidencia": "estado/O2_H02_NEGATIVA.json"}]},
    ],
}
sp = R / "spec_seed087.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-700:])

# -*- coding: utf-8 -*-
"""B1 · quita el drift del propio parche (contract_sync por la puerta) y mide PATTERN limpio."""
import json, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B1_FIX"
def run(a):
    r = subprocess.run([sys.executable, "-B"] + a, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
spec = {"spec_version": "1.0", "expect_hash": gsh,
        "motivo": "F22-Q-V8.5 r3: B1 — re-anclar contratos tras el parche (quita el drift del experimento)",
        "operations": [{"op": "task_upsert", "tareas": [
            {"id": f"B1S-{nid}", "fase": "F22-Q-V8.5", "objetivo": "sync B1", "estado": "completada",
             "changeset_id": nid, "criterio_completitud": "0 drift", "evidencia": "sync"}]}],
        "contract_sync": True}
sp = D / "_b1_sync.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
c1, o1 = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
c2, o2 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
print("sync:", c1, c2, "|", (o2.strip().splitlines()[-1][:100] if o2.strip() else ""))
c3, o3 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
rojos = [l.split()[1] for l in o3.splitlines() if l.startswith("[ROJO]")]
pat = next((o3.splitlines()[i + 1].strip() for i, l in enumerate(o3.splitlines())
            if l.startswith("[ROJO] PATTERN") or l.startswith("[VERDE] PATTERN")), "")
print("rojos:", rojos)
print("PATTERN:", pat[:700])
json.dump({"sync": [c1, c2], "rojos": rojos, "pattern": pat[:900]},
          open(R / "estado" / "B1_LADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

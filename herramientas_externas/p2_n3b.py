# -*- coding: utf-8 -*-
"""P2 · re-arma N3: declarar el modulo SIN mutarlo y con gsh ajeno → solo PROOF_SIN_ESTADO."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "ADV_N3B"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(D), capture_output=True, text=True,
                       timeout=1200, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
spec = {"spec_version": "1.0", "expect_hash": gsh,
        "motivo": f"F22-Q-V8.5 r3: P2 N3-b — declara el modulo sin mutarlo (proof con gsh ajeno)",
        "operations": [{"op": "task_upsert", "tareas": [
            {"id": f"N3B-{nid}", "fase": "F22-Q-V8.5", "objetivo": "N3-b",
             "estado": "completada", "changeset_id": nid}]}],
        "impacto": {"nodos": [], "no_visibles": ["tgd_common.py"], "nodos_transitivos": []},
        "battery_proof": {"bateria": "N3B", "log": "BATTERY_BAT_F.log", "gsh": "1" * 64}}
sp = D / "_n3b.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
cp, outp = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
ca, outa = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
ls = out.splitlines()
det = next((ls[i + 1].strip() for i, l in enumerate(ls) if l.startswith("[ROJO] ADV-POR-CHANGESET")), "")
res = {"preflight": cp, "amend": ca, "changeset": nid if ca == 0 else None,
       "rojo": bool(det), "detalle": det[:300],
       "solo_proof": ("ADV_PROOF_SIN_ESTADO" in det and "ADV_DRIFT_SIN_DECLARACION" not in det)}
(R / "estado" / "ADV_N3B.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

# -*- coding: utf-8 -*-
"""CS2 · reintento (la spec anterior no llego a la puerta): usa el log vivo fresco."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
def gsh():
    x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v
G = gsh()
print("GSH:", G[:16], "| max:", end=" ")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
print(nid - 1)
src = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE1_CS2.log"
shutil.copy2(src, log)
print("proof:", log.stat().st_size, "B | sha", sha(log)[:16], "|",
      src.read_text(encoding='utf-8', errors='ignore').splitlines()[-1][:40])
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
raw = seed_p.read_bytes()
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: LOTE-1 CS2 — fase_heredada retrocede hasta la fase del trabajo (regresion P31) "
               "y seed del contraejemplo de CRIT-079-1"),
    "operations": [
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-CS2", "fase": "F22-Q-V8.5",
            "objetivo": "CS2: reparar fase_heredada y sembrar CRIT-079-1", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "bateria >=74/95, CAP-05 VERDE, N-a/N-b expected==fired",
            "evidencia": "estado/LOTE1_CS2_EVIDENCIA/01_negativas.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "LOTE1_CS2", "log": "BATTERY_LOTE1_CS2.log", "gsh": G,
                      "log_sha256": sha(log)},
}
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
for m in ("tgd_preflight", "tgd_common"):
    sys.modules.pop(m, None)
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec); conn.close()
os.chdir(R)
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
sp = R / "spec_lote1_cs2.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)

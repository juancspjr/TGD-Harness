# -*- coding: utf-8 -*-
"""DET · aplica el changeset de determinismo (ADR-083 + CRIT-083-1) tras la bateria."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "DET"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
ARCH = ["01_Motor_SSoT/tgd_battery.py", "01_Motor_SSoT/tgd_battery_f15.py", "01_Motor_SSoT/tgd_battery_f16.py"]
for rel in ARCH:
    b = R / "custodia" / "backup_det" / rel
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(T / rel, b)
    shutil.copy2(S / rel, T / rel)
    assert sha(T / rel) == sha(S / rel), rel
    print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")
# seed
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-083-1"] = ["EJECUTADO", "negativa WAL: vieja 0 / nueva 10 (DET_NEGATIVA)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16])
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
log = T / "04_Evidencia_Correcciones" / "BATTERY_DET.log"
shutil.copy2(T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log", log)
adr = ("AISLAMIENTO-DEL-OBSERVADOR (ADR-083). Los fixtures de bateria copiaban el taller con "
       "shutil.copytree y EXCLUIAN *.db-wal/*.db-shm: si habia commits en el WAL, la copia nacia "
       "sin ellos y el fixture era NO DETERMINISTA (la misma pregunta daba fired distinto entre "
       "corridas; el orden inverso cambiaba el codigo). (1) La copia de la base se toma con la API "
       "sqlite3.backup (WAL-safe) en tgd_battery._snapshot_db, usada por _copia de tgd_battery, f15 "
       "y f16. (2) Guarda: si el GSH de la copia difiere del de la base, aborta "
       "FIXTURE_BASE_INCONSISTENTE — el fixture no corre sobre estado ajeno. (3) Negativa ejecutada: "
       "base con 10 filas solo en WAL -> copia vieja 0 (pierde hasta la tabla), copia nueva 10. "
       "(4) Cuarta ocurrencia de la clase (defect_log escrito por validate, validate instrumentado, "
       "arbitro inflando el censo, fixture sobre base sucia): la regla es general, no de f11c.")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: DET — copia de fixture WAL-safe (sqlite backup) y guarda de GSH; "
               "criterio AISLAMIENTO-DEL-OBSERVADOR"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-083", "domain": "proceso",
         "title": "Aislamiento del observador: copia de fixture WAL-safe y guarda de GSH",
         "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-083-1", "decision_id": "ADR-083",
            "criterion": ("toda copia de fixture nace de la base con sqlite backup (WAL-safe) y su GSH "
                          "coincide; base sucia -> FIXTURE_BASE_INCONSISTENTE"),
            "severity": "bloqueante", "cotejo": "estado/DET_NEGATIVA.json (vieja 0 / nueva 10)"}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-DET", "fase": "F22-Q-V8.5",
            "objetivo": "determinismo del fixture (WAL-safe + guarda GSH)", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "negativa armada (0 vs 10) + bateria >=74/95",
            "evidencia": "estado/DET_NEGATIVA.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "DET", "log": "BATTERY_DET.log", "gsh": G, "log_sha256": sha(log)},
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
sp = R / "spec_det.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid)
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-800:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-800:])

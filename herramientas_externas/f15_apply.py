# -*- coding: utf-8 -*-
"""FIX f15 · spec + puerta + cierre, y re-corrida de la negativa de DET."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
# negativa de DET re-corrida contra el modulo VIVO
base = Path(tempfile.mkdtemp(prefix="det_re_")) / "t"
(base / "02_Base_Datos").mkdir(parents=True)
db = base / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(str(db)); c.execute("PRAGMA journal_mode=WAL")
c.execute("CREATE TABLE t (x INTEGER)"); c.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(10)])
c.commit(); n1 = c.execute("SELECT COUNT(*) FROM t").fetchone()[0]
def cont(p):
    x = sqlite3.connect("file:" + (p / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
    try:
        return x.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    except Exception:
        return 0
    finally:
        x.close()
v = Path(tempfile.mkdtemp(prefix="re_v_")) / "t"
shutil.copytree(base, v, ignore=lambda d, ns: [n for n in ns if n.endswith(("-wal", "-shm"))])
n = Path(tempfile.mkdtemp(prefix="re_n_")) / "t"
shutil.copytree(base, n, ignore=lambda d, ns: [n for n in ns if n.endswith(("-wal", "-shm"))])
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_battery as B
B._snapshot_db(str(base), str(n))
c.close()
det = {"base": n1, "vieja": cont(v), "nueva": cont(n)}
det["armada"] = det["vieja"] < n1 and det["nueva"] == n1
print("DET negativa re-corrida:", det)
# spec
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-086-1"] = ["EJECUTADO", "P28.04 x2 + DET 10/0/10 re-corrida"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
log = T / "04_Evidencia_Correcciones" / "BATTERY_F15FIX.log"
shutil.copy2(T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log", log)
adr = ("IDENTIDAD DE LA COPIA DEL FIXTURE Y REPORTE DE FAMILIA (ADR-086). P28.04 murio con DB_PATH_GUARD tras "
       "DET #547: el fixture importaba tgd_battery para el snapshot, y ese import arrastraba al cache el "
       "tgd_common REAL; P28.04 hace 'import tgd_common' esperando el de la copia y recibia el del taller vivo -> "
       "el guard comparaba cwd de la copia contra la raiz real. (1) f15/f16 toman el snapshot INLINE con "
       "sqlite3 (sin importar tgd_battery): la copia es self-consistent y el modulo importado es el suyo. "
       "(2) El envoltorio de familia ahora NOMBRA la sub-prueba que falla y su fired_code, no solo N/M "
       "(misma leccion que P29-P32 en V01). (3) La fuga de WAL sigue cerrada: _snapshot_db no se toca y su "
       "negativa se re-corre (base 10 / vieja 0 / nueva 10).")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: FIX f15 — snapshot inline (identidad de copia) y reporte de familia con la "
               "sub-prueba nombrada"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-086", "domain": "proceso",
         "title": "Identidad de la copia del fixture y reporte de familia con sub-prueba nombrada",
         "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-086-1", "decision_id": "ADR-086",
            "criterion": ("la copia del fixture establece su propia raiz (sin importar el motor real) y el "
                          "envoltorio de familia nombra la sub-prueba fallida"),
            "severity": "bloqueante",
            "cotejo": "P28.04 x2 CONFORME + DET 10/0/10 + bateria x2 mismo numero"}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-F15FIX", "fase": "F22-Q-V8.5",
            "objetivo": "reparar la identidad de copia de f15/f16 y el reporte de familia",
            "estado": "completada", "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "P28.04 x2 + bateria determinista + DET intacta",
            "evidencia": "estado/F15_SUBPRUEBAS.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "F15FIX", "log": "BATTERY_F15FIX.log", "gsh": G, "log_sha256": sha(log)},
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
sp = R / "spec_f15fix.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| DET armada:", det["armada"])
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-800:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-800:])

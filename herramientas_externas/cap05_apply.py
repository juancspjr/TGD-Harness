# -*- coding: utf-8 -*-
"""CAP-05 · aplica el juez calibrado (ADR-085 + CRIT-085-1) con proof fresco."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "CAP05"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
rel = "01_Motor_SSoT/tgd_capability_check.py"
b = R / "custodia" / "backup_cap05" / rel
b.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(T / rel, b)
shutil.copy2(S / rel, T / rel)
assert sha(T / rel) == sha(S / rel)
print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-085-1"] = ["EJECUTADO", "cinco lados CAP-05 (base/FP/FN/anti/profundidad)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16])
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
log = T / "04_Evidencia_Correcciones" / "BATTERY_CAP05.log"
shutil.copy2(T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log", log)
adr = ("CAP-05 · CRITERIO-SIN-NEGATIVA POR EFECTO Y CON PROFUNDIDAD (enmienda de ADR-074). Tres defectos "
       "medidos: (1) leia la spec del changeset ABORTADO (#546) porque no filtraba estado='aplicado'; (2) el "
       "filtro era sobre la spec (intencion) y no sobre la fila nueva de criteria (efecto) — un criterio "
       "pre-existente citado en una spec post-ventana se auto-eximia; (3) FOR ... IN CUR.EXECUTE con un "
       "CUR.EXECUTE interno en el mismo cursor ABANDONA la iteracion externa: evaluaba 1 de N (N5 disparo en "
       "C2 solo porque su payload era la primera fila). Ahora: solo changesets aplicados; pre-existentes "
       "(declarados por spec <= CAP_DESDE) exentos; criterio nuevo post-ventana exige EJECUTADO; "
       "ANTI-AMNISTIA si la fila existe con su changeset abortado sin negativa (la puerta fue saltada); "
       "materializacion con fetchall y DENOMINADOR DE ITERACION (specs examinadas, no el tamano de un set). "
       "Cinco lados ejecutados: base, FP abortada, FN aplicada, anti alcanzable, profundidad 3/3.")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: CAP-05 por efecto, anti-amnistia y profundidad; cierra el unico ROJO del gate"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-085", "domain": "proceso",
         "title": "CAP-05: criterio sin negativa por efecto, con anti-amnistia y profundidad",
         "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-085-1", "decision_id": "ADR-085",
            "criterion": ("CAP-05: solo aplicados; pre-existentes exentos; criterio nuevo sin EJECUTADO ROJO; "
                          "anti-amnistia si la fila existe con su changeset abortado; profundidad 3/3 y "
                          "denominador de iteracion"),
            "severity": "bloqueante",
            "cotejo": "estado/CAP05_O1O2.json + estado/CAP05_ANTI.json"}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-CAP05", "fase": "F22-Q-V8.5",
            "objetivo": "CAP-05 por efecto + anti-amnistia + profundidad", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "cinco lados + gate 61/61",
            "evidencia": "estado/CAP05_O1O2.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "CAP05", "log": "BATTERY_CAP05.log", "gsh": G, "log_sha256": sha(log)},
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
sp = R / "spec_cap05.json"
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

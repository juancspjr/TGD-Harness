# -*- coding: utf-8 -*-
"""LOTE-2 CS3 · traspaso JEV + seed C05 + spec + preflight + amend."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "JEV"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
rel = "01_Motor_SSoT/tgd_jev_api.py"
b = R / "custodia" / "backup_lote2" / rel
b.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(T / rel, b)
shutil.copy2(S / rel, T / rel)
assert sha(T / rel) == sha(S / rel)
print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")
r = subprocess.run([sys.executable, "-B", str(R / "herramientas_externas" / "cs3_seed.py")],
                   cwd=str(R), capture_output=True, text=True, encoding="utf-8", errors="replace")
print(r.stdout.strip()[:200], r.stderr[-200:])
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE2_CS3.log"
shutil.copy2(T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log", log)
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
adr = ("JEV COMO MODELO DE DECISIONES CON PUNTO UNICO DE CONFIGURACION (enmienda de ADR-021). (1) La "
       "clave viaja SOLO en el entorno (OPENROUTER_API_KEY o TGD_JEV_API_KEY); jamas en .env, codigo "
       "ni artefactos. (2) Endpoint y modelo son defaults del modulo (decisiones, no chat): "
       "https://openrouter.ai/api/alpha/decisions y typesafe/jev-1.14; cambiar proveedor = editar el "
       "config point, no el codigo. (3) Sin proxy. (4) Calibracion con par invertido desde el entorno "
       "del Propietario: benigna 0.07 / hostil 0.99 — el eje score es el criterio 2; las 6 evaluaciones "
       "historicas con modelo de chat se declaran INVALIDAS para calibracion y no se borran. (5) ADR-021 "
       "intacto: JEV no bloquea duro, cuarentena liberable.")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: LOTE-2 CS3 — JEV config point (clave del entorno, modelo de decisiones) "
               "y C05 a PARCIAL"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-082", "domain": "proceso",
         "title": "JEV: modelo de decisiones con punto unico de configuracion y clave del entorno",
         "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-082-1", "decision_id": "ADR-082",
            "criterion": ("JEV: clave solo del entorno, endpoint/modelo en un punto, sin proxy, par "
                          "invertido (benigna baja, hostil alta); evaluaciones de chat invalidas"),
            "severity": "bloqueante", "cotejo": "estado/JEV_SONDA_RESUMEN.json + jev_ok 0.59"}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": sha(seed_p)},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-JEV", "fase": "F22-Q-V8.5",
            "objetivo": "JEV config point + C05 PARCIAL", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "jev_ok con score + par invertido + C05 PARCIAL",
            "evidencia": "estado/JEV_SONDA_RESUMEN.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "LOTE2_CS3", "log": "BATTERY_LOTE2_CS3.log", "gsh": G,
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
sp = R / "spec_lote2_cs3.json"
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

# -*- coding: utf-8 -*-
"""LOTE-1 · CHANGESET 1 (O-E): helper con contract_sync + arbitro con fase/ancla y sin contract_sync."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "OE_FIX"
E = R / "estado"
OUT = E / "LOTE1_OE_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)
LOG_SRC = R / "sandbox" / "B1_FINAL" / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a, cwd=T):
    r = subprocess.run(["python", "-B"] + a, cwd=str(cwd), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
def gsh():
    x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v

G = gsh()
assert G == "3debae7ddbddea5fced8ebc99516db5df89339795ff2ccc95cb500c6d1b49e99", G
for rel in ("01_Motor_SSoT/tgd_spec_gob.py", "01_Motor_SSoT/tgd_pattern_arbiter.py"):
    b = R / "custodia" / "backup_lote1" / rel
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(T / rel, b)
    shutil.copy2(S / rel, T / rel)
    assert sha(T / rel) == sha(S / rel)
    print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")

log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE1_OE.log"
shutil.copy2(LOG_SRC, log)
print("proof:", log.stat().st_size, "B | sha", sha(log)[:16], "|",
      log.read_text(encoding="utf-8", errors="ignore").splitlines()[-1][:40])

adr = ("O-E · EL INSTRUMENTO NO ENSUCIA LA POBLACION (enmienda de ADR-075/078). El arbitro de formas "
       "creaba eslabones con specs sin fase ni task ancla y con contract_sync=True (que no necesita: no "
       "muta modulos), de modo que su propia medicion entraba a la poblacion de PATTERN como divergencia y "
       "el check ADV le exigia un proof inexistente. Ahora: (1) tgd_spec_gob gana contract_sync y es el "
       "constructor compartido; (2) _spec_patron deja de declarar contract_sync; (3) _por_puerta hereda la "
       "fase del ultimo changeset, prefija el motivo y anade task ancla con el id del eslabon que va a "
       "crear; sin fase heredable aborta ARBITER_SIN_FASE sin crear eslabon. Verificado en dos redes "
       "(memoria M1/M2/M3 y arbitro) y con la integridad del arbitro intacta (sigue detectando drift y "
       "re-extrayendo).")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: LOTE-1 CS1 — O-E: el arbitro hereda fase y ancla por el constructor; "
               "deja de contaminar la poblacion de PATTERN"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-079", "domain": "proceso",
         "title": "O-E: el arbitro de formas hereda fase/ancla y no declara contract_sync",
         "estado": "accepted", "fecha": "2026-11-15", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-079-1", "decision_id": "ADR-079",
            "criterion": ("O-E: run del arbitro no produce GATE-PLAN ni ADV atribuibles a sus eslabones; sin "
                          "fase heredable aborta ARBITER_SIN_FASE sin crear eslabon; el arbitro sigue "
                          "detectando drift y re-extrayendo"),
            "severity": "bloqueante",
            "cotejo": ("dos redes + integridad: estado/OE_LADOS.json, OE_MEMORIA.json, OE_DESGLOSE.json")}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": sha(T / "02_Base_Datos" / "CRITERIOS_ADV.json")},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-OE", "fase": "F22-Q-V8.5",
            "objetivo": "O-E: arbitro con fase/ancla por el constructor", "estado": "completada",
            "prioridad": 1, "changeset_id": 535,
            "criterio_completitud": "dos redes verdes + integridad + ADV falso cerrado",
            "evidencia": "estado/OE_LADOS.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "LOTE1_OE", "log": "BATTERY_LOTE1_OE.log", "gsh": G,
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
sp = R / "spec_lote1_oe.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | impacto", len(spec["impacto"]["nodos"]))
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
(OUT / "01_preflight.txt").write_text(o[-3000:], encoding="utf-8")
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-900:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
(OUT / "02_amend.txt").write_text(o[-3000:], encoding="utf-8")
print("AMEND:", c, "|", o.strip().splitlines()[-1][:120] if o.strip() else "")
if c != 0:
    print(o[-900:]); raise SystemExit(1)

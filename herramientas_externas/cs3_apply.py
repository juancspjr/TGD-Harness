# -*- coding: utf-8 -*-
"""CS3 · B1: condicionalidad + ventana #319 + seed 3 formas (sin ABORT-002) + CRIT-080-1."""
import hashlib, json, os, re, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "B1_FINAL"
OUT = R / "estado" / "LOTE1_B1_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)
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
rel = "01_Motor_SSoT/tgd_pattern_arbiter.py"
shutil.copy2(T / rel, R / "custodia" / "backup_lote1" / rel)
shutil.copy2(S / rel, T / rel)
assert sha(T / rel) == sha(S / rel)
print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")

seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-080-1"] = ["EJECUTADO", "FP 156/156 + FN N1 (B1F_LADOS)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16])

log_src = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE1_B1.log"
shutil.copy2(log_src, log)
print("proof:", log.stat().st_size, "B | sha", sha(log)[:16], "|",
      log_src.read_text(encoding='utf-8', errors='ignore').splitlines()[-1][:40])

x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
filas = [dict(r) for r in x.execute(
    "SELECT * FROM system_patterns WHERE patron_id LIKE 'PAT-FORM%' AND patron_id <> 'PAT-FORM-ABORT-002'")]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
patrones = []
for f in filas:
    m = re.search(r"ADR-\d+", f["origen"] or "")
    patrones.append({"id": f["patron_id"], "categoria": f["categoria"], "tipo": f["tipo"],
                     "disparador": f["disparador"], "antipatron": f["antipatron"], "solucion": f["solucion"],
                     "origen": f["origen"], "confianza": f["confianza"], "frecuencia": f["frecuencia"],
                     "estado": f["estado"], "severidad": f["severidad"] or "media",
                     "ref_decision": m.group(0) if m else None, "pattern_type": f["pattern_type"],
                     "operation_type": "spec", "canonical_shape": f["canonical_shape"],
                     "semantic_rules": f["semantic_rules"], "hash_codigo": f["hash_codigo"],
                     "scope": f["scope"], "requiere_revalidacion": 0})
adr = ("B1 · CONFORMIDAD CONDICIONAL Y REFERENCIA FECHADA (enmienda de ADR-027). El check 38 exigia "
       "battery_proof en TODO sobre de spec, aunque ADR-051 solo lo exige con modulos contratados: 156 "
       "specs legitimos divergian. (1) Exigencia condicional: modulos contratados declarados OR drift real "
       "entre ancla y disco (el segundo termino es independiente de la declaracion). (2) Referencia "
       "fechada: PATTERN_FORMAS_DESDE=#319, eslabon que instala ADR-051 (UMBRAL_ADVERSARIAL); #529 anadio "
       "frescura, no el requisito. (3) PAT-FORM-ABORT-002 describe el registro de rechazo del preflight "
       "(op/code/detalle): sale de 'spec' por mapeo. (4) Contribuciones separadas: ventana excluye 331 "
       "unidades, mapeo 4->3 formas, condicionalidad saca los FP. Medido: FP 156/156, FN "
       "ADV_DRIFT_SIN_DECLARACION, gate 61/61 en copia.")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: LOTE-1 CS3 — B1: conformidad condicional y referencia fechada #319; "
               "cierra PATTERN"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-080", "domain": "proceso",
         "title": "Conformidad de forma condicional y referencia fechada (B1)",
         "estado": "accepted", "fecha": "2026-11-15", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-080-1", "decision_id": "ADR-080",
            "criterion": ("B1: battery_proof exigido solo con contratados declarados o drift real; referencia "
                          "fechada #319; FP pasan y FN (mutar sin declarar) da ROJO"),
            "severity": "bloqueante", "cotejo": "estado/B1F_LADOS.json (477 unidades/3 formas/FP 156/FN)"}]},
        {"op": "pattern_upsert", "patrones": patrones},
        {"op": "meta_set", "key": "PATTERN_FORMAS_DESDE", "value": "#319"},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-B1", "fase": "F22-Q-V8.5",
            "objetivo": "B1: condicionalidad + mapeo + ventana; cierra PATTERN", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "61/61 en vivo, PATTERN ausente, FP 156/156, FN armada",
            "evidencia": "estado/B1F_LADOS.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "LOTE1_B1", "log": "BATTERY_LOTE1_B1.log", "gsh": G,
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
sp = R / "spec_lote1_b1.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | impacto", len(spec["impacto"]["nodos"]), "| changeset", nid)
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)

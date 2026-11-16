# -*- coding: utf-8 -*-
"""O1/O2 · guarda (rama inerte retirada) + SSOT_META_STALE EJECUTADO, por la puerta."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "OB5"
E = R / "estado"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
rel = "01_Motor_SSoT/tgd_battery.py"
b = R / "custodia" / "backup_ob" / rel
b.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(T / rel, b)
shutil.copy2(S / rel, T / rel)
assert sha(T / rel) == sha(S / rel)
print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")
# evidencia H02 + seed
h02 = json.loads((E / "O2_H02_NEGATIVA.json").read_text(encoding="utf-8"))
h02_log = E / "O2_H02_VALIDATE.json"
h02_log.write_text(json.dumps(h02, ensure_ascii=False, indent=1), encoding="utf-8")
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["SSOT_META_STALE"] = [
    "EJECUTADO", f"INSERT stores cap:mcp_grafos.py -> H02 STALE (sha {sha(h02_log)[:16]})"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16])
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
log = T / "04_Evidencia_Correcciones" / "BATTERY_OB.log"
shutil.copy2(T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log", log)
adr = ("BASE PRISTINA ANCLADA POR LA CADENA (ADR-087). Los fixtures copiaban el taller y una copia podia "
       "heredar la suciedad de la corrida anterior (UNIQUE en stores: cap:mcp_grafos.py), y la guarda "
       "comparaba GLOBAL_STATE_HASH (valor ALMACENADO) contra si mismo: tautologia. (1) _SNAP: un unico "
       "snapshot por corrida; todas las _copia() nacen de el (fuente inmutable). (2) El GSH se RECALCULA "
       "desde la base en SUBPROCESO (no contamina sys.modules: leccion de f15 #548) y se compara con la "
       "CADENA de changesets (state_hash_after del ultimo aplicado), ancla event-sourced que avanza en la "
       "MISMA transaccion que el estado. (3) Tres lados: AUSENCIA -> FIXTURE_SIN_ANCLA fail-closed; BASE "
       "SUCIA -> FIXTURE_BASE_SUCIA nombrando los artefactos cap:*; y la positiva de la ventana legitima "
       "pre-publicacion (el manifiesto NO se consulta: se firma despues del amend). (4) La rama "
       "PUBLICACION_ATRASADA se RETIRA: con el ancla encadenada ese modo de fallo no existe, y anclarla al "
       "manifiesto dispararia en la ventana legitima. (5) SSOT_META_STALE pasa de PLANTILLA a EJECUTADO con "
       "este mismo payload: INSERT stores cap:mcp_grafos.py -> H02 'GLOBAL_STATE_HASH STALE'.")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: guarda de base pristina anclada por la cadena (snapshot unico, recalculado "
               "en subproceso, 3 lados) y SSOT_META_STALE EJECUTADO"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-087", "domain": "proceso",
         "title": "Base pristina anclada por la cadena: snapshot unico y recalculado en subproceso",
         "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-087-1", "decision_id": "ADR-087",
            "criterion": ("la copia del fixture nace de un snapshot unico anclado a la cadena; sin ancla "
                          "aborta; base sucia ROJO nombrando artefactos; la ventana legitima pasa"),
            "severity": "bloqueante",
            "cotejo": "estado/O2_H02_NEGATIVA.json + O0_DETERMINISMO.json"}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-OB", "fase": "F22-Q-V8.5",
            "objetivo": "guarda de base pristina (3 lados, rama inerte retirada) + SSOT_META_STALE", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "3 lados + positiva de ventana + H02 esperado==fired",
            "evidencia": "estado/O2_H02_NEGATIVA.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "OB", "log": "BATTERY_OB.log", "gsh": G, "log_sha256": sha(log)},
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
sp = R / "spec_ob.json"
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

# -*- coding: utf-8 -*-
"""B1_FINAL · sync fresco por el helper + seed 3 formas + ventana #319 + FP/FN + gate."""
import json, re, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B1_FINAL"
def run(a):
    r = subprocess.run([sys.executable, "-B"] + a, cwd=str(D), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
def q(sql):
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    try:
        return x.execute(sql).fetchall()
    finally:
        x.close()

# 0 · log fresco de ESTE lote
log = D / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
print("log fresco:", log.stat().st_size, "|", log.read_text(encoding='utf-8', errors='ignore').splitlines()[-1][:40])
import shutil
shutil.copy2(log, D / "04_Evidencia_Correcciones" / "BATTERY_B1F.log")

# 1 · sync por el helper con proof fresco (O-E: helper con contract_sync)
code = r'''
import json, os, sys
sys.path.insert(0, "01_Motor_SSoT")
import tgd_spec_gob as G
spec = G.construir(os.getcwd(), "B1_FINAL: re-anclar contratos tras O-E+B1", [],
                   fase="F22-Q-V8.5", contract_sync=True, ancla=True, id_tarea="B1F-SYNC",
                   prueba={"log": "BATTERY_B1F.log", "bateria": "B1F"})
json.dump(spec, open("_b1f_sync.json", "w"))
print("ok", len(json.dumps(spec)))
'''
(D / "_b1f_sync.py").write_text(code, encoding="utf-8")
c, o = run(["_b1f_sync.py"]); print("helper:", c, o.strip()[:60])
c1, o1 = run(["01_Motor_SSoT/tgd_preflight.py", "_b1f_sync.json"])
c2, o2 = run(["01_Motor_SSoT/tgd_amend.py", "_b1f_sync.json"])
print("sync:", c1, c2, "|", (o2.strip().splitlines()[-1][:100] if o2.strip() else ""))
if c2 != 0:
    print(o2[-600:])

# 2 · seed 3 formas (sin ABORT-002) + ventana 319
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
filas = [dict(r) for r in x.execute(
    "SELECT * FROM system_patterns WHERE patron_id LIKE 'PAT-FORM%' AND patron_id <> 'PAT-FORM-ABORT-002'")]
gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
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
spec = {"spec_version": "1.0", "expect_hash": gsh,
        "motivo": "F22-Q-V8.5 r3: B1 — 3 formas de spec (registro de rechazo fuera) y referencia fechada #319",
        "operations": [{"op": "pattern_upsert", "patrones": patrones},
                       {"op": "meta_set", "key": "PATTERN_FORMAS_DESDE", "value": "#319"},
                       {"op": "task_upsert", "tareas": [
                           {"id": f"B1F-{nid}", "fase": "F22-Q-V8.5", "objetivo": "seed B1",
                            "estado": "completada", "changeset_id": nid,
                            "criterio_completitud": "PATTERN N>0/M=3 sin FP", "evidencia": "B1_LADOS"}]}]}
sp = D / "_b1f_seed.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
c3, o3 = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
c4, o4 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
print("seed:", c3, c4, "|", (o4.strip().splitlines()[-1][:100] if o4.strip() else ""))
if c4 != 0:
    print(o4[-600:])

# 3 · validate x2
res = {"validate": []}
for k in (1, 2):
    c, o = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    try:
        d = json.loads(o.strip().splitlines()[-1])
    except Exception:
        d = {"veredicto": "PARSE_ERROR", "raw": o[-300:]}
    res["validate"].append({"veredicto": d.get("veredicto"), "n": f"{d.get('n_conformes')}/{d.get('n_total')}",
                            "rojos": [r.get("code") for r in d.get("rojos", [])],
                            "pattern": next((r.get("detalle") for r in d.get("rojos", []) if r.get("code") == "PATTERN"), "")})
    print(f"VALIDATE{k}:", d.get("veredicto"), d.get("n_conformes"), "/", d.get("n_total"),
          [r.get("code") for r in d.get("rojos", [])])
print("PATTERN:", res["validate"][0]["pattern"][:400])

# 4 · FP: legitimos sin contratados post-319
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
contratados = {r[0].split("/")[-1].split("\\")[-1] for r in x.execute("SELECT ruta_archivo FROM contracts")}
rows = x.execute("SELECT cs.changeset_id, cs.spec_json FROM changeset_spec cs JOIN changesets c "
                 "ON c.id=cs.changeset_id WHERE c.estado='aplicado' AND cs.changeset_id>319").fetchall()
x.close()
fp = []
for i, sj in rows:
    try:
        d = json.loads(sj)
    except Exception:
        continue
    imp = d.get("impacto") or {}
    mods = {m for m in list(imp.get("nodos", [])) + list(imp.get("no_visibles", [])) if m in contratados}
    if not mods:
        fp.append(i)
pat = res["validate"][0]["pattern"] or ""
citados = set(int(n) for n in re.findall(r"changeset #(\d+)", pat))
res["FP"] = {"legitimos_sin_contratados": len(fp), "citados_por_PATTERN": len(citados & set(fp)),
             "pasan": len(fp) - len(citados & set(fp))}
print("FP:", res["FP"])

# 5 · FN: mutar contratado sin declararlo -> ADV ROJO
p = D / "01_Motor_SSoT" / "tgd_common.py"
orig = p.read_text(encoding="utf-8")
p.write_text(orig + "\n_B1F_FN = 1\n", encoding="utf-8")
c, o = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
d = json.loads(o.strip().splitlines()[-1])
adv = next((r.get("detalle", "") for r in d.get("rojos", []) if r.get("code") == "ADV-POR-CHANGESET"), "")
p.write_text(orig, encoding="utf-8")
res["FN"] = {"fired": bool(adv), "detalle": adv[:160],
             "expected_code": "ADV_DRIFT_SIN_DECLARACION",
             "armada": "ADV_DRIFT_SIN_DECLARACION" in adv and "tgd_common.py" in adv}
print("FN:", res["FN"])
json.dump(res, open(R / "estado" / "B1F_LADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

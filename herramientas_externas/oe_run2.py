# -*- coding: utf-8 -*-
"""O-E · helper con contract_sync + sync del parche + siembra de UNA forma + escanar/revalidar
para ejercitar de verdad el camino del arbitro (fase+ancla) y medir GATE-PLAN/ADV."""
import json, re, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "OE_FIX"

def run(a):
    r = subprocess.run([sys.executable, "-B"] + a, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

# 1 · el helper gana contract_sync (antes de calcular impacto)
H = D / "01_Motor_SSoT" / "tgd_spec_gob.py"
s = H.read_text(encoding="utf-8")
if "contract_sync=False" not in s:
    s = s.replace("def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None):",
                  "def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None, "
                  "contract_sync=False):")
    s = s.replace('    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops}',
                  '    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops}\n'
                  '    if contract_sync:\n        spec["contract_sync"] = True')
    H.write_text(s, encoding="utf-8")
print("helper contract_sync:", "contract_sync=False" in H.read_text(encoding="utf-8"))

# 2 · sync del parche USANDO el constructor (dogfooding)
code = r'''
import json, os, sys
sys.path.insert(0, "01_Motor_SSoT")
import tgd_spec_gob as G
spec = G.construir(os.getcwd(), "re-anclar contratos tras el parche de O-E", [],
                   fase="F22-Q-V8.5", contract_sync=True, ancla=True, id_tarea="OE-SYNC",
                   prueba={"log": "BATTERY_INSTR.log", "bateria": "OE"})
json.dump(spec, open("_oe_sync.json", "w"))
print("spec:", len(json.dumps(spec)))
'''
(D / "_oe_sync.py").write_text(code, encoding="utf-8")
c0, o0 = run(["_oe_sync.py"])
print("construir:", c0, o0.strip()[:80])
c1, o1 = run(["01_Motor_SSoT/tgd_preflight.py", "_oe_sync.json"])
c2, o2 = run(["01_Motor_SSoT/tgd_amend.py", "_oe_sync.json"])
print("sync preflight/amend:", c1, c2, "|", (o2.strip().splitlines()[-1][:100] if o2.strip() else ""))

# 3 · sembrar UNA forma con hash deliberadamente viejo para que escanar/revalidar actúen
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
f = dict(x.execute("SELECT * FROM system_patterns WHERE patron_id='PAT-FORM-CHAIN-001'").fetchone())
gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
x.close()
f.update({"operation_type": "spec", "hash_codigo": "0" * 64})
op = {"op": "pattern_upsert", "patrones": [{k: f[k] for k in (
    "patron_id", "categoria", "tipo", "disparador", "antipatron", "solucion", "origen", "confianza",
    "frecuencia", "estado", "severidad", "pattern_type", "operation_type", "canonical_shape",
    "semantic_rules", "hash_codigo", "scope", "requiere_revalidacion")}, ]}
op["patrones"][0]["id"] = f["patron_id"]
op["patrones"][0]["ref_decision"] = "ADR-027"
spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": "F22-Q-V8.5 r3: O-E — sembrar 1 forma con hash viejo",
        "operations": [op, {"op": "task_upsert", "tareas": [
            {"id": "OE-SEED", "fase": "F22-Q-V8.5", "objetivo": "seed O-E", "estado": "completada",
             "changeset_id": 0, "criterio_completitud": "sembrada", "evidencia": "OE"}]}]}
sp = D / "_oe_seed.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
# el task ancla necesita el id real: se parchea tras saberlo
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0)+1 FROM changesets").fetchone()[0]
x.close()
spec["operations"][1]["tareas"][0]["changeset_id"] = nid
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
c3, o3 = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
c4, o4 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
print("seed preflight/amend:", c3, c4, "|", (o4.strip().splitlines()[-1][:100] if o4.strip() else ""))

# 4 · ejercitar el camino del arbitro
c5, o5 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"])
c6, o6 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"])
print("escanar:", c5, o5.strip().splitlines()[-1][:100] if o5.strip() else "")
print("revalidar:", c6, o6.strip().splitlines()[-1][:100] if o6.strip() else "")
c7, o7 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
ls = o7.splitlines()
rojos = [l.split()[1] for l in ls if l.startswith("[ROJO]")]
gp = next((ls[i + 1].strip() for i, l in enumerate(ls) if l.startswith("[ROJO] GATE-PLAN")), "VERDE")
adv = next((ls[i + 1].strip() for i, l in enumerate(ls) if l.startswith("[ROJO] ADV-POR-CHANGESET")), "VERDE")
print("rojos:", rojos)
print("GATE-PLAN:", gp[:180])
print("ADV:", adv[:180])
json.dump({"sync": [c1, c2], "seed": [c3, c4], "escanar": [c5, o5.strip()[-160:]],
           "revalidar": [c6, o6.strip()[-160:]], "rojos": rojos, "gate_plan": gp[:220],
           "adv": adv[:220]}, open(R / "estado" / "OE_LADOS.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# -*- coding: utf-8 -*-
"""B1 · siembra 3 formas (sin ABORT-002) + PATTERN_FORMAS_DESDE=319 y mide los dos lados."""
import json, re, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B1_FIX"

def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
filas = [dict(r) for r in x.execute(
    "SELECT * FROM system_patterns WHERE patron_id LIKE 'PAT-FORM%' AND patron_id <> 'PAT-FORM-ABORT-002'")]
gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
REF = re.compile(r"ADR-\d+")
patrones = []
for f in filas:
    m = REF.search(f["origen"] or "")
    patrones.append({"id": f["patron_id"], "categoria": f["categoria"], "tipo": f["tipo"],
                     "disparador": f["disparador"], "antipatron": f["antipatron"], "solucion": f["solucion"],
                     "origen": f["origen"], "confianza": f["confianza"], "frecuencia": f["frecuencia"],
                     "estado": f["estado"], "severidad": f["severidad"] or "media",
                     "ref_decision": m.group(0) if m else None, "pattern_type": f["pattern_type"],
                     "operation_type": "spec", "canonical_shape": f["canonical_shape"],
                     "semantic_rules": f["semantic_rules"], "hash_codigo": f["hash_codigo"],
                     "scope": f["scope"], "requiere_revalidacion": 0})
spec = {"spec_version": "1.0", "expect_hash": gsh,
        "motivo": "F22-Q-V8.5 r3: B1 — 3 formas de spec (sin el registro de rechazo) y referencia fechada en #319",
        "operations": [{"op": "pattern_upsert", "patrones": patrones},
                       {"op": "meta_set", "key": "PATTERN_FORMAS_DESDE", "value": "#319"},
                       {"op": "task_upsert", "tareas": [
                           {"id": f"B1-{nid}", "fase": "F22-Q-V8.5", "objetivo": "B1 formas condicionales",
                            "estado": "completada", "changeset_id": nid,
                            "criterio_completitud": "PATTERN con N>0/M>0 y sin falsos positivos",
                            "evidencia": "estado/B1_LADOS.json"}]}]}
sp = D / "_b1_seed.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
c1, o1 = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("preflight:", c1, "|", o1.strip().splitlines()[-1][:100] if o1.strip() else "")
c2, o2 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh]) if c1 == 0 else (1, "")
print("amend:", c2, "|", o2.strip().splitlines()[-1][:120] if o2.strip() else "")
c3, o3 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
rojos = [l.split()[1] for l in o3.splitlines() if l.startswith("[ROJO]")]
pat = next((o3.splitlines()[i + 1].strip() for i, l in enumerate(o3.splitlines())
            if l.startswith("[ROJO] PATTERN") or l.startswith("[VERDE] PATTERN")), "")
lv = next((l for l in o3.splitlines() if l.startswith("[VERDE] PATTERN")), "")
print("rojos:", rojos)
print("PATTERN:", (pat or lv)[:600])
json.dump({"preflight": c1, "amend": c2, "rojos": rojos, "pattern": (pat or lv)[:800]},
          open(R / "estado" / "B1_LADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

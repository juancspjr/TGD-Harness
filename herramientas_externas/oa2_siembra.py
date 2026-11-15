# -*- coding: utf-8 -*-
"""O-A' · MEDICION: sembrar operation_type='spec' en los 4 PAT-FORM-* dentro de una copia
desechable y ver el denominador real de PATTERN (N unidades / M formas / divergencias)."""
import json, os, re, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "PAT_SEED"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
filas = [dict(r) for r in x.execute(
    "SELECT * FROM system_patterns WHERE patron_id LIKE 'PAT-FORM%' AND pattern_type='operation'")]
gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
print("filas PAT-FORM:", [(f["patron_id"], f["operation_type"]) for f in filas])

REF = re.compile(r"ADR-\d+")
patrones = []
for f in filas:
    m = REF.search(f["origen"] or "")
    patrones.append({
        "id": f["patron_id"], "categoria": f["categoria"], "tipo": f["tipo"],
        "disparador": f["disparador"], "antipatron": f["antipatron"], "solucion": f["solucion"],
        "origen": f["origen"], "confianza": f["confianza"], "frecuencia": f["frecuencia"],
        "estado": f["estado"], "severidad": f["severidad"] or "media",
        "ref_decision": m.group(0) if m else None,
        "pattern_type": f["pattern_type"], "operation_type": "spec",  # <- sembrado (derivado del proposal validado)
        "canonical_shape": f["canonical_shape"], "semantic_rules": f["semantic_rules"],
        "hash_codigo": f["hash_codigo"], "scope": f["scope"], "requiere_revalidacion": 0})
spec = {"spec_version": "1.0", "expect_hash": gsh,
        "motivo": "F22-Q-V8.5 r3: O-A' medicion — operation_type='spec' en PAT-FORM-*",
        "operations": [{"op": "pattern_upsert", "patrones": patrones},
                       {"op": "task_upsert", "tareas": [
                           {"id": f"OA-{nid}", "fase": "F22-Q-V8.5", "objetivo": "medicion O-A'",
                            "estado": "completada", "changeset_id": nid}]}]}
sp = D / "_oa_seed.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
c1, o1 = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("preflight:", c1, "|", o1.strip().splitlines()[-1][:110] if o1.strip() else "")
if c1 == 0:
    c2, o2 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend:", c2, "|", o2.strip().splitlines()[-1][:130] if o2.strip() else "")
else:
    print(o1[-500:]); c2 = 1
c3, o3 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
rojos = [l.split()[1] for l in o3.splitlines() if l.startswith("[ROJO]")]
det = next((o3.splitlines()[i + 1].strip() for i, l in enumerate(o3.splitlines())
            if l.startswith("[ROJO] PATTERN") or l.startswith("[VERDE] PATTERN")), "")
res = {"preflight": c1, "amend": c2, "rojos": rojos, "pattern_detalle": det[:600],
       "formas": len(patrones)}
(R / "estado" / "OA2_SIEMBRA_MEDICION.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:900])

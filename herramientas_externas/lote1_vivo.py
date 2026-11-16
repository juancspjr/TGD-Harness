# -*- coding: utf-8 -*-
"""Cierre LOTE-1 en VIVO: FN (N1), FP, checkpoint veraz, gobernador, resguardo."""
import hashlib, json, os, re, sqlite3, subprocess, sys, zipfile, shutil
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
def val():
    c, o = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    for line in reversed(o.splitlines()):
        if line.strip().startswith("{"):
            try:
                return json.loads(line)
            except Exception:
                pass
    return {}
res = {}
# FN · N1 sobre el estado aplicado
p = T / "01_Motor_SSoT" / "tgd_common.py"
orig = p.read_text(encoding="utf-8")
p.write_text(orig + "\n_LOTE1_FN = 1\n", encoding="utf-8")
d = val()
p.write_text(orig, encoding="utf-8")
adv = next((r.get("detalle", "") for r in d.get("rojos", []) if r.get("code") == "ADV-POR-CHANGESET"), "")
res["FN"] = {"expected": "ADV_DRIFT_SIN_DECLARACION", "fired": adv[:160],
             "armada": "ADV_DRIFT_SIN_DECLARACION" in adv and "tgd_common.py" in adv}
print("FN:", res["FN"])
# FP · legítimos sin contratados, post-319
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
contratados = {r[0].split("/")[-1].split("\\")[-1] for r in x.execute("SELECT ruta_archivo FROM contracts")}
rows = x.execute("SELECT cs.changeset_id, cs.spec_json FROM changeset_spec cs JOIN changesets c "
                 "ON c.id=cs.changeset_id WHERE c.estado='aplicado' AND cs.changeset_id>319").fetchall()
x.close()
fp = []
for i, sj in rows:
    try:
        dd = json.loads(sj)
    except Exception:
        continue
    imp = dd.get("impacto") or {}
    if not ({m for m in list(imp.get("nodos", [])) + list(imp.get("no_visibles", [])) if m in contratados}):
        fp.append(i)
d0 = val()
pat = next((r.get("detalle", "") for r in d0.get("rojos", []) if r.get("code") == "PATTERN"), "")
cit = set(int(n) for n in re.findall(r"changeset #(\d+)", pat))
res["FP"] = {"legitimos_sin_contratados": len(fp), "citados": len(cit & set(fp)),
             "pasan": len(fp) - len(cit & set(fp))}
print("FP:", res["FP"])
res["gate"] = {"veredicto": d0.get("veredicto"), "n": f"{d0.get('n_conformes')}/{d0.get('n_total')}",
               "rojos": [r.get("code") for r in d0.get("rojos", [])]}
print("GATE:", res["gate"])
json.dump(res, open(E / "LOTE1_VIVO_LADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

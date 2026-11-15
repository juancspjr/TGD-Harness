# -*- coding: utf-8 -*-
"""ADV · G0: medir el check ADVERSARIAL-VERIFIED contra el estado vivo (mode=ro).
Hipotesis declarada antes de leer: el proof se asocia por EXISTENCIA post-#319,
no por changeset; una mutacion sin bateria propia pasa colgada de una historica."""
import json, re, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
DB = T / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
q = lambda s, *a: c.execute(s, a).fetchall()

res = {}
res["changesets_cols"] = [r[1] for r in c.execute("PRAGMA table_info(changesets)")]
res["spec_cols"] = [r[1] for r in c.execute("PRAGMA table_info(changeset_spec)")]
res["audit_cols"] = [r[1] for r in c.execute("PRAGMA table_info(audit_findings)")]

# 1 · codigo exacto del check
src = (T / "01_Motor_SSoT" / "tgd_diagnostic_check.py").read_text(encoding="utf-8").splitlines()
i0 = next(i for i, l in enumerate(src) if l.startswith("def check_adversarial_verified"))
i1 = next(i for i in range(i0 + 1, len(src)) if src[i].startswith("def "))
codigo = src[i0:i1]
res["check"] = {"lineas": [i0 + 1, i1], "sql": [l.strip() for l in codigo if "SELECT" in l or "FROM " in l],
                "umbral": next((l.strip() for l in src if l.startswith("UMBRAL_ADVERSARIAL")), None)}

# 2 · como se enlaza hoy
res["proofs_con_gsh"] = 0
res["proofs_con_changeset"] = 0
res["proofs_total"] = 0

contratados = {Path(r["ruta_archivo"]).name for r in q("SELECT ruta_archivo FROM contracts")}
aplicados = {r[0] for r in q("SELECT id FROM changesets WHERE estado='aplicado'")}
shb = {r[0]: r[1] for r in q("SELECT id, state_hash_before FROM changesets")}
shb = {r[0]: r[1] for r in q("SELECT id, state_hash_before FROM changesets")}

filas = []
for r in q("SELECT changeset_id, spec_json FROM changeset_spec"):
    cid, sj = r[0], r[1]
    try:
        s = json.loads(sj)
    except Exception:
        continue
    imp = s.get("impacto") or {}
    mods = {x for x in list(imp.get("nodos", [])) + list(imp.get("no_visibles", [])) if x in contratados}
    bp = s.get("battery_proof")
    if isinstance(bp, dict):
        res["proofs_total"] += 1
        if bp.get("gsh"):
            res["proofs_con_gsh"] += 1
        if bp.get("changeset_id"):
            res["proofs_con_changeset"] += 1
    n_find = c.execute("SELECT COUNT(*) FROM audit_findings WHERE tipo='test' AND "
                       "(objetivo LIKE ? OR hipotesis LIKE ? OR resultado LIKE ? OR comando LIKE ?)",
                       (f"%#{cid}%",) * 4).fetchone()[0]
    if mods:
        filas.append({"changeset": cid, "aplicado": cid in aplicados, "n_mods": len(mods),
                      "tiene_proof": bool(bp), "proof_gsh": (bp or {}).get("gsh") if isinstance(bp, dict) else None,
                      "proof_log": (bp or {}).get("log") if isinstance(bp, dict) else None,
                      "findings_test": n_find, "state_hash_before": shb.get(cid)})

post = [f for f in filas if f["aplicado"] and f["changeset"] >= 319]
res["con_drift_post319"] = len(post)
res["con_proof_propio"] = sum(1 for f in post if f["tiene_proof"])
res["con_finding_test"] = sum(1 for f in post if f["findings_test"] > 0)
res["con_proof_gsh"] = sum(1 for f in post if f["proof_gsh"])
res["proof_gsh_igual_state_hash_before"] = sum(
    1 for f in post if f["proof_gsh"] and f["proof_gsh"] == f["state_hash_before"])
res["sin_proof"] = [f["changeset"] for f in post if not f["tiene_proof"]]
res["sin_finding"] = [f["changeset"] for f in post if not f["findings_test"]]
res["ejemplos"] = post[-4:]
res["ventana_actual"] = q("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")[0][0]
res["schema"] = q("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'")[0][0]
res["cambiosets_totales"] = q("SELECT COUNT(*) FROM changesets")[0][0]
res["aplicados"] = len(aplicados)
c.close()
(R / "estado" / "ADV_G0_MEDICION.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("changesets cols:", res["changesets_cols"])
print("check: lineas", res["check"]["lineas"], "|", res["check"]["umbral"])
print("post-319 con drift declarado:", res["con_drift_post319"], "| con proof:", res["con_proof_propio"],
      "| con finding test:", res["con_finding_test"], "| proof con gsh:", res["con_proof_gsh"])
print("proofs totales:", res["proofs_total"], "| con gsh:", res["proofs_con_gsh"],
      "| con changeset_id:", res["proofs_con_changeset"])
print("sin proof:", res["sin_proof"][:12], "…" if len(res["sin_proof"]) > 12 else "",
      "| total", len(res["sin_proof"]))
print("sin finding:", res["sin_finding"][:12], "…" if len(res["sin_finding"]) > 12 else "",
      "| total", len(res["sin_finding"]))
print("ejemplo:", json.dumps(res["ejemplos"][-1], ensure_ascii=False))

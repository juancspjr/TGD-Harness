# -*- coding: utf-8 -*-
"""B1_FINAL paso 3: revalidar (hash), hallazgo de #535, republicar y medir los dos lados."""
import json, os, re, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B1_FINAL"
def run(a):
    r = subprocess.run([sys.executable, "-B"] + a, cwd=str(D), capture_output=True, text=True,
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
    return {"veredicto": "PARSE_ERROR", "raw": o[-300:]}

c1, o1 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"])
c2, o2 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"])
print("arbiter:", c1, c2, "|", o2.strip().splitlines()[-1][:120] if o2.strip() else "")

# hallazgo test para #535 (el sync)
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
for m in ("tgd_audit", "tgd_common", "tgd_telemetry"):
    sys.modules.pop(m, None)
import tgd_audit as A
import hashlib
log = D / "04_Evidencia_Correcciones" / "BATTERY_B1F.log"
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "B1_FINAL: sync + formas")
A.registrar_hallazgo(sid, "TEST-B1F-535", "test", "bateria del lote B1_FINAL cubre el changeset #535",
                     "si O-E/B1 rompen el motor, la bateria debe caer bajo 69/95",
                     "pruebas_activas() en sandbox/B1_FINAL", hashlib.sha256(log.read_bytes()).hexdigest(),
                     "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_B1F.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("finding #535 registrado")
for a in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_manifest.py"]):
    c, o = run(a)
    print(a[0].split("/")[-1], c, "|", o.strip().splitlines()[-1][:70] if o.strip() else "")
res = {"validate": []}
for k in (1, 2):
    d = val()
    det = next((r.get("detalle") for r in d.get("rojos", []) if r.get("code") == "PATTERN"), "")
    res["validate"].append({"veredicto": d.get("veredicto"), "n": f"{d.get('n_conformes')}/{d.get('n_total')}",
                            "rojos": [r.get("code") for r in d.get("rojos", [])], "pattern": det})
    print(f"VALIDATE{k}:", d.get("veredicto"), d.get("n_conformes"), "/", d.get("n_total"),
          [r.get("code") for r in d.get("rojos", [])])
print("PATTERN:", (res["validate"][0]["pattern"] or "(VERDE)")[:350])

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
cit = set(int(n) for n in re.findall(r"changeset #(\d+)", pat))
res["FP"] = {"legitimos_sin_contratados": len(fp), "citados": len(cit & set(fp)),
             "pasan": len(fp) - len(cit & set(fp))}
print("FP:", res["FP"])
p = D / "01_Motor_SSoT" / "tgd_common.py"
orig = p.read_text(encoding="utf-8")
p.write_text(orig + "\n_FN = 1\n", encoding="utf-8")
d = val()
adv = next((r.get("detalle", "") for r in d.get("rojos", []) if r.get("code") == "ADV-POR-CHANGESET"), "")
p.write_text(orig, encoding="utf-8")
res["FN"] = {"expected_code": "ADV_DRIFT_SIN_DECLARACION", "detalle": adv[:160],
             "armada": "ADV_DRIFT_SIN_DECLARACION" in adv and "tgd_common.py" in adv}
print("FN:", res["FN"])
json.dump(res, open(R / "estado" / "B1F_LADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

import sqlite3, hashlib, pathlib, json, datetime

R   = pathlib.Path(r"C:\Users\juancarlos\TGD\taller")
EST = pathlib.Path(r"C:\Users\juancarlos\TGD\estado")
SANDBOX = [R.parent / "sandbox" / d for d in ("C2_lote", "C2_probe", "C2_fix_d2")]
DB  = R / "02_Base_Datos" / "tgd_core.db"

res = {"ts": datetime.datetime.now().isoformat()}

c = sqlite3.connect("file:" + DB.as_posix() + "?mode=ro", uri=True)
q = lambda s, *a: c.execute(s, a).fetchall()
m = lambda k: (q("SELECT value FROM ssot_meta WHERE key=?", k) or [[None]])[0][0]

res["GSH"]        = m("GLOBAL_STATE_HASH")
res["eslabones"]  = q("SELECT COUNT(*), SUM(estado='aplicado'), SUM(estado='abortado') FROM changesets")[0]
res["contracts"]  = q("SELECT COUNT(*) FROM contracts")[0][0]
res["criteria"]   = q("SELECT COUNT(*) FROM criteria")[0][0]
res["capabilities"] = q("SELECT COUNT(*) FROM capabilities")[0][0]
res["decisions"]  = q("SELECT COUNT(*) FROM decisions")[0][0]
res["deudas_abiertas"] = q("SELECT COUNT(*) FROM debts WHERE estado IN ('declarada','revisada')")[0][0]
res["schema"]     = m("SCHEMA_VERSION")
res["TECHO_AMEND"] = m("TECHO_AMEND")
res["CAP_DESDE"]  = m("CAPACIDADES_SIN_NEGATIVA_DESDE")
c.close()

FILES = [
    "01_Motor_SSoT/tgd_capability_check.py",
    "01_Motor_SSoT/tgd_capability_registry.py",
    "01_Motor_SSoT/tgd_diagnostic_check.py",
    "01_Motor_SSoT/tgd_telemetry.py",
    "01_Motor_SSoT/tgd_amend.py",
    "01_Motor_SSoT/tgd_validate.py",
    "01_Motor_SSoT/tgd_common.py",
    "01_Motor_SSoT/tgd_contract_scan.py",
    "01_Motor_SSoT/tgd_generate_views.py",
]
res["archivos"] = {}
for f in FILES:
    p = R / f
    h = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    iguales = []
    for s in SANDBOX:
        sp = s / f
        if sp.exists() and hashlib.sha256(sp.read_bytes()).hexdigest() == h:
            iguales.append(s.name)
    res["archivos"][f] = {"taller_sha256": h, "identico_a_sandbox": iguales}

res["transfer_determinista"] = all(v["identico_a_sandbox"] for v in res["archivos"].values())

out = EST / "C2_G4_VERIFICACION.json"
out.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=2, ensure_ascii=False))
print("Guardado en:", out)
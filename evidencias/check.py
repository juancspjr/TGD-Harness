import sqlite3, hashlib, pathlib
R = pathlib.Path(r"C:\Users\juancarlos\TGD\taller")
c = sqlite3.connect("file:" + (R/"02_Base_Datos"/"tgd_core.db").as_posix() + "?mode=ro", uri=True)
q = lambda s,*a: c.execute(s,a).fetchall()
m = lambda k: (q("SELECT value FROM ssot_meta WHERE key=?",k) or [[None]])[0][0]
print("GSH:", m("GLOBAL_STATE_HASH"))
print("eslabones/apl/abort:", q("SELECT COUNT(*),SUM(estado='aplicado'),SUM(estado='abortado') FROM changesets")[0])
print("contracts/criteria/caps/decisions:", [q(f"SELECT COUNT(*) FROM {t}")[0][0] for t in ("contracts","criteria","capabilities","decisions")])
print("deudas abiertas:", q("SELECT COUNT(*) FROM debts WHERE estado IN ('declarada','revisada')")[0][0])
print("schema/TECHO/DESDE:", m("SCHEMA_VERSION"), m("TECHO_AMEND"), m("CAPACIDADES_SIN_NEGATIVA_DESDE"))
for f,h in [("01_Motor_SSoT/tgd_amend.py","2d52c341"),("01_Motor_SSoT/tgd_generate_views.py","65eb26c8"),("01_Motor_SSoT/tgd_capability_check.py","5adb26f5")]:
    d = hashlib.sha256((R/f).read_bytes()).hexdigest()
    print(("OK  " if d.startswith(h) else "DIF ")+f, d[:12])
c.close()
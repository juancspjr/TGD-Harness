# -*- coding: utf-8 -*-
import hashlib, sqlite3
from pathlib import Path

B = Path(r"C:\Users\juancarlos\TGD\sandbox\V86_base")
db = B / "02_Base_Datos" / "tgd_core.db"
print("V86_base db_sha256:", hashlib.sha256(db.read_bytes()).hexdigest())
c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
print("gsh:", c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0])
print("changesets:", c.execute("SELECT COUNT(*) FROM changesets").fetchone()[0])
c.close()
arch = ["01_Motor_SSoT/tgd_contract_scan.py", "01_Motor_SSoT/tgd_validate.py",
        "01_Motor_SSoT/tgd_pattern_arbiter.py", "06_Herramientas_Auditor/tgd_router_intencion.py",
        "06_Herramientas_Auditor/tgd_agents_card.py", "06_Herramientas_Auditor/tgd_view_progreso.py",
        "06_Herramientas_Auditor/tgd_domain_runner.py", "07_Mecanismos_Dominio/tgd_domain_runner.py",
        "06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py"]
for a in arch:
    print(a, hashlib.sha256((B / a).read_bytes()).hexdigest()[:12])

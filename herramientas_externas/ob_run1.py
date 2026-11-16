# -*- coding: utf-8 -*-
"""O0-bis · fija RUN1 y lanza la comprobacion del mismo GSH."""
import hashlib, json, shutil, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
log = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
dst = T / "04_Evidencia_Correcciones" / "OB_RUN1.log"
shutil.copy2(log, dst)
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
g = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
mx = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
x.close()
print("RUN1:", log.read_text(encoding="utf-8", errors="ignore").splitlines()[-1][:40])
print("sha:", hashlib.sha256(dst.read_bytes()).hexdigest()[:16], "| GSH:", g[:16], "| max:", mx)

# -*- coding: utf-8 -*-
"""O1 · ancla ENCADENADA: meta vs cadena vs recalculado. Medir los tres en el vivo."""
import json, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
g_meta = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
row = x.execute("SELECT id, state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()
arts = [r[0] for r in x.execute("SELECT id FROM stores WHERE id LIKE 'cap:%'")]
x.close()
r = subprocess.run([sys.executable, "-B", "-c",
                    "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C; "
                    "c=C.connect(readonly=True); print(C.state_hash(c))"],
                   cwd=str(T), capture_output=True, text=True, encoding="utf-8")
g_recalc = (r.stdout or "").strip().splitlines()[-1]
print("meta   :", g_meta[:16])
print("cadena :", row[1][:16], "(changeset", row[0], ")")
print("recalc :", g_recalc[:16])
print("artefactos cap:*:", arts)
print("meta==cadena:", g_meta == row[1], "| recalc==cadena:", g_recalc == row[1])

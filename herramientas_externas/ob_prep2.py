# -*- coding: utf-8 -*-
"""O-B · anclar BASE_PRISTINA_GSH por la sesión del motor y medir los dos lados."""
import json, os, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "OB"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
conn = C.connect()
try:
    C.abrir_sesion_escritura(conn)
    g = conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    conn.execute("INSERT OR REPLACE INTO ssot_meta (key, value) VALUES ('BASE_PRISTINA_GSH', ?)", (g,))
    C.cerrar_sesion_escritura(conn)
finally:
    try:
        C.checkpoint_cerrado(conn)
    except Exception:
        pass
print("ancla:", g[:16])
r = subprocess.run([sys.executable, "-B", "_ob.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=900)
print((r.stdout or "").strip()[:600])
print((r.stderr or "")[-300:])

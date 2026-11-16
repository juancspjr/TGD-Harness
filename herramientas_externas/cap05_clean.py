# -*- coding: utf-8 -*-
"""Limpia el residuo 9002 del sandbox y re-corre los lados."""
import os, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
conn = C.connect()
try:
    C.abrir_sesion_escritura(conn)
    conn.execute("DELETE FROM changeset_spec WHERE changeset_id IN (9001,9002,9003)")
    conn.execute("DELETE FROM changesets WHERE id IN (9001,9002,9003)")
    C.cerrar_sesion_escritura(conn)
finally:
    try:
        C.checkpoint_cerrado(conn)
    except Exception:
        pass
os.chdir(R)
r = subprocess.run([sys.executable, "-B", str(R / "herramientas_externas" / "cap05_test2.py")],
                   cwd=str(R), capture_output=True, text=True, encoding="utf-8", errors="replace")
print((r.stdout or "")[-1200:])

# -*- coding: utf-8 -*-
"""A9/A10 · mide el alcance real de la cobertura de drift y arma A10 con un modulo no-documental."""
import os, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
W = R / "sandbox" / "C2_fix_d2"
os.chdir(W); sys.path.insert(0, str(W / "01_Motor_SSoT"))
import tgd_common as C
conn = C.connect()
C.abrir_sesion_escritura(conn)
n = conn.execute("DELETE FROM changeset_spec WHERE changeset_id >= 319").rowcount
C.cerrar_sesion_escritura(conn)
print("specs >=319 borradas:", n)
os.chdir(R)
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"], cwd=str(W),
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
for i, l in enumerate((r.stdout or "").splitlines()):
    if "ADVERSARIAL" in l and l.startswith("["):
        print(l[:120]); print("   ", (r.stdout.splitlines()[i + 1] if i + 1 < len(r.stdout.splitlines()) else "")[:400])

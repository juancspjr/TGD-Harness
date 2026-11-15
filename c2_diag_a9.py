# -*- coding: utf-8 -*-
"""Diagnostico A9: por que el drift clandestino no enciende ADVERSARIAL."""
import os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
W = R / "sandbox" / "C2_fix_d2"
p = W / "01_Motor_SSoT" / "tgd_generate_views.py"
p.write_text(p.read_text(encoding="utf-8") + "\n_A9_CLANDESTINO = 1\n", encoding="utf-8")
os.chdir(W)
sys.path.insert(0, str(W / "01_Motor_SSoT"))
import tgd_common as C
import tgd_contract_scan as S
conn = C.connect(readonly=True)
print("specs antes:", conn.execute("SELECT changeset_id FROM changeset_spec ORDER BY 1").fetchall())
ancla = conn.execute("SELECT hash_codigo FROM contracts WHERE ruta_archivo LIKE '%generate_views%'").fetchone()[0]
conn.close()
print("ancla      :", ancla[:16])
print("ast mutado :", S.ast_sha256(p)[:16], "| drift:", S.ast_sha256(p) != ancla)
conn = C.connect()
C.abrir_sesion_escritura(conn)
n = conn.execute("DELETE FROM changeset_spec WHERE changeset_id IN (525,526)").rowcount
C.cerrar_sesion_escritura(conn)
print("borradas:", n)
c2 = C.connect(readonly=True)
print("specs despues:", c2.execute("SELECT changeset_id FROM changeset_spec ORDER BY 1").fetchall())
c2.close()
os.chdir(R)
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"], cwd=str(W),
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
lines = (r.stdout or "").splitlines()
for i, l in enumerate(lines):
    if l.startswith(("[VERDE] ADVERSARIAL", "[ROJO] ADVERSARIAL", "[ROJO] PREFLIGHT", "[VERDE] PREFLIGHT")):
        print(l[:110]); print("   ", lines[i + 1].strip()[:300] if i + 1 < len(lines) else "")

# -*- coding: utf-8 -*-
"""C2-D2 · sandbox del fix: copia completa del taller + patch de columnas explicitas."""
import shutil, sqlite3, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "C2_fix_d2"

if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
# DB consistente via backup API (WAL-safe)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db"))
src.backup(dst)
dst.close(); src.close()

rel = "01_Motor_SSoT/tgd_generate_views.py"
p = S / rel
s = p.read_text(encoding="utf-8")
old = '    d["criteria"] = conn.execute("SELECT * FROM criteria ORDER BY decision_id, code").fetchall()'
new = ('    # C2-D2 (ADR-074): columnas EXPLICITAS — v12 agrego contraejemplo_estado/\n'
       '    # contraejemplo_fuente y el unpacking de vista_registros espera 5.\n'
       '    d["criteria"] = conn.execute("SELECT code, decision_id, criterion, severity, "\n'
       '                                 "cotejo FROM criteria ORDER BY decision_id, code").fetchall()')
assert old in s, "linea criteria no encontrada"
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("patch aplicado en sandbox:", rel)
print("sha sandbox:", hashlib.sha256(p.read_bytes()).hexdigest())
print("bytes:", p.stat().st_size)

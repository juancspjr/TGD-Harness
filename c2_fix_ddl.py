# -*- coding: utf-8 -*-
"""C2 fix DDL: sentencia a sentencia con la ventana _DDL_PERMITIDO (patron v7)."""
import shutil
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
P = R / "sandbox" / "C2_lote"
T = R / "taller"
rel = "01_Motor_SSoT/tgd_capability_registry.py"
p = P / rel
s = p.read_text(encoding="utf-8")
old = '''    cur = conn.cursor()
    cur.executescript(DDL)
    cols = [r[1] for r in cur.execute("PRAGMA table_info(criteria)")]
    if "contraejemplo_estado" not in cols:
        cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_estado TEXT")
    if "contraejemplo_fuente" not in cols:
        cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_fuente TEXT")'''
new = '''    import tgd_common as _C
    cur = conn.cursor()
    # DDL sentencia a sentencia dentro de la ventana del authorizer (patron v7/v10;
    # executescript queda DENEGADO por el authorizer de tgd_common.connect()).
    _C._DDL_PERMITIDO += 1
    try:
        for _stmt in DDL.split(";"):
            _s = _stmt.strip()
            if _s:
                cur.execute(_s)
        cols = [r[1] for r in cur.execute("PRAGMA table_info(criteria)")]
        if "contraejemplo_estado" not in cols:
            cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_estado TEXT")
        if "contraejemplo_fuente" not in cols:
            cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_fuente TEXT")
    finally:
        _C._DDL_PERMITIDO -= 1'''
assert old in s, "bloque DDL no encontrado"
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("registry DDL corregido en sandbox")
shutil.copy2(p, T / rel)
print("retransferido al taller")

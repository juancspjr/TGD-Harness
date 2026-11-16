# -*- coding: utf-8 -*-
"""O3 · el envoltorio de familia nombra la SUB-PRUEBA que fallo (no solo N/M)."""
from pathlib import Path
D = Path(r"C:\Users\juancarlos\TGD\sandbox\F15FIX")
P = D / "01_Motor_SSoT" / "tgd_battery.py"
s = P.read_text(encoding="utf-8")
OLD = '''    try:
        d = json.loads(r.stdout)
        return (r.returncode == 0 and d.get("conformes") == n_esperado,
                etiqueta + ": " + d.get("resumen", r.stdout[-120:]))'''
NEW = '''    try:
        d = json.loads(r.stdout)
        fallas = [p for p in d.get("pruebas", []) if not p.get("conforme")]
        det = f"{d.get('conformes')}/{d.get('total', n_esperado)} conformes"
        if fallas:
            det += " · FALLA " + "; ".join(
                f"{p.get('id')}: {str(p.get('observado', ''))[:90]}" for p in fallas)
        return (r.returncode == 0 and d.get("conformes") == n_esperado, etiqueta + ": " + det)'''
assert OLD in s, "no se encontro el envoltorio"
P.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("envoltorio parcheado (nombra la sub-prueba)")

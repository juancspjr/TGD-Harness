# -*- coding: utf-8 -*-
"""Fix techo de exports: _gsh_recalculado se inlinea en _snapshot_raiz (35 -> 34)."""
import shutil
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
P = R / "sandbox" / "OB5" / "01_Motor_SSoT" / "tgd_battery.py"
s = P.read_text(encoding="utf-8")
OLD_DEF = '''def _gsh_recalculado(raiz):
    """state_hash RECALCULADO desde la base, en subproceso (no contamina sys.modules)."""
    r = subprocess.run([sys.executable, "-B", "-c",
                        "import sys; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C; "
                        "c = C.connect(readonly=True); print(C.state_hash(c))"],
                       cwd=raiz, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None
    out = (r.stdout or "").strip()
    return out.splitlines()[-1] if out else None


'''
assert OLD_DEF in s, "no se encontro _gsh_recalculado"
s = s.replace(OLD_DEF, "", 1)
OLD_USE = "    g_recalc = _gsh_recalculado(dst)"
NEW_USE = ('    # recalculado EN SUBPROCESO (no contamina sys.modules: leccion f15 #548)\n'
           '    _r = subprocess.run([sys.executable, "-B", "-c",\n'
           '                         "import sys; sys.path.insert(0, \'01_Motor_SSoT\'); import tgd_common as C; "\n'
           '                         "c = C.connect(readonly=True); print(C.state_hash(c))"],\n'
           '                        cwd=dst, capture_output=True, text=True, timeout=120)\n'
           '    g_recalc = (_r.stdout or "").strip().splitlines()[-1] if _r.returncode == 0 and (_r.stdout or "").strip() else None')
assert OLD_USE in s
s = s.replace(OLD_USE, NEW_USE, 1)
P.write_text(s, encoding="utf-8")
print("inline aplicado | bytes:", P.stat().st_size)
import ast
arbol = ast.parse(s)
defs = [n.name for n in arbol.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
print("exports (def/class):", len(defs))

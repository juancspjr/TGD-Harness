# -*- coding: utf-8 -*-
"""O1 · con base blindada: la absorción de f11c llega a la pared; leer su código del dataset."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "O1_CODE"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
F = D / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = F.read_text(encoding="utf-8")
OLD = '    _spec(copia, "_p26_absorcion.json", obj=spec)'
NEW = ('    import tgd_spec_gob as _G\n'
       '    spec = _G.construir(copia, spec["motivo"], spec["operations"], ancla=True,\n'
       '                        id_tarea="P26-SEMBRAR", contract_sync=True,\n'
       '                        prueba={"log": "BATTERY_OB.log", "bateria": "P26"})\n'
       '    _spec(copia, "_p26_absorcion.json", obj=spec)')
if OLD in s and "P26-SEMBRAR" not in s:
    F.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
code = r'''
import json, os, sqlite3, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery_f11c as F
copia = os.getcwd()
try:
    F._sembrar_herramienta(copia)
    print("ABSORCION OK")
except Exception as exc:
    print("ABORTO:", str(exc)[:160])
x = sqlite3.connect("file:02_Base_Datos/tgd_core.db?mode=ro", uri=True)
rows = x.execute("SELECT id, code, substr(detalle,1,160), substr(ruta_spec,1,60) FROM preflight_rejects "
                 "ORDER BY id DESC LIMIT 3").fetchall()
x.close()
for r in rows:
    print("REJECT:", tuple(r))
'''
(D / "_o1c.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_o1c.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=1800)
print((r.stdout or "")[-1400:])
print((r.stderr or "")[-300:])

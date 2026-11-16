# -*- coding: utf-8 -*-
"""OBJ 0b · determinismo limpio: copia FRESCA del vivo, P26.2 dos veces, y familia en orden inverso."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B2_DET2"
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
       '                        prueba={"log": "BATTERY_LOTE2_CS3.log", "bateria": "P26"})\n'
       '    _spec(copia, "_p26_absorcion.json", obj=spec)')
F.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
code = r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
PR = {p[0]: p for p in B.PRUEBAS}
res = {}
for i in (1, 2):
    try:
        ok, det = PR["P26.2"][2]()
        res[f"P26.2_run{i}"] = {"ok": bool(ok), "detalle": str(det)[:200]}
    except Exception as exc:
        res[f"P26.2_run{i}"] = {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:160]}"}
# orden inverso de la familia
inv = []
for pid in sorted([p for p in PR if p.startswith("P26.")], reverse=True):
    try:
        ok, det = PR[pid][2]()
        inv.append((pid, bool(ok), str(det)[:90]))
    except Exception as exc:
        inv.append((pid, False, f"{type(exc).__name__}: {str(exc)[:80]}"))
res["inverso"] = inv
print(json.dumps(res, ensure_ascii=False, indent=1))
'''
(D / "_det2.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_det2.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=3600)
print((r.stdout or "")[:2000])
print((r.stderr or "")[-300:])

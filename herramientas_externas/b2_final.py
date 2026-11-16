# -*- coding: utf-8 -*-
"""LOTE-4 · f11c: las dos specs restantes por el constructor y las 13 preguntas medidas."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B2_F11C_FINAL"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
F = D / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = F.read_text(encoding="utf-8")
# 1 · absorcion por el constructor (ya probado)
OLD1 = '    _spec(copia, "_p26_absorcion.json", obj=spec)'
NEW1 = ('    import tgd_spec_gob as _G\n'
        '    spec = _G.construir(copia, spec["motivo"], spec["operations"], ancla=True,\n'
        '                        id_tarea="P26-SEMBRAR", contract_sync=True,\n'
        '                        prueba={"log": "BATTERY_CAP05.log", "bateria": "P26"})\n'
        '    _spec(copia, "_p26_absorcion.json", obj=spec)')
if OLD1 in s and "P26-SEMBRAR" not in s:
    s = s.replace(OLD1, NEW1, 1)
# 2 · retiro por el constructor
OLD2 = '    _spec(copia, "_p26_retiro.json", obj=spec)'
NEW2 = ('    import tgd_spec_gob as _G\n'
        '    spec = _G.construir(copia, spec["motivo"], spec["operations"], ancla=True,\n'
        '                        id_tarea="P26-RETIRO", contract_sync=True,\n'
        '                        prueba={"log": "BATTERY_CAP05.log", "bateria": "P26"})\n'
        '    _spec(copia, "_p26_retiro.json", obj=spec)')
if OLD2 in s:
    s = s.replace(OLD2, NEW2, 1)
F.write_text(s, encoding="utf-8")
print("f11c parcheado:", F.stat().st_size, "B | absorcion:", "P26-SEMBRAR" in s, "| retiro:", "P26-RETIRO" in s)
runner = D / "_run26.py"
runner.write_text(r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
PR = {p[0]: p for p in B.PRUEBAS}
res = {}
for pid in sorted([p for p in PR if p.startswith("P26.")]):
    try:
        ok, det = PR[pid][2]()
        res[pid] = {"ok": bool(ok), "detalle": str(det)[:200]}
    except Exception as exc:
        res[pid] = {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:160]}"}
open(os.path.join("..", "estado_P26_FINAL.json"), "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print("CONFORMES:", sum(1 for v in res.values() if v["ok"]), "/", len(res))
for k, v in sorted(res.items()):
    print(k, v.get("ok"), (v.get("error") or v.get("detalle", ""))[:100])
''', encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_run26.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=3600)
print((r.stdout or "")[-1800:])
shutil.move(str(D / "estado_P26_FINAL.json"), str(R / "estado" / "B2_P26_FINAL.json"))

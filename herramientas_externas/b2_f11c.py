# -*- coding: utf-8 -*-
"""B2 · sandbox: _sembrar_herramienta (f11c) construye su spec con el helper.
Mide cuantas P26 pasan."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B2_F11C"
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
assert OLD in s, "no se encontro la escritura de la spec P26"
F.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("f11c parcheado:", F.stat().st_size, "B")
runner = D / "_run_p26.py"
runner.write_text(r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
PR = {p[0]: p for p in B.PRUEBAS}
res = {}
for pid in [p for p in PR if p.startswith("P26.")]:
    try:
        ok, det = PR[pid][2]()
        res[pid] = {"ok": bool(ok), "detalle": str(det)[:160]}
    except Exception as exc:
        res[pid] = {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:140]}"}
open(os.path.join("..", "estado_B2_P26.json"), "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print("conformes:", sum(1 for v in res.values() if v["ok"]), "/", len(res))
for k, v in res.items():
    print(k, v.get("ok"), (v.get("error") or v.get("detalle", ""))[:90])
''', encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_run_p26.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=3600)
print((r.stdout or "")[-1500:])
shutil.move(str(D / "estado_B2_P26.json"), str(R / "estado" / "B2_P26_F11C.json"))

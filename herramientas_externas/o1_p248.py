# -*- coding: utf-8 -*-
"""O1/BAT-1 · sandbox: cablea el helper en P24.8 (f10) y mide FALLA→CONFORME + negativa de integridad."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "BAT1_F10"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

F = D / "01_Motor_SSoT" / "tgd_battery_f10.py"
s = F.read_text(encoding="utf-8")
OLD = '''        code_p, out_p = _py(copia, (
            "import json, sqlite3\\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\\n"
            "padre = c.execute(\\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\\").fetchone()[0]\\n"
            "c.close()\\n"
            "spec = {'spec_version': '9.0', 'expect_hash': padre, 'motivo': 'P24.8: sync de "
            "preparacion de la copia', 'operations': [], 'contract_sync': True}\\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p248_sync.json")) + ", 'w'))\\n"))'''
NEW = '''        code_p, out_p = _py(copia, (
            "import json, os, sys\\n"
            "sys.path.insert(0, '01_Motor_SSoT')\\n"
            "import tgd_spec_gob as G\\n"
            "spec = G.construir(os.getcwd(), 'P24.8: sync de preparacion de la copia', [], "
            "fase='F22-Q-V8.5', ancla=True, id_tarea='P248-SYNC')\\n"
            "spec['contract_sync'] = True\\n"
            "json.dump(spec, open('_p248_sync.json', 'w'))\\n"))'''
if OLD not in s:
    raise SystemExit("ABORT: bloque de P24.8 no encontrado (no se toca a ciegas)")
F.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("f10 parcheado:", F.stat().st_size, "B")

runner = D / "_run_p248.py"
runner.write_text(r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
PR = {p[0]: p for p in B.PRUEBAS}
ok, det = PR["P24.8"][2]()
print(json.dumps({"ok": bool(ok), "detalle": str(det)[:400]}, ensure_ascii=False))
''', encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_run_p248.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=2400)
print("SALIDA:", (r.stdout or "").strip()[:500], "| err:", (r.stderr or "")[-200:])

# -*- coding: utf-8 -*-
"""BAT-0b (bis): parchea validate en la copia para volcar su salida completa y corre los 4 tests."""
import os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "BAT_0b"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

V = D / "01_Motor_SSoT" / "tgd_validate.py"
s = V.read_text(encoding="utf-8")
TEE = '''

# BAT-0b (diagnostico): volcado integro de la salida cuando BAT_DUMP esta definido
import os as _os_bat
import sys as _sys_bat
if _os_bat.environ.get("BAT_DUMP"):
    _real_bat = _sys_bat.stdout
    _f_bat = open(_os_bat.environ["BAT_DUMP"], "a", encoding="utf-8")
    _f_bat.write("\\n=== RUN %s ===\\n" % _os_bat.getcwd())

    class _TeeBat:
        def write(self, x):
            _real_bat.write(x); _f_bat.write(x)
        def flush(self):
            _real_bat.flush(); _f_bat.flush()
    _sys_bat.stdout = _TeeBat()
'''
anchor = "import tgd_diagnostic_check"
i = s.find(anchor)
assert i > 0
j = s.find("\n", s.find("\n", i) + 1)
V.write_text(s[:j] + TEE + s[j:], encoding="utf-8")

DUMP = R / "estado" / "BAT_0B_VALIDATES.txt"
if DUMP.exists():
    DUMP.unlink()
runner = D / "_bat0b2.py"
runner.write_text(r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
PR = {p[0]: p for p in B.PRUEBAS}
res = {}
for pid in ("P24.6", "P24.7", "P25.23", "P27.13"):
    p = PR.get(pid)
    try:
        ok, det = p[2]()
        res[pid] = {"ok": bool(ok), "detalle": str(det)[:400]}
    except Exception as exc:
        res[pid] = {"error": f"{type(exc).__name__}: {exc}"}
    print(pid, res[pid])
open(os.path.join("..", "estado", "BAT_0B_RAW.json"), "w", encoding="utf-8").write(
    json.dumps(res, ensure_ascii=False, indent=1))
''', encoding="utf-8")
env = dict(os.environ); env["BAT_DUMP"] = str(DUMP)
r = subprocess.run([sys.executable, "-B", "_bat0b2.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", env=env, timeout=2400)
print((r.stdout or "")[-1500:])
print("dump bytes:", DUMP.stat().st_size if DUMP.exists() else 0)

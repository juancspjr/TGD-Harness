# -*- coding: utf-8 -*-
"""Precision 4 · re-confirmar BAT-0b a 61 checks SIN mutar ningun modulo (R0):
se parchea correr() EN MEMORIA (no en disco) y se captura la salida por fuera."""
import json, os, re, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "BAT_0B_61"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

DUMP = R / "estado" / "BAT_0B_61_VALIDATES.txt"
if DUMP.exists():
    DUMP.unlink()
runner = D / "_b61.py"
runner.write_text(r'''
import json, os, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
DUMP = os.path.abspath(os.path.join("..", "estado", "BAT_0B_61_VALIDATES.txt"))
MARK = {"t": "?"}
def envolver(fn):
    def w(*a, **k):
        out = fn(*a, **k)
        txt = out[1] if isinstance(out, tuple) and len(out) > 1 else (out if isinstance(out, str) else "")
        try:
            if "tgd_validate.py" in " ".join(map(str, a[0] if a else [])):
                with open(DUMP, "a", encoding="utf-8") as f:
                    f.write("=== %s ===\n%s\n" % (MARK["t"], out[1] if isinstance(out, tuple) else out))
        except Exception:
            pass
        return out
    return w
for name, mod in list(sys.modules.items()):
    if name.startswith("tgd_battery"):
        if hasattr(mod, "correr"):
            mod.correr = envolver(mod.correr)
        if hasattr(mod, "_validar"):
            mod._validar = envolver(mod._validar)
PR = {p[0]: p for p in B.PRUEBAS}
res = {}
for pid in ("P24.6", "P24.7", "P25.23", "P27.13"):
    MARK["t"] = pid
    try:
        ok, det = PR[pid][2]()
        res[pid] = {"ok": bool(ok), "detalle": str(det)[:300]}
    except Exception as exc:
        res[pid] = {"error": f"{type(exc).__name__}: {exc}"}
open(os.path.abspath(os.path.join("..", "estado", "BAT_0B_61_RAW.json")), "w", encoding="utf-8").write(
    json.dumps(res, ensure_ascii=False, indent=1))
for k, v in res.items():
    print(k, v)
''', encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_b61.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=3000)
print((r.stdout or "")[-1200:])

t = DUMP.read_text(encoding="utf-8", errors="ignore") if DUMP.exists() else ""
runs = []
for b in t.split("=== ")[1:]:
    pid, _, cuerpo = b.partition(" ===\n")
    rojos = re.findall(r"^\[ROJO\] (\S+)", cuerpo, re.M)
    ver = next((l.strip() for l in cuerpo.splitlines() if l.startswith("VEREDICTO:")), "")
    runs.append({"test": pid.strip(), "rojos": rojos, "veredicto": ver})
print("corridas:", len(runs))
for x in runs:
    print(" ", x["test"], x["rojos"], "|", x["veredicto"][:60])
(R / "estado" / "BAT_0B_61.json").write_text(json.dumps(runs, ensure_ascii=False, indent=1), encoding="utf-8")

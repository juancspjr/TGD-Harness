"""E1: coste fijo por subproceso (arranque+import) vs check in-process en bucle.
Todo sobre UNA copia desechable de la bateria (B._copia). Nada toca taller vivo."""
import os, sys, time, json, subprocess, shutil, statistics
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

tmp, copia = B._copia()
env = dict(os.environ); env["TGD_RAIZ"] = copia; env.pop("TGD_AST_CACHE_DIR", None)
env["TGD_CLAVE_RAIZ"] = "0" * 64  # dummy SOLO para la copia (el motor no arranca sin clave en env)
L = []
def reg(s): L.append(s); print(s, flush=True)

def timed(cmd, cwd=copia, n=1, envx=None):
    ts = []
    last = None
    for _ in range(n):
        t0 = time.time()
        last = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600, env=envx or env)
        ts.append(round(time.time() - t0, 3))
    return ts, last

ts, _ = timed([sys.executable, "-B", "-c", "pass"], n=7)
reg(f"python -c pass (cwd=copia): mediana={statistics.median(ts)}s ts={ts}")
ts, _ = timed([sys.executable, "-B", "-c", "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_validate"], n=7)
reg(f"import tgd_validate (copia): mediana={statistics.median(ts)}s ts={ts}")
imp_med = statistics.median(ts)

ts, r = timed([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"], n=3)
verd = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l]
f09line = [l.strip() for l in (r.stdout + r.stderr).splitlines() if "F09" in l]
reg(f"validate --solo F09 subproceso: mediana={statistics.median(ts)}s ts={ts} {verd}")
reg(f"linea F09: {f09line[:1]}")

r2 = subprocess.run([sys.executable, "-B", str(HERE / "exp1_inproc.py"), copia, "F09", "7"],
                    capture_output=True, text=True, timeout=900, env=env)
line = [l for l in r2.stdout.splitlines() if l.startswith("INPROC_JSON")]
res = json.loads(line[0].split(" ", 1)[1]) if line else []
dts = [x["dt"] for x in res]
if res:
    reg(f"in-process F09 x7: primera={dts[0]}s resto_mediana={statistics.median(dts[1:]):.3f}s ts={dts} ok={res[0]['ok']}")
    reg(f"in-process detalle[0]: {res[0]['detalle']}")
    reg(f"AHORRO/iteracion: subproceso_mediana - inprocess_mediana = {round(statistics.median(ts),3) - round(statistics.median(dts[1:]),3)}s (tras importar 1 vez)")
reg(f"coste_import_por_subproceso_mediana={imp_med}s")
(HERE / "exp1_startup.log").write_text("\n".join(L) + "\n", encoding="utf-8")
shutil.rmtree(tmp, ignore_errors=True)
print("EXP1_OK")

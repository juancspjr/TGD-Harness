"""E4: (A) la cache AST firmada NO se activa en bateria sin clave (solo dir);
tamper con clave = mismo veredicto. (B) caso nuevo UTC-EXPLICITO: baseline VERDE,
plantado ROJO, in-process vs subproceso. Todo en UNA copia desechable."""
import os, sys, time, json, subprocess, shutil, secrets, glob
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

L = []
def reg(s): L.append(s); print(s, flush=True)

tmp, copia = B._copia()
def run(cmd, envx, timeout=600):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=copia, capture_output=True, text=True, timeout=timeout, env=envx)
    dt = round(time.time() - t0, 2)
    verd = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l]
    return dt, r.returncode, verd

base = dict(os.environ); base["TGD_RAIZ"] = copia
base["TGD_CLAVE_RAIZ"] = "0" * 64  # dummy solo-copia (sin clave el motor ni arranca)
base.pop("TGD_AST_CACHE_DIR", None)

# A1: clave presente (como hereda la bateria del lanzador) pero SIN dir -> cache apagada
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"], dict(base))
reg(f"A1 clave sin dir (cache apagada, modo validate humano): {dt}s rc={rc} {v}")

# A2: dir + clave (frio/caliente/tamper/clave-erronea)
clave = secrets.token_hex(32)
d2 = HERE / "_cache_con_clave"; shutil.rmtree(d2, ignore_errors=True); d2.mkdir()
e = dict(base); e["TGD_AST_CACHE_DIR"] = str(d2); e["TGD_CLAVE_RAIZ"] = clave
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"], e)
n = len(list(d2.glob("*.json")))
reg(f"A2 con clave frio: {dt}s rc={rc} entradas={n} {v}")
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"], e)
reg(f"A3 con clave caliente: {dt}s rc={rc} {v}")
ent = next(d2.glob("*.json")); d = json.loads(ent.read_text(encoding="utf-8")); d["ast"] = "0" * 64
ent.write_text(json.dumps(d), encoding="utf-8")
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"], e)
reg(f"A4 tamper una entrada (ast=0*64): {dt}s rc={rc} {v} (debe coincidir con A3)")
e2 = dict(e); e2["TGD_CLAVE_RAIZ"] = secrets.token_hex(32)
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"], e2)
reg(f"A5 clave erronea sobre cache ajena: {dt}s rc={rc} {v} (miss -> recomputo)")

# B: UTC-EXPLICITO (check 61) sin caso en la bateria (UTC en tgd_battery*.py = 0)
e0 = dict(base); e0.pop("TGD_AST_CACHE_DIR", None)
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "UTC-EXPLICITO"], e0)
reg(f"B1 UTC subproceso baseline: {dt}s rc={rc} {v}")
r = subprocess.run([sys.executable, "-B", str(HERE / "exp1_inproc.py"), copia, "UTC-EXPLICITO", "3"],
                   capture_output=True, text=True, timeout=600, env=e0)
res = json.loads([l.split(" ", 1)[1] for l in r.stdout.splitlines() if l.startswith("INPROC_JSON")][0])
reg(f"B2 UTC in-process baseline: dt_fn={[x['dt'] for x in res]} ok={[x['ok'] for x in res]} det={res[0]['detalle'][:80]}")

objetivo = Path(copia) / "01_Motor_SSoT" / "tgd_cache.py"
objetivo.write_text(objetivo.read_text(encoding="utf-8") + '''

def _exp_utc_naive():
    import datetime as _dt
    return _dt.datetime.fromisoformat("2026-01-01T00:00:00").timestamp()
''', encoding="utf-8")
dt, rc, v = run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "UTC-EXPLICITO"], e0)
reg(f"B3 UTC subproceso PLANTADO: {dt}s rc={rc} {v} (esperado ROJO)")
r = subprocess.run([sys.executable, "-B", str(HERE / "exp1_inproc.py"), copia, "UTC-EXPLICITO", "1"],
                   capture_output=True, text=True, timeout=600, env=e0)
res = json.loads([l.split(" ", 1)[1] for l in r.stdout.splitlines() if l.startswith("INPROC_JSON")][0])
reg(f"B4 UTC in-process PLANTADO: dt_fn={res[0]['dt']}s ok={res[0]['ok']} det={res[0]['detalle'][:140]}")

(HERE / "exp4_newcases.log").write_text("\n".join(L) + "\n", encoding="utf-8")
shutil.rmtree(tmp, ignore_errors=True)
for d in ["_cache_con_clave"]:
    shutil.rmtree(HERE / d, ignore_errors=True)
print("EXP4_OK")

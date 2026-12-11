"""S1 sandbox (fases before/after): subconjunto de 6 sin familias en COPIA.
before: workers=8 vs default actual (min(8,cpu)=4). after: default nuevo (cpu//2=2) vs 8.
"""
import os, sys, json, subprocess, shutil, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

IDS = "P01,P06,P23.8,P27.4,P25.28,P05"
phase = sys.argv[1]
cfgs = [("w8", "8"), ("default", "default")] if phase == "before" else [("default", "default"), ("w8", "8")]
L = [f"S1 sandbox fase={phase} ids={IDS}"]
resumen = {}
for nombre, w in cfgs:
    tmp, copia = B._copia()
    out = HERE / f"s1_{phase}_{nombre}.json"
    env = dict(os.environ); env["TGD_RAIZ"] = copia; env["TGD_CLAVE_RAIZ"] = "0" * 64
    env.pop("TGD_AST_CACHE_DIR", None)
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", str(HERE / "child_run.py"), "--raiz", copia,
                        "--ids", IDS, "--workers", w, "--out", str(out), "--no-families"],
                       capture_output=True, text=True, timeout=1200, env=env)
    dt = round(time.time() - t0, 1)
    lineas = [l for l in (r.stdout + r.stderr).splitlines() if "CHILD" in l or "Error" in l or "error" in l]
    d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    resumen[nombre] = d
    L.append(f"cfg={nombre} pedido={w} workers_usados={d.get('workers_usados')} pared={d.get('wall')}s "
             f"conformes={d.get('conformes')}/{d.get('total')} proceso={dt}s :: {lineas[:2]}")
    print(L[-1], flush=True)
    shutil.rmtree(tmp, ignore_errors=True)
v8 = {p["id"]: p["conforme"] for p in resumen.get("w8", {}).get("pruebas", [])}
vd = {p["id"]: p["conforme"] for p in resumen.get("default", {}).get("pruebas", [])}
L.append(f"veredictos w8==default: {v8 == vd and bool(v8)} -> {vd}")
L.append("negativas vivas en el subconjunto: P01 (SQL clandestino) y P06 (DROP TRIGGER) deben seguir CONFORME = detectan el ataque")
(HERE / f"sandbox_s1_{phase}.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("SANDBOX_S1_" + phase.upper() + "_OK")

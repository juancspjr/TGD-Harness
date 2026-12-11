"""S6 sandbox (fases before/after): subconjunto con familias (P28.04/P29) +
otros (P01/P06/P09/P36), workers=2, en copia. Before = familias en pre-fase
luego pool; after = solape con guarda workers<=2."""
import os, sys, json, subprocess, shutil, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

IDS = "P28.04,P29,P01,P06,P09,P36"
phase = sys.argv[1]
tmp, copia = B._copia()
out = HERE / f"s6_{phase}.json"
env = dict(os.environ); env["TGD_RAIZ"] = copia  # clave real heredada (checkpoints)
env.pop("TGD_AST_CACHE_DIR", None)
t0 = time.time()
r = subprocess.run([sys.executable, "-B", str(HERE / "child_run.py"), "--raiz", copia,
                    "--ids", IDS, "--workers", "2", "--out", str(out)],
                   capture_output=True, text=True, timeout=1800, env=env)
dt = round(time.time() - t0, 1)
d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
L = [f"S6 fase={phase}: pared={d.get('wall')}s proceso={dt}s conformes={d.get('conformes')}/{d.get('total')} rc={r.returncode}"]
for p in d.get("pruebas", []):
    L.append(f"  {p['id']}: conforme={p['conforme']} segundos={p.get('segundos')}")
(HERE / f"sandbox_s6_{phase}.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
shutil.rmtree(tmp, ignore_errors=True)
print("SANDBOX_S6_" + phase.upper() + "_OK" if d.get("conformes") == d.get("total") else "SANDBOX_S6_FALLA")

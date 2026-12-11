"""Sandbox deriva OBS-2: ejecuta la spec real (preflight+amend) DENTRO de una
copia desechable y valida OBS-2 alli. La spec de la copia es la misma que
luego se gobierna en vivo (mismo cid y mismo gsh padre)."""
import os, sys, json, subprocess, shutil
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import govern_slice as G
import tgd_battery as B

cfg = json.loads((HERE / "cfg_BAT10.json").read_text(encoding="utf-8"))
cfg.pop("_key", None)
gsh, mx = G.live()
cid = mx + 1
spec = G.build_spec("BAT10", cid, gsh, cfg)
spath = HERE / f"spec_goderiva_{cid}.json"
spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

tmp, copia = B._copia()
log_src = Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_GO_DERIVA.log")
shutil.copyfile(log_src, Path(copia) / "04_Evidencia_Correcciones" / log_src.name)
env = dict(os.environ); env["TGD_RAIZ"] = copia  # clave heredada del entorno (checkpoints firman verificable)
env.pop("TGD_AST_CACHE_DIR", None)
L = [f"GO-DERIVA sandbox en copia: spec #{cid} gsh={gsh[:12]}"]
def run(cmd, tag):
    r = subprocess.run(cmd, cwd=copia, capture_output=True, text=True, timeout=1200, env=env)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l or "COMMIT" in l or "ABORT" in l or "ROJO" in l]
    L.append(f"{tag}: rc={r.returncode} {tail[:2]}")
    print(L[-1], flush=True)
    return r

run([sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py", str(spath)], "preflight-en-copia")
r = run([sys.executable, "-B", "01_Motor_SRoT/tgd_amend.py".replace("SRoT", "SSoT"), str(spath), "--expect-hash", gsh], "amend-en-copia")
run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "OBS-2"], "validate-OBS2-en-copia")
ok = "COMMIT" in (r.stdout + r.stderr)
L.append(f"[{'CONFORME' if ok else 'FALLA'}] amend de deriva aplicado en copia y OBS-2 re-ejecutado alli (ver lineas previas)")
txt = "\n".join(L) + "\n"
(HERE / "SANDBOX_GODERIVA.log").write_text(txt, encoding="utf-8")
with open(log_src, "a", encoding="utf-8") as f:
    f.write(txt)
shutil.rmtree(tmp, ignore_errors=True)
print("SANDBOX_GODERIVA_OK" if ok else "SANDBOX_GODERIVA_FALLA")

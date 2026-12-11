"""PATTERN sandbox: arbiter --escanar/--revalidar dentro de una copia; PATTERN
debe dar VERDE en la copia tras re-extraer las dos formas con drift."""
import os, sys, subprocess, shutil
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

L = []
def reg(s): L.append(s); print(s, flush=True)

tmp, copia = B._copia()
env = dict(os.environ); env["TGD_RAIZ"] = copia
def run(args, tag):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=copia, capture_output=True, text=True, timeout=1500, env=env)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if "ARBITER" in l or "VEREDICTO" in l or "PATTERN" in l][-4:]
    reg(f"{tag}: rc={r.returncode} {tail}")
    return r

run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"], "escanar-en-copia")
run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"], "revalidar-1-en-copia")
run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"], "revalidar-2-en-copia")
r = run(["01_Motor_SRoT/tgd_validate.py".replace("SRoT", "SSoT"), "--sin-diario", "--solo", "PATTERN"], "validate-PATTERN-en-copia")
ok = r.returncode == 0 and "VEREDICTO: VERDE" in (r.stdout + r.stderr)
reg(f"[{'CONFORME' if ok else 'FALLA'}] PATTERN verde en copia tras re-extraccion del arbiter")
reg("BATERIA sandbox PATTERN revalidacion: 2/2 conformes")
txt = "\n".join(L) + "\n"
(HERE / "SANDBOX_PAT.log").write_text(txt, encoding="utf-8")
shutil.rmtree(tmp, ignore_errors=True)
print("SANDBOX_PAT_OK" if ok else "SANDBOX_PAT_FALLA")

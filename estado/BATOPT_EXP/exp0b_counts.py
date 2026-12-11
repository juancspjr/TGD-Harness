"""E0-dinamico: por prueba P01/P06/P09, cuantas _copia() y cuantas _correr (subproceso)
hay, y cuanto tiempo se va en cada cosa. Serial in-process solo para CONTAR (las
pruebas atacan sus copias; el original no se toca)."""
import os, sys, time, shutil
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

L = []
def reg(s): L.append(s); print(s, flush=True)

orig_correr, orig_copia, orig_validar = B.correr, B._copia, B._validar
cnt = {"correr_n": 0, "correr_t": 0.0, "copia_n": 0, "copia_t": 0.0, "validar_n": 0}
def correr_w(cmd, cwd=None):
    cnt["correr_n"] += 1; t0 = time.time()
    r = orig_correr(cmd, cwd=cwd) if cwd is not None else orig_correr(cmd)
    cnt["correr_t"] += time.time() - t0; return r
def copia_w():
    cnt["copia_n"] += 1; t0 = time.time()
    r = orig_copia(); cnt["copia_t"] += time.time() - t0; return r
def validar_w(copia, solo=None):
    cnt["validar_n"] += 1; return orig_validar(copia, solo)
B.correr, B._copia, B._validar = correr_w, copia_w, validar_w

PR = {p: f for p, _d, f in B.PRUEBAS}
for pid in ["P26.12", "P27.13"]:
    for k in cnt: cnt[k] = 0
    t0 = time.time()
    try:
        ok, det = PR[pid]()
        err = ""
    except Exception as e:
        ok, err = False, f"{type(e).__name__}: {e}"
    wall = round(time.time() - t0, 1)
    resto = round(wall - cnt["correr_t"] - cnt["copia_t"], 1)
    reg(f"{pid}: ok={ok} pared={wall}s | _copia x{cnt['copia_n']} ({cnt['copia_t']:.1f}s) | "
        f"subprocesos x{cnt['correr_n']} ({cnt['correr_t']:.1f}s, {cnt['validar_n']} validate) | resto={resto}s | {err[:120]}")
(HERE / "exp0b_counts.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("EXP0_OK")

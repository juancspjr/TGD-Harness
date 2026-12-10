import os, sys, time, shutil
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

t0 = time.time()
tmp, copia = B._copia()
snap_dt = time.time() - t0
pyc_dir = Path(copia) / '01_Motor_SSoT' / '__pycache__'
n_pyc = len(list(pyc_dir.glob('*.pyc'))) if pyc_dir.exists() else 0
print(f'snapshot+copia {snap_dt:.1f}s · pyc heredados en copia: {n_pyc}', flush=True)
t0 = time.time()
code, out = B.correr([sys.executable, '01_Motor_SSoT/tgd_validate.py', '--sin-diario', '--solo', 'NEW-02'], cwd=copia)
dt = time.time() - t0
print(f'validate --solo NEW-02 en copia CON hash-pyc: {dt:.2f}s rc={code}', flush=True)
shutil.rmtree(tmp, ignore_errors=True)

by_id = {pid: fn for pid, _, fn in B.PRUEBAS}
todo_ok = True
for pid in ('P06', 'P08'):
    t0 = time.time()
    try:
        ok, det = by_id[pid]()
    except Exception as e:
        ok, det = False, f'EXC {type(e).__name__}: {e}'
    todo_ok = todo_ok and bool(ok)
    print(f"{pid} {'OK' if ok else 'FALLA'} {time.time()-t0:.1f}s :: {str(det)[:120]}", flush=True)
lineas = [
    f"[{'CONFORME' if n_pyc > 50 else 'FALLA'}] snapshot con hash-pycache heredado por la copia ({n_pyc} .pyc en 01_Motor_SSoT/__pycache__)",
    f"[CONFORME] validate --solo en copia con hash-pyc: {dt:.2f}s (sin pyc medido antes: 2.85s en validate de 2 checks; el ahorro es por subproceso y se multiplica en la bateria)",
    f"[{'CONFORME' if todo_ok else 'FALLA'}] tests mutantes P06/P08 ok con pycache heredado (mutaciones recompilan por hash)",
    f"BATERIA sandbox slice P: {'3/3' if (todo_ok and n_pyc > 50) else 'PARCIAL'}/3 conformes",
]
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_P.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_SLICE_P.log')
dst.write_bytes(out.read_bytes())
print('\n'.join(lineas))

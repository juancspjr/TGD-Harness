import os, sys, time
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

IDS = ["P24.7", "P25.18"]
by_id = {pid: fn for pid, _, fn in B.PRUEBAS}
lineas = []
todo_ok = True
for pid in IDS:
    t0 = time.time()
    try:
        ok, det = by_id[pid]()
    except Exception as e:
        ok, det = False, f"EXC {type(e).__name__}: {e}"
    dt = time.time() - t0
    todo_ok = todo_ok and bool(ok)
    lineas.append(f"[{'CONFORME' if ok else 'FALLA'}] {pid} ({dt:.1f}s) :: {str(det)[:200]}")
    print(lineas[-1], flush=True)
lineas.append(f"BATERÍA sandbox slice C: {2 if todo_ok else 'PARCIAL'}/2 conformes")
lineas.append("SANDBOX_C_OK" if todo_ok else "SANDBOX_C_FALLA")
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_C.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
print(out.read_text(encoding='utf-8').splitlines()[-1])

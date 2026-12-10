import os, sys, time
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

IDS = ["P01", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "P13", "P14", "P15"]
by_id = {pid: fn for pid, _, fn in B.PRUEBAS}
todo_ok = True
for pid in IDS:
    t0 = time.time()
    try:
        ok, det = by_id[pid]()
    except Exception as e:
        ok, det = False, f"EXC {type(e).__name__}: {e}"
    dt = time.time() - t0
    todo_ok = todo_ok and bool(ok)
    print(f"[{'CONFORME' if ok else 'FALLA'}] {pid} ({dt:.1f}s) :: {str(det)[:150]}", flush=True)
print(f"BATERÍA sandbox slice B: {sum(1 for _ in IDS) if todo_ok else 'PARCIAL'}/11 conformes")
print("SANDBOX_B_OK" if todo_ok else "SANDBOX_B_FALLA")

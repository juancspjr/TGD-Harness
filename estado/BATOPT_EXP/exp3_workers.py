"""E3: escala de workers en subconjunto fijo (6 pruebas baratas, sin familias).
Mismos payloads/_worker que la bateria real; paredes y veredictos por config."""
import os, sys, time, tempfile, shutil
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
IDS = ["P01", "P06", "P23.8", "P27.4", "P25.28", "P05"]

def main():
    import tgd_battery as B
    import tgd_battery_parallel as P
    L = []
    def reg(s): L.append(s); print(s, flush=True)
    snap = B._snapshot_raiz()
    base = {p: d for p, d, _f in B.PRUEBAS}
    veredictos = {}
    for w in [1, 2, 4, 8]:
        payloads = []
        for i, pid in enumerate(IDS):
            edir = tempfile.mkdtemp(prefix=f"tgd_evid_{i:02d}_")
            payloads.append((i, pid, snap, os.path.join(edir, "evid"), {}))
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=w) as ex:
            res = list(ex.map(P._worker, payloads))
        wall = round(time.time() - t0, 1)
        v = {r["id"]: r["conforme"] for r in res}
        veredictos[w] = v
        suma = round(sum(r["segundos"] for r in res), 1)
        reg(f"workers={w}: pared={wall}s suma_workers={suma}s conformes={sum(v.values())}/{len(v)}")
    ok = all(veredictos[w] == veredictos[1] for w in veredictos)
    reg(f"veredictos identicos entre configs: {ok} -> {veredictos[1]}")
    reg("ataques: " + " | ".join(f"{i}={base[i][:40]}" for i in IDS))
    (HERE / "exp3_workers.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("EXP3_OK")

if __name__ == "__main__":
    main()

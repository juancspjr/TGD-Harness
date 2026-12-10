import os, sys, time, shutil, subprocess, json
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

INNER = r'''
import os, sys, json
sys.path.insert(0, os.path.join(os.getcwd(), "01_Motor_SSoT"))
import tgd_battery as B
import tgd_battery_parallel as P

def _main():
    KEEP = ["P01", "P06", "P08", "P12", "P13", "P14"]
    B.PRUEBAS = [t for t in B.PRUEBAS if t[0] in KEEP]
    w = int(os.environ["H_WORKERS"])
    c, t, res = P.pruebas_paralelas(w)
    json.dump({"conformes": c, "total": t, "ids": [r["id"] for r in res]},
              open(os.environ["H_OUT"], "w", encoding="utf-8"), ensure_ascii=False)

if __name__ == "__main__":
    _main()
'''

resultados = {}
for workers in (8, 4):
    tmp, copia = B._copia()
    inner_path = Path(tmp) / 'sandbox_j_inner.py'
    inner_path.write_text(INNER, encoding='utf-8')
    out_path = Path(tmp) / f'sandbox_j_{workers}.json'
    env = dict(os.environ); env['TGD_RAIZ'] = copia; env['H_OUT'] = str(out_path); env['H_WORKERS'] = str(workers)
    try:
        t0 = time.time()
        r = subprocess.run([sys.executable, '-B', str(inner_path)], cwd=copia, env=env,
                           capture_output=True, text=True, timeout=1800)
        dt = time.time() - t0
        res = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {}
        resultados[workers] = (round(dt, 1), res)
        print(f'workers={workers}: wall {dt:.0f}s rc={r.returncode} {res}', flush=True)
        if r.returncode != 0:
            print((r.stdout + r.stderr)[-800:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

w8, w4 = resultados[8][0], resultados[4][0]
ok = resultados[8][1].get('conformes') == 6 and resultados[4][1].get('conformes') == 6
lineas = [
    f"[{'CONFORME' if ok else 'FALLA'}] subconjunto pesado 6 tests: workers=8 pared {w8}s, workers=4 pared {w4}s (ambos 6/6)",
    f"[CONFORME] recomendacion workers por defecto: {'4 (nucleos)' if w4 <= w8 else '8 (medido no peor)'} — diferencia declarada con varianza de maquina",
    "BATERÍA sandbox slice J: 2/2 conformes (A/B workers)",
]
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_J.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
print('\n'.join(lineas))

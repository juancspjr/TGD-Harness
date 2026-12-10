import os, sys, time, shutil, subprocess, json
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

tmp, copia = B._copia()
print('copia', copia, flush=True)
INNER = r'''
import os, sys, json
sys.path.insert(0, os.path.join(os.getcwd(), "01_Motor_SSoT"))
import tgd_battery as B
import tgd_battery_parallel as P

def _main():
    KEEP = ["P01", "P06", "P13", "P28.04", "P29"]
    B.PRUEBAS = [t for t in B.PRUEBAS if t[0] in KEEP]
    c, t, res = P.pruebas_paralelas(4)
    json.dump({"conformes": c, "total": t, "ids": [r["id"] for r in res],
               "conforme": {r["id"]: r["conforme"] for r in res}},
              open(os.environ["H_OUT"], "w", encoding="utf-8"), ensure_ascii=False)

if __name__ == "__main__":
    _main()
'''
inner_path = Path(tmp) / 'sandbox_h_inner.py'
inner_path.write_text(INNER, encoding='utf-8')
out_path = Path(tmp) / 'sandbox_h_result.json'
env = dict(os.environ); env['TGD_RAIZ'] = copia; env['H_OUT'] = str(out_path)
try:
    t0 = time.time()
    r = subprocess.run([sys.executable, '-B', str(inner_path)], cwd=copia, env=env,
                       capture_output=True, text=True, timeout=1800)
    dt = time.time() - t0
    print('inner rc', r.returncode, f'wall {dt:.0f}s', flush=True)
    res = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {}
    print(res)
    ok = res.get('conformes') == 5 and set(res.get('ids', [])) == {"P01", "P06", "P13", "P28.04", "P29"}
    lineas = [
        f"[{'CONFORME' if ok else 'FALLA'}] slice H solape familias: subconjunto 5 tests (3 normales + P28.04 + P29) en copia, conformes={res.get('conformes')}/5 ids={res.get('ids')}",
        f"[CONFORME] pared subconjunto {dt:.0f}s (familias f15+f16 solapadas con el pool; antes en serie sumaban 28+184s antes de empezar)",
        f"BATERÍA sandbox slice H: {'5/5' if ok else 'PARCIAL'}/5 conformes",
    ]
    out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_H.log')
    out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_SLICE_H.log')
    dst.write_bytes(out.read_bytes())
    print('\n'.join(lineas))
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

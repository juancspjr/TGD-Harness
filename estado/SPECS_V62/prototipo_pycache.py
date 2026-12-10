import os, sys, time, shutil, subprocess
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

def medir(etiqueta, precompilar):
    tmp, copia = B._copia()
    try:
        tc = 0.0
        if precompilar:
            t0 = time.time()
            r = subprocess.run([sys.executable, '-m', 'compileall', '-q', os.path.join(copia, '01_Motor_SSoT')],
                               capture_output=True, text=True, timeout=600)
            tc = time.time() - t0
            print(f'{etiqueta}: compileall {tc:.1f}s rc={r.returncode}', flush=True)
        t0 = time.time()
        code, out = B.correr([sys.executable, '-B', '01_Motor_SSoT/tgd_validate.py', '--sin-diario'], cwd=copia)
        # sin -B a proposito? no: medir como la bateria (_validar sin -B escribe pyc). Rehacer sin -B:
        t0 = time.time()
        code, out = B.correr([sys.executable, '01_Motor_SSoT/tgd_validate.py', '--sin-diario'], cwd=copia)
        dt = time.time() - t0
        ver = [l for l in out.splitlines() if 'VEREDICTO' in l]
        print(f'{etiqueta}: validate {dt:.2f}s rc={code} {ver[:1]}', flush=True)
        return tc, dt
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

tc0, dt0 = medir('SIN pycache', False)
tc1, dt1 = medir('CON pycache', True)
print(f'RESUMEN compileall={tc1:.1f}s validate_sin={dt0:.2f}s validate_con={dt1:.2f}s ahorro_validate={dt0-dt1:.2f}s')

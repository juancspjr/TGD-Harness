import os, sys, time, shutil, subprocess, py_compile
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B


def medir_validate(etiqueta, modo):
    tmp, copia = B._copia()
    try:
        tc = 0.0
        if modo:
            t0 = time.time()
            env = dict(os.environ); env['TGD_RAIZ'] = copia
            code = (
                "import py_compile,sys; from pathlib import Path\n"
                f"m = py_compile.PycInvalidationMode.CHECKED_HASH if {str(modo == 'hash')} else py_compile.PycInvalidationMode.TIMESTAMP\n"
                "[py_compile.compile(str(p), invalidation_mode=m, quiet=2) for p in Path('01_Motor_SSoT').glob('*.py')]\n"
            )
            r = subprocess.run([sys.executable, '-c', code], cwd=copia, env=env, capture_output=True, text=True, timeout=600)
            tc = time.time() - t0
            print(f'{etiqueta}: compileall({modo}) {tc:.1f}s rc={r.returncode}', flush=True)
        t0 = time.time()
        code_, out = B.correr([sys.executable, '01_Motor_SSoT/tgd_validate.py', '--sin-diario', '--solo', 'ANTI-HARDCODEO,H02'], cwd=copia)
        dt = time.time() - t0
        print(f'{etiqueta}: validate(2 checks) {dt:.2f}s rc={code_}', flush=True)
        return tc, dt
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def prueba_rancio():
    tmp, copia = B._copia()
    try:
        motor = Path(copia) / '01_Motor_SSoT'
        probe = motor / 'tgd_probe_rancio.py'
        probe.write_text('MARKER = "viejo"\n', encoding='utf-8')
        st = probe.stat()
        def importar():
            r = subprocess.run([sys.executable, '-c', "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_probe_rancio as P; print(P.MARKER)"],
                               cwd=copia, capture_output=True, text=True, timeout=120)
            return (r.stdout + r.stderr).strip().splitlines()[-1]
        print('probe inicial:', importar())
        # mutacion misma longitud + restaurar mtime original: el pyc timestamp NO lo nota
        probe.write_text('MARKER = "nuevo"\n', encoding='utf-8')
        os.utime(probe, ns=(st.st_atime_ns, st.st_mtime_ns))
        print('tras mutar (misma mtime/tamano) con pyc TIMESTAMP:', importar())
        # recompilar con hash y repetir la mutacion
        py_compile.compile(str(probe), invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH, quiet=2)
        probe.write_text('MARKER = "viejo"\n', encoding='utf-8')
        os.utime(probe, ns=(st.st_atime_ns, st.st_mtime_ns))
        print('hash-pyc, fuente=viejo:', importar())
        probe.write_text('MARKER = "nuevo"\n', encoding='utf-8')
        os.utime(probe, ns=(st.st_atime_ns, st.st_mtime_ns))
        print('tras mutar con pyc CHECKED_HASH:', importar())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


print('== seguridad: bytecode rancio ==')
prueba_rancio()
print('== tiempos validate en copia ==')
medir_validate('SIN pyc', None)
medir_validate('CON pyc timestamp', 'timestamp')
medir_validate('CON pyc hash', 'hash')

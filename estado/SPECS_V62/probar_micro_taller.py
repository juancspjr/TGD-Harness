import os, sys, shutil, subprocess, json
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

tmp, copia = B._copia()
print('copia en', copia, flush=True)
try:
    env = dict(os.environ)
    env['TGD_RAIZ'] = copia
    # clave del taller: el motor la lee de TGD_CLAVE_RAIZ o del entorno del padre; sin clave el amend de la copia aborta.
    # Se toma del MANIFEST/ancla si existe variable en el entorno actual:
    env.setdefault('TGD_CLAVE_RAIZ', os.environ.get('TGD_CLAVE_RAIZ', ''))
    r = subprocess.run([sys.executable, '-B', '01_Motor_SSoT/tgd_microtest_f11.py'],
                       cwd=copia, env=env, capture_output=True, text=True, timeout=1200)
    o = r.stdout + r.stderr
    Path = __import__('pathlib').Path
    Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\micro_taller_copia.log').write_text(o, encoding='utf-8')
    print('rc', r.returncode)
    try:
        d = json.loads(r.stdout)
        print('ok_global', d.get('ok'), 'contexto', d.get('contexto'))
        for k, v in d.get('fases', {}).items():
            print(k, str(v)[:220])
    except Exception:
        print('\n'.join(o.splitlines()[-20:]))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

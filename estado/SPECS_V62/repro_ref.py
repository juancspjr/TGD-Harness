import subprocess, sys, os, shutil, secrets
from pathlib import Path
TGD = Path(r'C:\Users\juancarlos\TGD')
src = TGD / 'estado' / 'MOLDE_REF' / 'instalador' / 'nucleo'
dst = TGD / 'estado' / 'MOLDE_REF' / 'hijo2'
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
for p in dst.rglob('__pycache__'):
    shutil.rmtree(p, ignore_errors=True)
env = dict(os.environ)
env['PATH'] = r'C:\Python315' + os.pathsep + env.get('PATH', '')
env['TGD_CLAVE_RAIZ'] = secrets.token_hex(32)
env['TGD_STACK'] = 'agnostico'
env['TGD_RAIZ'] = str(dst)
r = subprocess.run([sys.executable, '-u', '01_Motor_SSoT/tgd_activar_hijo.py'],
                   cwd=str(dst), env=env, capture_output=True, text=True, timeout=1200)
out = r.stdout + '\n---STDERR---\n' + r.stderr
Path(TGD / 'estado' / 'MOLDE_REF' / 'repro_activar.log').write_text(out, encoding='utf-8')
print('rc', r.returncode)
print('\n'.join(out.splitlines()[-35:]))

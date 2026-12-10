import subprocess, sys, os, shutil, secrets
from pathlib import Path
TGD = Path(r'C:\Users\juancarlos\TGD')
src = TGD / 'estado' / 'MOLDE_REF' / 'instalador' / 'nucleo'
dst = TGD / 'estado' / 'MOLDE_REF' / 'hijo4'
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
for p in dst.rglob('__pycache__'):
    shutil.rmtree(p, ignore_errors=True)
clave = secrets.token_hex(32)
(TGD / 'estado' / 'MOLDE_REF' / 'hijo4_clave.txt').write_text(clave, encoding='utf-8')
env = dict(os.environ)
env['PATH'] = r'C:\Python315' + os.pathsep + env.get('PATH', '')
env['TGD_CLAVE_RAIZ'] = clave
env['TGD_STACK'] = 'agnostico'
env['TGD_RAIZ'] = str(dst)
r = subprocess.run([sys.executable, '-u', '01_Motor_SSoT/tgd_activar_hijo.py'],
                   cwd=str(dst), env=env, capture_output=True, text=True, timeout=1200)
print('activar rc', r.returncode, (r.stdout + r.stderr).splitlines()[-2:], flush=True)
for k, v in env.items():
    os.environ[k] = v
os.chdir(dst)
sys.path.insert(0, str(dst / '01_Motor_SSoT'))
import tgd_microtest_f11 as M

orig = M._correr
log = []
def grab(cmd, cwd):
    code, out = orig(cmd, cwd)
    tag = ' '.join(str(c) for c in cmd)
    if 'tgd_amend.py' in tag or 'tgd_validate.py' in tag:
        log.append(f"=== {' '.join(tag.split()[-3:])} rc={code} cwd={Path(cwd).name}\n{out}")
    return code, out
M._correr = grab
try:
    M.main()
except SystemExit as e:
    print('microtest SystemExit', e)
Path(TGD / 'estado' / 'MOLDE_REF' / 'diag_micro.log').write_text('\n'.join(log), encoding='utf-8')
print('grabadas', len(log), 'corrida(s) amend/validate')
for bloque in log:
    if 'tgd_amend' in bloque.splitlines()[0]:
        print(bloque[:900]); print('...')
        break

import subprocess, sys, os, shutil, secrets, json
from pathlib import Path
TGD = Path(r'C:\Users\juancarlos\TGD')
src = TGD / 'estado' / 'MOLDE_REF' / 'instalador' / 'nucleo'
dst = TGD / 'estado' / 'MOLDE_REF' / 'hijo3'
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
print('activar rc', r.returncode, (r.stdout + r.stderr).splitlines()[-2:])
# mismo mecanismo que la génesis, en el MISMO entorno:
os.chdir(dst)
for k, v in env.items():
    os.environ[k] = v
_code, _out = subprocess.getstatusoutput(sys.executable + " 01_Motor_SSoT/tgd_microtest_f11.py")
print('microtest inmediata: exit', _code, 'ok_true', '"ok": true' in _out, 'len', len(_out))
i = _out.find('"veredicto"')
print(_out[i:i + 400] if i >= 0 else _out[:600])
Path(TGD / 'estado' / 'MOLDE_REF' / 'micro_primera.log').write_text(_out, encoding='utf-8', errors='replace')

import os, sys, shutil, subprocess
hijo = r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\hijo'
for f in ('tgd_validate.py', 'tgd_capability_check.py'):
    shutil.copy2(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\\' + f, os.path.join(hijo, '01_Motor_SSoT', f))
clave = None
for l in open(os.path.join(hijo, 'LLAVE_HIJO.txt'), encoding='utf-8', errors='ignore'):
    if 'TGD_CLAVE_RAIZ=' in l:
        clave = l.split('=', 1)[1].strip()
env = dict(os.environ); env['TGD_RAIZ'] = hijo
if clave:
    env['TGD_CLAVE_RAIZ'] = clave
r = subprocess.run([sys.executable, '-B', '01_Motor_SSoT/tgd_validate.py', '--sin-diario', '--solo', 'A01,A03,CAP-01,CAP-05'],
                   cwd=hijo, env=env, capture_output=True, text=True, timeout=600)
o = r.stdout + r.stderr
print('HIJO rc', r.returncode)
for i, l in enumerate(o.splitlines()):
    if any(k in l for k in ('A01', 'A03', 'CAP-01', 'CAP-05', 'VEREDICTO')):
        print(' ', l[:230])

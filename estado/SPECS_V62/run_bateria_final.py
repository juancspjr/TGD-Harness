import subprocess, sys, time, os
from pathlib import Path
TALLER = r'C:\Users\juancarlos\TGD\taller'
env = dict(os.environ); env['TGD_RAIZ'] = TALLER
t0 = time.time()
r = subprocess.run([sys.executable, '-B', '01_Motor_SSoT/tgd_package.py', '--solo-pruebas', '--workers', '8'],
                   cwd=TALLER, env=env, capture_output=True, text=True)
dt = time.time() - t0
out = r.stdout + r.stderr
Path(r'C:\Users\juancarlos\TGD\estado\BATERIA_V62_FINAL.log').write_text(out, encoding='utf-8')
line = [l for l in out.splitlines() if 'BATER' in l]
print(f"WALL_S {dt:.1f} rc={r.returncode}")
print(line[-1] if line else 'SIN_LINEA_BATERIA')

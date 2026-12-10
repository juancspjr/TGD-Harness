import subprocess
import sys
import time

t0 = time.time()
with open(r'C:\Users\juancarlos\TGD\estado\BATERIA_HQ_ALGO.log', 'wb') as fh:
    p = subprocess.Popen(
        [r'C:\Python315\python.exe', '-B', r'01_Motor_SSoT\tgd_package.py',
         '--solo-pruebas', '--workers', '8'],
        cwd=r'C:\Users\juancarlos\TGD\taller',
        env={**__import__('os').environ, 'TGD_RAIZ': r'C:\Users\juancarlos\TGD\taller'},
        stdout=fh, stderr=subprocess.STDOUT)
    try:
        rc = p.wait(timeout=2400)
        print(f'BATERIA_RC={rc} SEG={round(time.time() - t0, 1)} TIMEOUT=False')
    except subprocess.TimeoutExpired:
        p.kill()
        print(f'BATERIA_RC=TIMEOUT SEG={round(time.time() - t0, 1)} TIMEOUT=True')
        sys.exit(124)

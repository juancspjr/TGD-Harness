import subprocess, sys, os
from pathlib import Path
dst = Path(r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\hijo2')
sys.path.insert(0, str(dst / '01_Motor_SSoT'))
os.chdir(dst)
env = dict(os.environ); env['TGD_RAIZ'] = str(dst)
env['PATH'] = r'C:\Python315' + os.pathsep + env.get('PATH', '')
import tgd_common as C
conn = C.connect()
print('conn abierta, estado:', C.state_hash(conn)[:12])
_code, _out = subprocess.getstatusoutput(sys.executable + " 01_Motor_SSoT/tgd_microtest_f11.py")
print('con conn abierta: exit', _code, 'ok_true_en_salida', '"ok": true' in _out)
conn.close()
_code2, _out2 = subprocess.getstatusoutput(sys.executable + " 01_Motor_SSoT/tgd_microtest_f11.py")
print('tras cerrar: exit', _code2, 'ok_true_en_salida', '"ok": true' in _out2)

import os, sys, time, json
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
import tgd_common as C

conn = C.connect(readonly=True)
t0 = time.time(); g = C.state_hash(conn); dt_gsh = round(time.time() - t0, 2)
res = {'gsh': g, 'seg_gsh': dt_gsh, 'tablas': {}}
for tabla, orden in [('changeset_spec', 'changeset_id'), ('defect_log', 'id'),
                     ('audit_findings', 'finding_id'), ('decisions', 'id')]:
    t0 = time.time(); h = C.hash_tabla(conn, tabla, orden)
    res['tablas'][tabla] = {'sha': h, 'seg': round(time.time() - t0, 2)}
C.cerrar_lector(conn)
out = sys.argv[1]
from pathlib import Path
Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('gsh', g[:16], 'seg_gsh', dt_gsh, {k: v['seg'] for k, v in res['tablas'].items()})

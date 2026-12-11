import os, sys, json, time
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_check_54 as M

SNIPPETS = {
    'H2_win': 'x = "C:\\\\temp\\\\cosa.py"\n',
    'H7_dominio': 'x = "carga de granos en silo"\ny = "meteorologia hoy"\nz = "SILO_1 activo"\n',
    'H7_largo': 'x = "' + ('granos ' * 20) + '"\n',
    'H4_backslash': 'x = "carpeta\\\\archivo.py"\n',
    'H12_hex': 'x = "' + ('a' * 64) + '"\n',
    'limpio': 'x = "hola mundo"\nimport os\n',
    'H5_H6_open': 'open("relativo.txt")\nopen("taller/x.txt", mode="r")\n',
}
res = {}
for nombre, src in SNIPPETS.items():
    res[nombre] = [list(h) for h in M._examinar_archivo('probe.py', src)]

out = sys.argv[1]
from pathlib import Path
Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('snippets ->', out, {k: len(v) for k, v in res.items()})

import sys
from pathlib import Path
ROOT = Path(sys.argv[1])
p = ROOT / '01_Motor_SSoT/tgd_battery_f11d.py'
lines = p.read_text(encoding='utf-8', newline='').splitlines(keepends=True)
idx = [i for i, l in enumerate(lines) if 'interceptar el transporte' in l]
assert len(idx) == 1, idx
i = idx[0]
assert 'try:' in lines[i - 1], lines[i - 1]
assert 'conn = J.C.connect' in lines[i - 2], lines[i - 2]
assert 'cfg = J.cargar_env()' in lines[i - 3], lines[i - 3]
ins = '            "cfg[\'TGD_JEV_API_KEY\'] = cfg.get(\'TGD_JEV_API_KEY\') or \'bateria-mock-sin-red\'"' + chr(92) + 'n"' + chr(10)
lines.insert(i - 2, ins)
p.write_text(''.join(lines), encoding='utf-8', newline='')
print('FIXP2711 edit ok at line', i - 2)
import json, hashlib
from pathlib import Path
nuc = Path(r'C:\Users\juancarlos\TGD\taller\instalador\nucleo')
sem = json.loads((nuc / 'SEMILLA_V3.json').read_text(encoding='utf-8'))
print('semilla_keys', list(sem.keys()))
for k, v in sem.items():
    if isinstance(v, list):
        print(k, 'lista', len(v), str(v[0])[:120] if v else '')
    elif isinstance(v, dict):
        print(k, 'dict', len(v), str(list(v.keys())[:6]))
    else:
        print(k, str(v)[:100])
for f in ('tgd_activar_hijo.py', 'tgd_refuerzos.py', 'tgd_microtest_f11.py'):
    a = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT') / f
    b = nuc / '01_Motor_SSoT' / f
    if a.exists() and b.exists():
        ha = hashlib.sha256(a.read_bytes()).hexdigest()[:10]
        hb = hashlib.sha256(b.read_bytes()).hexdigest()[:10]
        print(f, 'vivo_bytes', a.stat().st_size, ha, 'nucleo_bytes', b.stat().st_size, hb, 'IGUAL' if ha == hb else 'DISTINTO')
    else:
        print(f, 'vivo', a.exists(), 'nucleo', b.exists())

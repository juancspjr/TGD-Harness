from pathlib import Path
BASE = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')

def edit(fname, pairs):
    p = BASE / fname
    t = p.read_text(encoding='utf-8')
    for o, n in pairs:
        assert t.count(o) == 1, (fname, o[:70], t.count(o))
        t = t.replace(o, n, 1)
    p.write_text(t, encoding='utf-8', newline='')
    print(fname, 'ok', len(pairs))

edit('tgd_battery_f10.py', [
    ('        r_val = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],\n                       cwd=copia)',
     '        r_val = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json", "--solo", "H02"],\n                       cwd=copia)'),
])
edit('tgd_battery_f11b.py', [
    ('        vb, vsb = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],\n                         cwd=copia)',
     '        vb, vsb = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json", "--solo", "PREFLIGHT"],\n                         cwd=copia)'),
    ('        vr, vsr = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],\n                         cwd=copia)',
     '        vr, vsr = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json", "--solo", "PREFLIGHT"],\n                         cwd=copia)'),
])

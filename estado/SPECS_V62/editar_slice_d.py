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

edit('tgd_battery_f15.py', [
    ('        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], taller)',
     '        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py", "--solo", "HONESTY"], taller)'),
])
edit('tgd_battery_f16.py', [
    ('        _correr([sys.executable, "-c", codigo], taller)\n        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], taller)',
     '        _correr([sys.executable, "-c", codigo], taller)\n        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py", "--solo", "HONESTY"], taller)'),
    ('        c1, o1 = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], taller)',
     '        c1, o1 = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py", "--solo", "PATTERN"], taller)'),
])

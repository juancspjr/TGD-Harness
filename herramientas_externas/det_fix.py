# -*- coding: utf-8 -*-
"""Arregla la indentacion del parche en f15/f16."""
from pathlib import Path
for f, pref in (("tgd_battery_f15.py", "p28"), ("tgd_battery_f16.py", "p29")):
    P = Path(r"C:\Users\juancarlos\TGD\sandbox\DET\01_Motor_SSoT") / f
    s = P.read_text(encoding="utf-8")
    malo = ('                    ignore=shutil.ignore_patterns("__pycache__", "tgd_logs*"))\n'
            '        import tgd_battery as _B\n'
            '    _B._snapshot_db(RAIZ, os.path.join(d, "taller"))\n'
            'return d, os.path.join(d, "taller")')
    bueno = ('                    ignore=shutil.ignore_patterns("__pycache__", "tgd_logs*"))\n'
             '    import tgd_battery as _B\n'
             '    _B._snapshot_db(RAIZ, os.path.join(d, "taller"))\n'
             '    return d, os.path.join(d, "taller")')
    assert malo in s, f
    P.write_text(s.replace(malo, bueno, 1), encoding="utf-8")
    print(f, "indentacion corregida")

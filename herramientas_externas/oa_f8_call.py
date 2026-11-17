# -*- coding: utf-8 -*-
from pathlib import Path
import py_compile

p = Path(r"C:\Users\juancarlos\TGD\sandbox\OA\01_Motor_SSoT\tgd_battery_f8.py")
s = p.read_text(encoding="utf-8")
old = "        _py(copia, _spec_telemetria(copia, patron, cs))\n"
i = s.rfind(old)
print("occurrences:", s.count(old), "last:", i)
assert i > 0
call = ('        _completar_spec_oA(copia, os.path.join(copia, "_spec_p24.json"), "P24.6")\n')
if call not in s:
    s = s[:i + len(old)] + call + s[i + len(old):]
    p.write_text(s, encoding="utf-8")
py_compile.compile(str(p), doraise=True)
print("COMPILA")

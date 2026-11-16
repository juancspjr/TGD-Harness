# -*- coding: utf-8 -*-
"""OBJ 0 · parchea f11c en la copia de diagnóstico y pide el token (respuesta literal)."""
import json, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B2_DIAG"
F = D / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = F.read_text(encoding="utf-8")
OLD = '    _spec(copia, "_p26_absorcion.json", obj=spec)'
NEW = ('    import tgd_spec_gob as _G\n'
       '    spec = _G.construir(copia, spec["motivo"], spec["operations"], ancla=True,\n'
       '                        id_tarea="P26-SEMBRAR", contract_sync=True,\n'
       '                        prueba={"log": "BATTERY_LOTE2_CS3.log", "bateria": "P26"})\n'
       '    _spec(copia, "_p26_absorcion.json", obj=spec)')
if OLD in s and "P26-SEMBRAR" not in s:
    F.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
    print("f11c parcheado en B2_DIAG")
r = subprocess.run([sys.executable, "-B", "_diag0.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=1800)
print((r.stdout or "")[:1400])
print((r.stderr or "")[-400:])

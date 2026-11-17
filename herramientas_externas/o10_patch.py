# -*- coding: utf-8 -*-
"""O10 · completa las specs de P23.12/P24.8 (f10) y P24.9 (f9) con impacto+battery_proof
usando el constructor gobernado en la copia. No toca aserciones.
Uso: python o10_patch.py <raiz> [--apply]"""
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1]).resolve()
APPLY = "--apply" in sys.argv[2:]

HELPER = '''def _completar_spec(copia, nombre, bateria):
    """O10: cierra una spec de fixture con impacto COMPUTADO + battery_proof de la
    copia. El constructor usa la pared (no fabrica) y no agrega tarea (ancla=False)."""
    return _py(copia, (
        "import json, sys\\n"
        "sys.path.insert(0,'01_Motor_SSoT')\\n"
        "import tgd_spec_gob as G\\n"
        "old=json.load(open(" + repr(nombre) + "))\\n"
        "s=G.construir('.', old.get('motivo',''), old.get('operations',[]), "
        "ancla=False, contract_sync=bool(old.get('contract_sync')), "
        "prueba={'log':'BATTERY_O6.log','bateria':" + repr(bateria) + "})\\n"
        "json.dump(s, open(" + repr(nombre) + ", 'w'), ensure_ascii=False)\\n"
        "print('SPEC_OK', s['expect_hash'])\\n"))


'''

f10 = RAIZ / "01_Motor_SSoT" / "tgd_battery_f10.py"
s = f10.read_text(encoding="utf-8")
if "_completar_spec" not in s:
    anchor = "def _p23_12_bayes_diferencial():"
    assert anchor in s
    s = s.replace(anchor, HELPER + anchor, 1)
    a1 = ('            "json.dump(spec, open(" + repr(os.path.join(copia, '
          '"_p2312_spec.json")) + ", \'w\'))\\n"))')
    c1 = a1 + '\n        _completar_spec(copia, os.path.join(copia, "_p2312_spec.json"), "P23.12")'
    assert s.count(a1) == 1, ("P23.12 anchor", s.count(a1))
    s = s.replace(a1, c1, 1)
    a2 = ('            "json.dump(spec, open(" + repr(os.path.join(copia, '
          '"_p248_sync.json")) + ", \'w\'))\\n"))')
    c2 = a2 + '\n        _completar_spec(copia, os.path.join(copia, "_p248_sync.json"), "P24.8")'
    assert s.count(a2) == 1, ("P24.8 anchor", s.count(a2))
    s = s.replace(a2, c2, 1)
    if APPLY:
        f10.write_text(s, encoding="utf-8")
    print("f10:", "ESCRITO" if APPLY else "pendiente", len(s), "B")
else:
    print("f10: ya parcheado")

f9 = RAIZ / "01_Motor_SSoT" / "tgd_battery_f9.py"
s = f9.read_text(encoding="utf-8")
if "_completar_spec" not in s:
    anchor = "def _p24_9_ciclo_capacidades():"
    assert anchor in s
    s = s.replace(anchor, HELPER + anchor, 1)
    pares = [
        ('            "print(\'SPEC1\')\\n"))',
         '\n        _completar_spec(copia, os.path.join(copia, "_p249_declare.json"), "P24.9")'),
        ('            "print(\'SPEC2\')\\n"))',
         '\n        _completar_spec(copia, os.path.join(copia, "_p249_sync.json"), "P24.9")'),
        ('            "print(\'SPEC3\')\\n"))',
         '\n        _completar_spec(copia, os.path.join(copia, "_p249_retire.json"), "P24.9")'),
    ]
    for old, call in pares:
        assert s.count(old) >= 1, ("f9 anchor", old)
        s = s.replace(old, old + call, 1)
    # los DOS SPEC0 (sync de preparacion inicial y final)
    import re
    old0 = '            "print(\'SPEC0\')\\n"))'
    call0 = '\n        _completar_spec(copia, os.path.join(copia, "_p249_sync0.json"), "P24.9")'
    assert s.count(old0) == 2, s.count(old0)
    s = re.sub(r'(            "print\(\'SPEC0\'\)\\n"\)\))',
               lambda m: m.group(1) + call0, s, count=2)
    if APPLY:
        f9.write_text(s, encoding="utf-8")
    print("f9:", "ESCRITO" if APPLY else "pendiente", len(s), "B")
else:
    print("f9: ya parcheado")

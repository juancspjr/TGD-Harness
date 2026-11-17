# -*- coding: utf-8 -*-
"""O-A · réplica del constructor en los 4 fixtures + OBS-1 (sha real).
Uso: python oa_patch.py <raiz> [--apply]"""
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1]).resolve()
APPLY = "--apply" in sys.argv[2:]

HELPER = '''def _completar_spec_oA(copia, nombre, bateria):
    """O-A: spec del fixture con el constructor: task ancla + impacto + proof.
    No cambia la asercion; cierra GATE-PLAN/ADV/PATTERN/NEW-02/SPEC-ANCLA."""
    return _py(copia, (
        "import json, sys\\n"
        "sys.path.insert(0,'01_Motor_SSoT')\\n"
        "import tgd_spec_gob as G\\n"
        "old=json.load(open(" + repr(nombre) + "))\\n"
        "s=G.construir('.', old.get('motivo',''), old.get('operations',[]), "
        "ancla=True, id_tarea=" + repr("OA-" + bateria) + ", contract_sync=False, "
        "prueba={'log':'BATTERY_O6.log','bateria':" + repr(bateria) + "})\\n"
        "json.dump(s, open(" + repr(nombre) + ", 'w'), ensure_ascii=False)\\n"
        "print('SPEC_OK')\\n"))


'''

PATCHES = {
    "tgd_battery_f8.py": {
        "helper_before": "def _linea(salida):",
        "call_after": ('        _py(copia, _spec_telemetria(copia, patron, cs))\n',
                       '        _py(copia, _spec_telemetria(copia, patron, cs))\n'
                       '        _completar_spec_oA(copia, os.path.join(copia, "_spec_p24.json"), "P24.6")\n'),
    },
    "tgd_battery_f10.py": {
        "helper_before": "def _linea(salida):",
        "call_after": ('            "json.dump({\'spec_version\': \'9.0\', \'expect_hash\': padre, \'motivo\': "\n',
                       '            "json.dump({\'spec_version\': \'9.0\', \'expect_hash\': padre, \'motivo\': "\n'),
    },
    "tgd_battery_f11b.py": {
        "helper_before": "def _verde_total(salida):",
        "call_after": ('        _spec(copia, "_ok.json", obj=_nueva(\n',
                       '        _spec(copia, "_ok.json", obj=_nueva(\n'),
    },
    "tgd_battery_f11d.py": {
        "helper_before": "def _verde_total(salida):",
        "call_after": ('        _spec(copia, "_ok.json", obj=_nueva(\n',
                       '        _spec(copia, "_ok.json", obj=_nueva(\n'),
    },
}

for nombre, p in PATCHES.items():
    f = RAIZ / "01_Motor_SSoT" / nombre
    s = f.read_text(encoding="utf-8")
    if "_completar_spec_oA" in s:
        print(nombre, "ya parcheado")
        continue
    anchor = p["helper_before"]
    assert anchor in s, (nombre, "helper")
    s = s.replace(anchor, HELPER + anchor, 1)
    if APPLY:
        f.write_text(s, encoding="utf-8")
    print(nombre, "helper", "ESCRITO" if APPLY else "pendiente")

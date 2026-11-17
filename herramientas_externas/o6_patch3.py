# -*- coding: utf-8 -*-
"""O6 v3 · helper _spec_p26: impacto en subproceso + proof de la copia para TODA spec P26."""
import sys
from pathlib import Path

P = Path(sys.argv[1]) / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = P.read_text(encoding="utf-8")

# 1) quitar el bloque manual v2 de _sembrar_herramienta (el helper lo cubre)
i = s.find("    # O6: el impacto se COMPUTA en SUBPROCESO")
j = s.find('    _spec(copia, "_p26_absorcion.json", obj=spec)', i)
if i < 0 or j < 0:
    raise SystemExit("no se encontró el bloque v2")
s = s[:i] + s[j:]

# 2) todas las specs P26 pasan por el helper
s = s.replace("_spec(copia, ", "_spec_p26(copia, ")

# 3) insertar el helper antes de _sembrar_herramienta
HELPER = '''def _spec_p26(copia, nombre, obj):
    """O6: toda spec P26 se cierra con el impacto COMPUTADO en la copia (subproceso:
    sin modulos cacheados, leccion f15 #548) y con el proof de bateria de la copia
    cuando el impacto toca modulos contratados. No fabrica: cita la pared."""
    if isinstance(obj, dict) and "operations" in obj:
        prov = os.path.join(copia, "_p26_prov.json")
        with open(prov, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)
        _ic, _io = _py(copia, (
            "import json, sys\\n"
            "sys.path.insert(0,'01_Motor_SSoT')\\n"
            "import tgd_common as C, tgd_preflight as PF\\n"
            "c=C.connect(readonly=True)\\n"
            "spec=json.load(open('_p26_prov.json'))\\n"
            "a=PF._analisis_de_impacto(c, spec)\\n"
            "c.close()\\n"
            "print(json.dumps({'nodos':sorted(set(a.get('requeridos',[]))),"
            "'no_visibles':sorted(set(a.get('no_visibles_requeridos',[]))),"
            "'nodos_transitivos':sorted(set(a.get('nodos_transitivos',[])))}))\\n"))
        if _ic != 0:
            raise RuntimeError(f"no se pudo computar el impacto: {_io[-300:]}")
        obj["impacto"] = json.loads(_io.strip().splitlines()[-1])
        _log = os.path.join(copia, "04_Evidencia_Correcciones", "BATTERY_O1O2.log")
        if os.path.isfile(_log):
            import hashlib
            obj["battery_proof"] = {
                "bateria": "P26", "log": "BATTERY_O1O2.log",
                "gsh": obj.get("expect_hash"),
                "log_sha256": hashlib.sha256(open(_log, "rb").read()).hexdigest()}
    return _spec(copia, nombre, obj=obj)


'''
k = s.find("def _sembrar_herramienta(copia):")
if k < 0:
    raise SystemExit("no se encontró _sembrar_herramienta")
s = s[:k] + HELPER + s[k:]
P.write_text(s, encoding="utf-8")
print("v3 aplicada ·", len(s), "B")

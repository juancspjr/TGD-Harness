# -*- coding: utf-8 -*-
"""O6 v2 · impacto en SUBPROCESO sobre la copia (sin modulos cacheados) + proof de la copia."""
import sys
from pathlib import Path

P = Path(sys.argv[1]) / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = P.read_text(encoding="utf-8")
OLD = '''    # O6: el impacto se COMPUTA con el constructor gobernado (no se fabrica).
    # Misma consulta que la pared; la spec resultante lleva {nodos, no_visibles,
    # nodos_transitivos} y la tarea de anclaje del changeset.
    import tgd_spec_gob as _G6
    spec = _G6.construir(copia, spec["motivo"], spec["operations"],
                         ancla=True, id_tarea="P26-SEMBRAR", contract_sync=True)
    _spec(copia, "_p26_absorcion.json", obj=spec)'''
NEW = '''    # O6: el impacto se COMPUTA en SUBPROCESO sobre la copia (no se fabrica y
    # no se usan modulos cacheados del taller vivo: leccion f15 #548).
    _spec(copia, "_p26_absorcion_prov.json", obj=dict(spec))
    _ic, _io = _py(copia, (
        "import json, sys\\n"
        "sys.path.insert(0,'01_Motor_SSoT')\\n"
        "import tgd_common as C, tgd_preflight as PF\\n"
        "c=C.connect(readonly=True)\\n"
        "spec=json.load(open('_p26_absorcion_prov.json'))\\n"
        "a=PF._analisis_de_impacto(c, spec)\\n"
        "c.close()\\n"
        "print(json.dumps({'nodos':sorted(set(a.get('requeridos',[]))),"
        "'no_visibles':sorted(set(a.get('no_visibles_requeridos',[]))),"
        "'nodos_transitivos':sorted(set(a.get('nodos_transitivos',[])))}))\\n"))
    if _ic != 0:
        raise RuntimeError(f"no se pudo computar el impacto en la copia: {_io[-300:]}")
    import json as _j6
    spec["impacto"] = _j6.loads(_io.strip().splitlines()[-1])
    _log = os.path.join(copia, "04_Evidencia_Correcciones", "BATTERY_O1O2.log")
    if os.path.isfile(_log):
        import hashlib as _h6
        spec["battery_proof"] = {"bateria": "P26", "log": "BATTERY_O1O2.log",
                                 "gsh": spec["expect_hash"],
                                 "log_sha256": _h6.sha256(open(_log, "rb").read()).hexdigest()}
    _spec(copia, "_p26_absorcion.json", obj=spec)'''
if OLD not in s:
    raise SystemExit("no se encontró el bloque O6 v1")
P.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("v2 aplicada")

# -*- coding: utf-8 -*-
"""V3 · O5 literal: formas de dependency_add/criteria_insert + _comparar + extraer_forma."""
import json, os, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_pattern_arbiter as A

formas = {op: A.extraer_forma(op) for op in ("dependency_add", "criteria_insert")}
muestras = {
    "dependency_add": {"op": "dependency_add", "edges": [
        {"origen": "A", "destino": "B", "tipo_arista": "afecta", "motivo": "m"}]},
    "criteria_insert": {"op": "criteria_insert", "criteria": [
        {"code": "C", "decision_id": "D", "criterion": "x", "severity": "b",
         "cotejo": "y", "ventana": "z"}]},
}
comp = {op: list(A._comparar(muestras[op], op, formas[op])) for op in formas}
src = (T / "01_Motor_SSoT" / "tgd_pattern_arbiter.py").read_text(encoding="utf-8").splitlines()

def rango(a, b):
    return [{"n": i, "txt": src[i - 1]} for i in range(a, b + 1)]

out = {
    "formas_literales": formas,
    "comparar_muestra_con_campo_extra": comp,
    "extraer_forma_requeridos": rango(64, 80) + rango(128, 135),
    "comparar_codigo": rango(171, 201),
    "lectura": "no_leidos se calcula contra las lecturas del CODIGO (extraer_forma); "
               "divergentes contra los requeridos/opcionales de la FORMA. El campo extra "
               "(motivo/ventana) aparece en no_leidos Y en divergentes, pero la forma NO "
               "lo exige: divergentes lista lo que el item tiene FUERA de la forma. "
               "Las 25/6 no son 'la forma exige lo que el codigo no lee'; son 'la spec "
               "usa un campo que el codigo no lee'.",
}
(R / "estado" / "V3_O5_FORMAS.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                               encoding="utf-8")
print(json.dumps({"formas": formas, "comparar": comp}, ensure_ascii=False, indent=1))

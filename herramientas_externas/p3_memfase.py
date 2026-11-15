# -*- coding: utf-8 -*-
"""P3 · G0 de MEM-FASE: donde se construye la spec delegada y que haria falta. NO aplicado."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
res = {
    "donde": "taller/01_Motor_SSoT/tgd_memory.py:_confirmar_consulta (lineas 110-131)",
    "hechos_medidos": {
        "motivo_hardcodeado": "linea 117: 'Fase 8 · telemetría de consulta confirmada (ADR-019 §3)…'",
        "fase_que_deriva_el_gate": "_fase_de_motivo no casa 'Fase 8' → SIN-FASE",
        "ops_de_la_spec": ["pattern_usage_log (una por patron)"],
        "task_anchor": "NO existe",
        "escritura": "tgd_memory NO escribe (RI-8): construye la spec y llama a tgd_amend por subproceso",
        "cambioset_previsto": "MAX(changesets)+2 (el del trabajo real, no el de la telemetria)",
    },
    "opcion_A_MEM_FASE": {
        "cambio": ["arg --fase (default: fase del ultimo changeset aplicado via _fase_de_motivo)",
                   "motivo empieza por '<fase> · telemetria…' para que el gate la extraiga",
                   "task_upsert en la MISMA spec delegada: {id: MEM-TELEMETRIA-<MAX+1>, fase, changeset_id: MAX+1, "
                   "estado: completada, evidencia: system_pattern_usage}"],
        "por_que_misma_tx": "la task viaja en la spec que tgd_amend aplica: ancla y changeset entran juntos o no entran",
        "negativas": [
            {"id": "M1", "expected_code": "GATE_PLAN_VERDE",
             "escenario": "consulta con --fase F22-Q-V8.5 → changeset con task ancla → GATE-PLAN VERDE"},
            {"id": "M2", "expected_code": "TELEMETRIA_SIN_FASE",
             "escenario": "sin --fase y sin fase heredable → el op aborta ANTES de crear changeset (GSH no cambia)"},
            {"id": "M3", "expected_code": "DOS_ANCLAS_SIN_COLISION",
             "escenario": "dos consultas seguidas → dos changesets, dos tasks con id distinto, GATE-PLAN VERDE"}],
        "coste": "1 changeset de motor (tgd_memory.py) + proof fresco",
    },
    "opcion_B_interino": {"cambio": "--pre SIN --confirmar-consulta",
                          "efecto": "la consulta se hace y se cita por sha (R1 se cumple en el prompt derivado); "
                                    "se pierde la metrica automatica hasta A",
                          "coste": "0"},
    "recomendacion": "A antes de BAT-1: 6 modulos x R1 = 6 consultas; con el op actual serian 6 SIN-FASE + 6 reparaciones",
}
(E / "BAT_MEM_FASE_G0.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res["hechos_medidos"], ensure_ascii=False, indent=1))
print("negativas:", [n["id"] + ":" + n["expected_code"] for n in res["opcion_A_MEM_FASE"]["negativas"]])

# -*- coding: utf-8 -*-
"""O1 · evidencia del primer G-A resuelto en sandbox: P24.8 (f10)."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
res = {
    "pregunta": "P24.8 · A9-D07: el manifiesto rehusa firmar con drift de contrato",
    "antes": {"estado": "FALLA", "fired_code": "PREFLIGHT_IMPACTO_EXIGIDO",
              "causa": "el setup construye una spec sin bloque impacto (ley ADR-026/031 posterior al test)"},
    "adaptaciones_medidas": [
        {"aborto": "PREFLIGHT_IMPACTO_EXIGIDO", "cambio": "el fixture construye la spec con tgd_spec_gob"},
        {"aborto": "PREFLIGHT_IMPACTO_INCOMPLETO",
         "cambio": "el helper debe poseer contract_sync ANTES de calcular impacto (parametro nuevo)"},
        {"aborto": "PREFLIGHT_BATTERY_EXIGIDA", "cambio": "la spec declara prueba (log con [CONFORME])"}],
    "hallazgo_2": ("la mutacion clandestina del test era un COMENTARIO: invisible al AST desde ADR-066 "
                   "(contratos por AST) -> el manifiesto firmaba con razon. Se corrige el FIXTURE (mutacion "
                   "que cambia el AST), no la asercion: el test vuelve a poder ejercitar lo que dice probar"),
    "despues": {"estado": "CONFORME",
                "detalle": "mutacion sin sync -> manifiesto REHUSA CONTRACT_DRIFT_PUBLICACION (exit 1); "
                           "no reescrito durante el drift: si; restaurado -> exit 0"},
    "negativa_integridad": {"defecto_inyectado": "tgd_manifest.py: if False and _drifts (firma con drift)",
                            "resultado": "FALLA con 'FIRMA (GRAVE)' -> la pregunta sigue cazando su defecto",
                            "armada": True},
    "sandbox": "sandbox/BAT1_F10 (positiva) · sandbox/BAT1_F10_NEG (negativa)",
    "pendiente_de_aplicar": ["tgd_spec_gob: parametro contract_sync (el vivo #533 no lo tiene)",
                             "f10: P24.8 con helper + fixture AST",
                             "resto de G-A: 15 setup-aborts y 3 aserciones + 1 parser"],
}
(R / "estado" / "O1_BAT1_P248.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res["despues"], ensure_ascii=False))
print("negativa armada:", res["negativa_integridad"]["armada"])

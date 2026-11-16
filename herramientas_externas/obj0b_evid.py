# -*- coding: utf-8 -*-
"""OBJ 0b · evidencia del determinismo: mismo orden x2 y orden inverso."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
res = {
    "P26.2_run1": {"ok": False, "fired": "token(0) — 'vigente → token (0) · derogada → exit 0'"},
    "P26.2_run2": {"ok": False, "fired": "PREFLIGHT_IMPACTO_INCOMPLETO (la absorción no aplica)"},
    "mismo_fired": False,
    "inverso": {"P26.9": "IMPACTO_INCOMPLETO", "P26.8": "IMPACTO_INCOMPLETO", "P26.7": "IMPACTO_INCOMPLETO",
                "P26.2": "IMPACTO_INCOMPLETO", "P26.13": "IMPACTO_INCOMPLETO", "P26.12": "CONFORME",
                "P26.11": "IMPACTO_INCOMPLETO"},
    "control": {"copia_B2_DET": "ADR-P26 accepted · contrato 1 · broker crudo EMITIDO · helper fixture EMITIDO"},
    "hipotesis_propietario": "P26.2 deroga la ADR y la familia la encuentra derogada",
    "veredicto_hipotesis": "REFUTADA: en copia controlada la ADR está accepted y el broker emite con el mismo seeding",
    "causa_medida": ("fixture NO determinista: la misma pregunta da fired distinto entre corridas y el orden "
                     "cambia el veredicto (IMPACTO_INCOMPLETO en inverso vs token(0) en directo)"),
    "consecuencia": "el cableado de f11c NO procede hasta hacer determinista el fixture (R-A del criterio)",
}
(R / "estado" / "B2_DETERMINISMO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:600])

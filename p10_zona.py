# -*- coding: utf-8 -*-
"""P10 · zona ciega pre-#156 + priorizacion de candidatos. Solo mide y redacta spec (no aplica)."""
import sqlite3, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
T = ROOT / "taller"
EV = ROOT / "evidencias" / "P10"; EV.mkdir(parents=True, exist_ok=True)

c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
tot = c.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
con_spec = c.execute("SELECT COUNT(*) FROM changeset_spec").fetchone()[0]
min_spec = c.execute("SELECT MIN(changeset_id) FROM changeset_spec").fetchone()[0]
max_spec = c.execute("SELECT MAX(changeset_id) FROM changeset_spec").fetchone()[0]
sin_spec = tot - con_spec
c.close()

cand = json.loads((T/"CANDIDATOS_V_NEXT.json").read_text(encoding="utf-8"))
cands = cand.get("candidatos", [])
prioridad = {x.get("hallazgo"): x.get("prioridad") for x in cands}

adr = f"""# ADR-073 (borrador, NO aplicado) · Zona ciega pre-#156 declarada

## Contexto medido
- Changesets totales: {tot}; con spec persistida: {con_spec}; SIN spec: {sin_spec}.
- Ventana exacta sin spec: changeset #1 a #{min_spec - 1} (la persistencia de specs nace en #{min_spec}).
- Reinsertar esas specs seria RECONSTRUIR evidencia, no recuperarla (prohibicion 2: fabricar el artefacto que un check busca).

## Decision propuesta
Aceptar la zona ciega #1..#{min_spec - 1} como TECHO PERMANENTE con ventana declarada y motivo, bajo grandfathering medido (ADR-025/ADR-027 §3). No se reinserta nada. Todo changeset desde #{min_spec} viaja con spec anclada (SPEC-ANCLA).

## Candidatos priorizados (evidencia en CANDIDATOS_V_NEXT.json)
{json.dumps([{"hallazgo": x.get("hallazgo"), "prioridad": x.get("prioridad"), "prueba": x.get("prueba_propuesta")} for x in cands], ensure_ascii=False, indent=1)}
"""

spec = {
  "fase": "F22-Q-V8.6 · P10",
  "motivo": f"F22-Q-V8.6 P10: declara la zona ciega pre-#{min_spec - 1} con ventana y prioriza los {len(cands)} candidatos de CANDIDATOS_V_NEXT.json (no reinserta evidencia)",
  "operations": [
    {"op": "decision_upsert", "id": "ADR-073", "domain": "proceso",
     "title": f"Zona ciega pre-#{min_spec - 1} aceptada como techo con ventana declarada",
     "estado": "accepted", "decision_txt": adr},
    {"op": "meta_set", "key": "F22Q_V86_P10_ZONA_CIEGA",
     "value": f"ventana #1..#:{min_spec - 1} sin spec ({sin_spec} changesets); aceptada por ADR-073; candidatos={len(cands)}"}
  ]
}
(EV/"P10_medicion.json").write_text(json.dumps({
  "changesets_total": tot, "con_spec": con_spec, "sin_spec": sin_spec,
  "ventana_sin_spec": [1, min_spec - 1], "spec_min": min_spec, "spec_max": max_spec,
  "candidatos": cands}, ensure_ascii=False, indent=1), encoding="utf-8")
(EV/"P10_ADR-073_borrador.md").write_text(adr, encoding="utf-8")
(EV/"P10_spec_borrador.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("P10 cambios:", tot, "con spec:", con_spec, "sin spec:", sin_spec, "ventana 1..", min_spec-1)
print("P10 candidatos:", len(cands), "| prioridades:", prioridad)
print("P10 spec borrador escrito (NO aplicado)")

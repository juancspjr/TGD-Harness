# -*- coding: utf-8 -*-
"""C2 · construye spec_c2.json (ADR-074 + meta + deuda + 5 criterios + 23 caps + junctions + task + sync + impacto)."""
import json, os, sys, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
c1 = json.loads((E / "C1_CAPACIDADES.json").read_text(encoding="utf-8"))
c17 = json.loads((E / "C1_7_FORMAS.json").read_text(encoding="utf-8"))
ev = json.loads((E / "C1_EVIDENCIA.json").read_text(encoding="utf-8"))
GSH = "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08"

caps = []
for x in c1["top_down"]:
    refs = ",".join(f"CAP:EXTRACTOR_{k}_STDLIB" for k in ("CSV", "JSON", "MARKDOWN")) if x["id"] == "C13" else None
    evsha = next((ev[s]["sha256"] for s in x.get("evidencia", []) if s in ev), None)
    caps.append({
        "id": x["id"], "nombre": x["nombre"], "capa": x["capa"], "adrs": x.get("adrs", []),
        "estado": x["estado"], "funcional": x["funcional"], "evidencia": evsha,
        "gsh_prueba": GSH, "ventana": x.get("ventana", ""), "motivo_estado": (x.get("hueco") or "")[:200],
        "elements_ref": refs, "criteria": x.get("criterios", []), "modules": x.get("modulos", []),
        "ops": x.get("ops", []), "checks": x.get("checks", []),
        "edges": [d for d in x.get("depende_de", []) if d.startswith("C")],
    })

estados = {f["code"]: [f["contraejemplo_estado"], f["contraejemplo_fuente"]] for f in c17["criterios"]}
CAPS_CRIT = [
  ("CAP-01", "BIYECCION: conjunto del registro == conjunto del mapa C1, en ambos sentidos",
   "SELECT CASE WHEN COUNT(*) = 23 THEN 0 ELSE 1 END FROM capabilities; check CAP-01 (tgd_validate)"),
  ("CAP-02", "COMPLETA-EXIGE-EJECUTADO: anti-join COMPLETA - con >=1 criterio EJECUTADO = 0",
   "SELECT COUNT(*) FROM capabilities WHERE estado='COMPLETA' AND id NOT IN (SELECT cc.capability_id FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code WHERE cr.contraejemplo_estado='EJECUTADO'); check CAP-02"),
  ("CAP-03", "EVIDENCIA-FRESCA: gsh_prueba dentro de la ventana declarada vs GSH vivo",
   "SELECT COUNT(*) FROM capabilities WHERE (gsh_prueba IS NULL OR gsh_prueba <> (SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH')) AND (ventana IS NULL OR TRIM(ventana)=''); check CAP-03"),
  ("CAP-04", "SIN-HUERFANA: 0 modulos, 0 elements_ref y estado != DECLARADA = 0",
   "SELECT COUNT(*) FROM capabilities c WHERE c.estado<>'DECLARADA' AND NOT EXISTS (SELECT 1 FROM capability_modules m WHERE m.capability_id=c.id) AND (c.elements_ref IS NULL OR TRIM(c.elements_ref)=''); check CAP-04"),
  ("CAP-05", "CRITERIO-SIN-NEGATIVA: todo criteria_insert post-ventana exige contraejemplo EJECUTADO",
   "check CAP-05 (ventana CAPACIDADES_SIN_NEGATIVA_DESDE)"),
]
for code, crit, cot in CAPS_CRIT:
    estados[code] = ["EJECUTADO", "derivado"]  # N1-N5 ejecutados en C2 G1b

adr = (
 "Registro de capacidades como ciudadano de primera clase (C2). (1) Tablas capabilities + 6 junctions; "
 "los elements CAP: existentes se ENLAZAN por elements_ref, no se migran ni borran (event sourcing). "
 "(2) Op capability_upsert en tgd_telemetry (dispatch generico; precedente #84/#97); el preflight deriva "
 "OPERACIONES_VALIDAS y FORMAS por AST. (3) Checks CAP-01..05 ADITIVOS (54 previos intactos): biyeccion "
 "registro==mapa C1, COMPLETA exige criterio EJECUTADO, evidencia fresca/ventana, sin huerfanas, "
 "CRITERIO-SIN-NEGATIVA. (4) Techo de tgd_amend 57344->61440 B (excepcion ADR-058; 9 B libres medidos) "
 "con DEUDA-DIVISION-AMEND: division en <=3 modulos al proximo tope 65536 B o al acumular la proxima op "
 "que no quepa. (5) Ventana CAPACIDADES_SIN_NEGATIVA_DESDE=#524: 132 plantilla + 69 propuestos quedan "
 "deuda declarada, no amnistiados; CAP-05 rige solo hacia adelante. (6) Migracion v12: 7 tablas + 2 "
 "columnas de contraejemplo en criteria; 212 criterios sembrados desde C1.7. (7) INTEGRIDAD: la op no "
 "lee llaves; el registro no ejecuta."
)

spec = {
 "spec_version": "1.0",
 "expect_hash": GSH,
 "motivo": "F22-Q-V8.5 r3: C2 registro de capacidades (ADR-074) — capabilities + 6 junctions + CAP-01..05 + migracion v12 + techo 61440 + deuda de division",
 "operations": [
   {"op": "decision_upsert", "id": "ADR-074", "domain": "proceso",
    "title": "Registro de capacidades como ciudadano de primera clase (C2)",
    "estado": "accepted", "fecha": "2026-11-14", "decision_txt": adr},
   {"op": "meta_set", "key": "TECHO_AMEND", "value": "61440"},
   {"op": "meta_set", "key": "TECHO_AMEND_PROXIMO", "value": "65536"},
   {"op": "meta_set", "key": "CAPACIDADES_SIN_NEGATIVA_DESDE", "value": "#524"},
   {"op": "debt_insert", "debts": [{
     "id": "DEUDA-DIVISION-AMEND",
     "hallazgo": "tgd_amend.py es un monolito de 58577 B con 23+ ops y solo 9 B libres antes del techo 57344",
     "categoria": "ley_motor",
     "motivo": ("Division en <=3 modulos por dominio funcional cuando se acumule la proxima op que no quepa "
                "o el archivo supere 61440 B (tope autorizado ADR-074); proximo tope duro 65536 B sin excepciones. "
                "Precedentes: tgd_telemetry (5 ops), tgd_pattern_arbiter, tgd_battery->f8-f11."),
     "fecha": "2026-11-14", "plazo": "proximo tope 65536 B o proxima op que no quepa", "estado": "declarada"}]},
   {"op": "criteria_insert", "criteria": [
     {"code": c, "decision_id": "ADR-074", "criterion": cr, "severity": "bloqueante", "cotejo": co}
     for c, cr, co in CAPS_CRIT]},
   {"op": "capability_upsert", "capacidades": caps, "criterios_estado": estados},
   {"op": "task_upsert", "tareas": [{
     "id": "F22QV85R3-C2", "fase": "F22-Q-V8.5",
     "objetivo": "C2 registro de capacidades (ADR-074) + checks CAP-01..05 + migracion v12 + techo 61440",
     "estado": "completada", "prioridad": 1, "changeset_id": 524,
     "criterio_completitud": "changeset aplicado + validate x2 + CAP-01..05 VERDE + 54 previos intactos",
     "evidencia": "lote C2 (sandbox C2_lote VERDE; traspaso byte a byte)"}]},
 ],
 "contract_sync": True,
 "battery_proof": {"bateria": "C2_LOTE", "log": "BATTERY_C2_LOTE.log"},
}

# impacto: analisis con la funcion del preflight sobre el estado del TALLER (pre-aplicacion)
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec)
conn.close()
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
os.chdir(R)
out = R / "spec_c2.json"
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec_c2.json:", out.stat().st_size, "bytes")
print("ops:", [o["op"] for o in spec["operations"]])
print("impacto: nodos", len(spec["impacto"]["nodos"]), "| no_visibles", len(spec["impacto"]["no_visibles"]),
      "| transitivos", len(spec["impacto"]["nodos_transitivos"]))

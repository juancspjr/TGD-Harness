# -*- coding: utf-8 -*-
"""C1.6 · finaliza: barrido, formas (fix 065), checks16, mapa v3, sums."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"

# ── formas: corregir 065-1-V2 a ejecutabilidad ──
formas = json.loads((E / "C1_6_FORMAS.json").read_text(encoding="utf-8"))
for x in formas["criterios"]:
    if x["code"] == "CRIT-065-1-V2":
        x["forma_propuesta"] = "ejecutabilidad"
        x["contraejemplo_propuesto"] = "JEV endpoint 401/403 (CE1): la capa no responde y el criterio debe ir ROJO"
        x["confianza"] = "alta"
# persistir el fix
(E / "C1_6_FORMAS.json").write_text(json.dumps(formas, ensure_ascii=False, indent=1), encoding="utf-8")

# ── checks16 ──
A = ["H01", "H02", "NEW-01", "NEW-03", "NEW-04", "OBS-2", "OBS-3", "CONN-DECLARED",
     "HIJO-VERIFIED", "GATE-PLAN", "CERTEZA-SIN-NULL", "HONESTY", "ANTI-HARDCODEO",
     "PATTERN", "TASKS", "NEW-06"]
c0 = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
linea = {x["cid"]: x["detalle"] for x in c0["checks_gate"]}
# (negativa_bateria, evidencia, rojo_historico)
DATA = {
 "H01": (True, "batería: 'editar una vista a mano' + 'publicar vista falsa' → H01 ROJO (BATTERY_V86_LOTE.log); CE2/CE3", 129),
 "H02": (False, "P24.7 es positiva (H02 VERDE); 16 ROJO históricos en defect_log", 16),
 "NEW-01": (True, "batería: DROP TRIGGER + flujo clandestino → NEW-01 ROJO; P24.1 CONFORME", 18),
 "NEW-03": (False, "C5b deja NEW-03 VERDE; 22 ROJO históricos", 22),
 "NEW-04": (False, "sin caso de batería; 5 ROJO históricos", 5),
 "OBS-2": (False, "0 ROJO en todo el histórico; sin caso de batería", 0),
 "OBS-3": (False, "0 ROJO en todo el histórico; sin caso de batería", 0),
 "CONN-DECLARED": (False, "0 ROJO en todo el histórico; sin caso de batería", 0),
 "HIJO-VERIFIED": (False, "sin caso de batería; 25 ROJO históricos", 25),
 "GATE-PLAN": (False, "sin caso de batería; 166 ROJO históricos", 166),
 "CERTEZA-SIN-NULL": (False, "sin caso de batería; 30 ROJO históricos", 30),
 "HONESTY": (True, "P28.04: desviación grave → HONESTY ROJO (CONFORME en ambas baterías)", 47),
 "ANTI-HARDCODEO": (False, "0 ROJO; no hay caso CRIT-069/check 54 en las baterías", 0),
 "PATTERN": (False, "P31 FALLA en el lote; el ROJO actual es PATTERN_SIN_FORMAS (estado, no negativa controlada)", 31),
 "TASKS": (True, "changeset #510 abortado por GATE_TAREAS_FASE (negativa por puerta, no batería); 19 ROJO históricos", 19),
 "NEW-06": (True, "P24.2/P24.3 CONFORME: USAGE_DOUBLE_LOG y USAGE_VEREDICTO_JUEZ abortan", 2),
}
checks16 = []
for cid in A:
    neg, ev, rojo = DATA[cid]
    checks16.append({"cid": cid, "linea": (linea.get(cid) or "")[:300],
                     "negativa_bateria": neg, "evidencia": ev, "rojo_historico": rojo,
                     "veredicto": "NEGATIVA DEMOSTRADA" if neg else "HUECO (sin negativa controlada)"})
(E / "C1_6_CHECKS16.json").write_text(json.dumps({"total": 16, "con_negativa": sum(1 for x in checks16 if x["negativa_bateria"]),
                                                  "huecos": sum(1 for x in checks16 if not x["negativa_bateria"]),
                                                  "checks": checks16}, ensure_ascii=False, indent=1), encoding="utf-8")

# ── barrido ──
barrido = {
 "fase": "C1.6 · barrido de tablas donde pueda haber capacidad declarada",
 "tablas_escaneadas": 36,
 "elements": {"filas": 46, "capacidades": 3,
              "ids": ["CAP:EXTRACTOR_CSV_STDLIB", "CAP:EXTRACTOR_JSON_STDLIB", "CAP:EXTRACTOR_MARKDOWN_STDLIB"],
              "no_capacidades": "43 formatos de dato (cita_localizable, claim, estado_registro, ...) — diccionario, no capacidades"},
 "contracts_capability_declare": {"filas": 3, "herramientas": ["tgd_diagnostic_check.py", "tgd_jev_api.py", "tgd_microtest_f11.py"],
                                   "nota": "op_capability_declare escribe en contracts con generador='capability_declare'; son herramientas absorbidas, no capacidades nuevas"},
 "entities": {"filas": 287, "menciones_capacidad": 1, "detalle": "tgd_generate_estado.py (nodo almacen_logico; menciona 'por capacidad' en su descripcion)"},
 "otras_tablas": {"nota": "audit_findings/changesets/criteria/decisions/defect_log/dependencies/domain_bindings/impact_analyses/preflight_rejects/ssot_meta/system_patterns/tasks/views/changeset_spec/broker_events/audit_sessions: solo menciones historicas/specs, ninguna declaracion de capacidad"},
 "nuevas_vs_v2": 0,
 "conclusion": "el denominador del mapa v2 se sostiene: las 3 unicas capacidades ocultas eran los extractores (ya incorporados en C1.5); el resto son formatos o herramientas",
 "manuales_adr067": {"zips_escaneados": 11, "hallazgos": 0, "archivos_en_arbol": 0,
                      "conclusion": "los 5 manuales NUNCA se crearon: no hay artefacto perdido; ADR-067 declara lo inexistente"},
 "regla_c2": {"candidato": "CRITERIO-SIN-NEGATIVA",
              "enunciado": "todo criterio nuevo entra con su contraejemplo armado y ejecutado; si no se puede construir un estado que lo haga fallar, no es criterio",
              "forma_sustantiva": "contencion/ejecutabilidad: para cada criterio post-umbral, existe un log con ROJO armado y un VERDE limpio",
              "contraejemplo": "agregar un criterio sin log de negativa → el meta-criterio debe ir ROJO",
              "retroactivo": "habria rechazado los 5 V2 en la puerta"},
}
(E / "C1_6_BARRIDO.json").write_text(json.dumps(barrido, ensure_ascii=False, indent=1), encoding="utf-8")

# ── mapa v3 (v2 + secciones C1.6) ──
v2 = (E / "C1_MAPA.md").read_text(encoding="utf-8")
extra = ["", "## C1.6 · Barrido de tablas (0 capacidades nuevas)", "",
         "- **36 tablas** escaneadas. `elements` 46 = **3 CAP:EXTRACTOR_*** + 43 formatos de dato (diccionario, no capacidades).",
         "- `contracts` con `generador='capability_declare'` = **3 herramientas** (diagnostic_check, jev_api, microtest_f11): componentes, no capacidades nuevas.",
         "- `entities` 287: 1 mención ('tgd_generate_estado.py por capacidad'), nodo del grafo.",
         "- Resto de tablas: menciones históricas en specs/findings/logs, **ninguna declaración**.",
         "- **Nuevas vs mapa v2: 0.** Los 3 extractores ya estaban en C1.5; el denominador se sostiene.",
         "", "## C1.6 · Los 16 checks con comparación: negativa o hueco", "",
         "| Check | Negativa demostrada | Evidencia | ROJO histórico |", "|---|---|---|---:|"]
for x in checks16:
    extra.append(f"| {x['cid']} | {'SÍ' if x['negativa_bateria'] else '**NO**'} | {x['evidencia'][:95]} | {x['rojo_historico']} |")
extra += ["", f"**Resultado: {sum(1 for x in checks16 if x['negativa_bateria'])}/16 con negativa demostrada; {sum(1 for x in checks16 if not x['negativa_bateria'])}/16 huecos** (4 de ellos con 0 ROJO histórico: OBS-2, OBS-3, CONN-DECLARED, ANTI-HARDCODEO).", "",
          "## C1.6 · Los 5 manuales de ADR-067", "",
          "**Nunca se crearon.** 11 zips escaneados (custodia, taller, evidencia, descartes) y todo el árbol: **0 hallazgos** de CARGA_IDEAS, VISION_HOLISTICA, EVASION, WINDOWS_11, MANUAL_CUSTODIA. No es artefacto perdido: es **ley que declara lo inexistente**.", "",
          "## C1.6 · Regla que C2 hereda (candidata a criterio)", "",
          "**CRITERIO-SIN-NEGATIVA**: todo criterio nuevo entra con su contraejemplo armado y ejecutado; si no se puede construir un estado que lo haga fallar, no es criterio. Forma sustantiva: contención/ejecutabilidad (log con ROJO armado + VERDE limpio). Contraejemplo: agregar un criterio sin log de negativa → el meta-criterio va ROJO. Aplicada retroactivamente, habría rechazado los 5 V2."]
(E / "C1_MAPA.md").write_text(v2 + "\n".join(extra) + "\n", encoding="utf-8")

# ── sums ──
files = [E / "C1_6_BARRIDO.json", E / "C1_6_FORMAS.json", E / "C1_6_CHECKS16.json", E / "C1_MAPA.md",
         R / "c16_sweep.py", R / "c16_entities.py", R / "c16_forms.py", R / "c16_manuals.py",
         R / "c16_checks.py", R / "c16_checks2.py", R / "c16_finalize.py"]
lines = []
for f in files:
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    lines.append(f"{h}  {f.stat().st_size}  {f.relative_to(R).as_posix()}")
    print(f"{f.relative_to(R).as_posix():38s} {f.stat().st_size:7d}  {h}")
(E / "C1_6_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("con_negativa:", sum(1 for x in checks16 if x["negativa_bateria"]), "/ 16")
print("huecos:", sum(1 for x in checks16 if not x["negativa_bateria"]))
print("C1_MAPA.md v3:", (E / "C1_MAPA.md").stat().st_size)

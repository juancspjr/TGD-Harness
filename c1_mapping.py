# -*- coding: utf-8 -*-
"""C1 · mapeo bidireccional con evidencia (read-only). Bottom-up + top-down + cruce + conexiones."""
import json, hashlib, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
c0 = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
c05 = json.loads((E / "C0_5_COMPLEMENTO.json").read_text(encoding="utf-8"))
ev = json.loads((E / "C1_EVIDENCIA.json").read_text(encoding="utf-8"))

# indices
mods = {e["ruta"]: e for e in c0["elementos"] if e["en_sistema"]}
adrs = {a["id"]: a for a in c0["adrs_pdrs"]}
fallables = {x["code"]: x for x in c05["criterios_fallables"] if x["umbral"]}
checks = {ch["cid"]: ch for ch in c0["checks_gate"]}

def crit_de(adr_ids):
    out = []
    for aid in adr_ids:
        a = adrs.get(aid)
        if a: out += a["criterios"]
    return out

def mods_de(paths):
    return [p for p in paths if p in mods]

# ── BOTTOM-UP: 11 clusters por funcion observada ───────────────
BU = [
 {"id":"BU01","nombre":"GATE_IMPLEMENTACION: preflight -> amend -> contract_sync","capa":1,
  "modulos":["01_Motor_SSoT/tgd_preflight.py","01_Motor_SSoT/tgd_amend.py","01_Motor_SSoT/tgd_apply_change.py","01_Motor_SSoT/tgd_contract_scan.py"],
  "evidencia":["contract_verificar"],"ventana":"44/44 contratos; 523 eslabones","hueco":"ninguno medido"},
 {"id":"BU02","nombre":"NUCLEO_SSOT_GUARD: SSoT + guard + grafo + telemetria","capa":1,
  "modulos":["01_Motor_SSoT/tgd_common.py","01_Motor_SSoT/tgd_telemetry.py","01_Motor_SSoT/tgd_graph.py","01_Motor_SSoT/tgd_checks_v2.py","01_Motor_SSoT/tgd_connections_check.py","01_Motor_SSoT/tgd_connections_index.py"],
  "evidencia":[],"ventana":"GSH 833f1bd3; guard 105","hueco":"no listada en la lista del Propietario"},
 {"id":"BU03","nombre":"VALIDACION_FORENSE: 54 checks + diccionario + tareas","capa":1,
  "modulos":["01_Motor_SSoT/tgd_validate.py","01_Motor_SSoT/tgd_diagnostic_check.py","01_Motor_SSoT/tgd_check_54.py","01_Motor_SSoT/tgd_dict_check.py","01_Motor_SSoT/tgd_tasks_check.py"],
  "evidencia":["dict_check"],"ventana":"54/54 checks; dict VERDE","hueco":"34/54 checks sin denominador"},
 {"id":"BU04","nombre":"BATERIA_ADVERSARIAL: 95 casos sobre copias","capa":4,
  "modulos":["01_Motor_SSoT/tgd_battery.py","01_Motor_SSoT/tgd_battery_f8.py","01_Motor_SSoT/tgd_battery_f9.py","01_Motor_SSoT/tgd_battery_f10.py","01_Motor_SSoT/tgd_battery_f11.py","01_Motor_SSoT/tgd_battery_f11b.py","01_Motor_SSoT/tgd_battery_f11c.py","01_Motor_SSoT/tgd_battery_f11d.py","01_Motor_SSoT/tgd_battery_f15.py","01_Motor_SSoT/tgd_battery_f16.py","01_Motor_SSoT/tgd_microtest_f11.py"],
  "evidencia":[],"ventana":"70/95 (lote) vs 69/95 (baseline)","hueco":"25 fallas pre-existentes; P31"},
 {"id":"BU05","nombre":"DOMINIO_ABSORCION: extractor + adapter + runner M0-M4","capa":3,
  "modulos":["06_Herramientas_Auditor/tgd_domain_extractor.py","06_Herramientas_Auditor/tgd_domain_adapter.py","06_Herramientas_Auditor/tgd_domain_runner.py","06_Herramientas_Auditor/tgd_domain_diag.py","06_Herramientas_Auditor/tgd_domain_evaluator.py","06_Herramientas_Auditor/tgd_criteria_runner.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_extractor.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_adapter.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_diag.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_evaluator.py","06_Herramientas_Auditor/kit_dominios/tgd_criteria_runner.py","07_Mecanismos_Dominio/tgd_domain_extractor.py","07_Mecanismos_Dominio/tgd_domain_adapter.py","07_Mecanismos_Dominio/tgd_domain_runner.py","07_Mecanismos_Dominio/tgd_domain_diag.py","07_Mecanismos_Dominio/tgd_domain_evaluator.py","07_Mecanismos_Dominio/tgd_criteria_runner.py"],
  "evidencia":["domain_runner_help"],"ventana":"3 copias padre + 1 hijo","hueco":"duplicacion; solo Python"},
 {"id":"BU06","nombre":"MEMORIA_PATRONES_AUTOMEJORA: memoria + compilador + arbitro + evolve","capa":4,
  "modulos":["01_Motor_SSoT/tgd_memory.py","01_Motor_SSoT/tgd_memory_compiler.py","01_Motor_SSoT/tgd_pattern_arbiter.py","01_Motor_SSoT/tgd_evolve.py"],
  "evidencia":["memory_help","memory_compiler_help","pattern_arbiter_help","evolve_help"],
  "ventana":"42 patrones; 0 operation_type","hueco":"PATTERN_SIN_FORMAS; evolve ROTA (NEW-E)"},
 {"id":"BU07","nombre":"PROYECCION_DOCUMENTACION: vistas + estado + tarjeta","capa":5,
  "modulos":["01_Motor_SSoT/tgd_generate_views.py","01_Motor_SSoT/tgd_generate_estado.py","01_Motor_SSoT/tgd_generate_project_docs.py","06_Herramientas_Auditor/tgd_unificar_vistas.py","06_Herramientas_Auditor/tgd_agents_card.py"],
  "evidencia":["unificar_verificar","agents_card_stale"],"ventana":"16/16 vistas","hueco":"ninguno medido"},
 {"id":"BU08","nombre":"ORQUESTACION_ROL: orquestador + cierre + init/restore","capa":4,
  "modulos":["01_Motor_SSoT/tgd_orchestrator.py","06_Herramientas_Auditor/tgd_cierre_sesion.py","01_Motor_SSoT/tgd_init.py","01_Motor_SSoT/tgd_seed_data.py","01_Motor_SSoT/tgd_restore.py","01_Motor_SSoT/tgd_sanitize.py"],
  "evidencia":["orchestrator_help","cierre_help","restore_help"],"ventana":"roles declarados; sin codigo de rol","hueco":"separacion de roles no implementada"},
 {"id":"BU09","nombre":"EMPAQUETADO_ENTREGA: zip + manifiesto firmado","capa":5,
  "modulos":["01_Motor_SSoT/tgd_package.py","01_Motor_SSoT/tgd_manifest.py"],
  "evidencia":["package_help"],"ventana":"zip ca5e3c95; GSH zip==vivo","hueco":"sin recibo externo"},
 {"id":"BU10","nombre":"OBSERVABILIDAD_AUDITORIA: router + scanner + trigger + progreso + audit","capa":5,
  "modulos":["06_Herramientas_Auditor/tgd_router_intencion.py","06_Herramientas_Auditor/tgd_scanner_contexto.py","06_Herramientas_Auditor/tgd_sugeridor_patrones.py","06_Herramientas_Auditor/tgd_trigger_engine.py","06_Herramientas_Auditor/tgd_view_progreso.py","06_Herramientas_Auditor/tgd_agents_conforme.py","06_Herramientas_Auditor/tgd_ley9_check.py","06_Herramientas_Auditor/validar_json_v2.py","01_Motor_SSoT/tgd_audit.py","01_Motor_SSoT/tgd_obs.py"],
  "evidencia":["router_json","view_progreso","trigger_estado","audit_verificar","agents_conforme_help","ley9_help"],
  "ventana":"6 dormidos (0 refs)","hueco":"audit --verificar ROJO; agents_conforme ROJO; 6 sin refs"},
 {"id":"BU11","nombre":"ADAPTADORES_EXTERNOS: JEV + broker","capa":3,
  "modulos":["01_Motor_SSoT/tgd_jev_api.py","01_Motor_SSoT/tgd_broker.py"],
  "evidencia":["jev_api_help","broker_help"],"ventana":"JEV 401/403; broker P26 fallas","hueco":"endpoint JEV real; broker pre-existente"},
]

def estado_bu(b):
    e = b["id"]
    if e == "BU05": return "DUPLICADA", "3 copias padre identicas (510308c7) + 1 hijo (e5ac2268)"
    if e == "BU06": return "PARCIAL", "memoria/arbitro operan; evolve ROTA (NEW-E); PATTERN_SIN_FORMAS"
    if e == "BU11": return "ROTA", "JEV endpoint no operativo (401/403); casos broker P26 fallan pre-existente"
    if e == "BU10": return "PARCIAL", "router/progreso/trigger operan; audit --verificar ROJO; 6 dormidos"
    if e == "BU04": return "PARCIAL", "70/95; 25 fallas pre-existentes (V01)"
    if e == "BU03": return "PARCIAL", "54 checks; 34 sin denominador"
    if e == "BU08": return "PARCIAL", "orquestador y cierre existen; roles sin codigo"
    if e == "BU09": return "COMPLETA", "zip verificado; GSH zip==vivo; sin recibo externo (ley 9)"
    if e == "BU07": return "COMPLETA", "16/16 vistas; unificar VERDE; tarjeta STALE VERDE"
    if e == "BU02": return "COMPLETA", "GSH/guard/contratos medidos"
    if e == "BU01": return "COMPLETA", "lote aplicado por la puerta; 0 drifts"
    return "PARCIAL", ""

for b in BU:
    b["modulos"] = mods_de(b["modulos"])
    b["n_modulos"] = len(b["modulos"])
    b["ops"] = sorted({o for m in b["modulos"] for o in mods[m].get("ops", [])})
    b["checks"] = sorted({x for m in b["modulos"] for x in mods[m].get("checks", [])})
    b["estado"], b["motivo"] = estado_bu(b)
    b["evidencia_detalle"] = {k: ev.get(k) for k in b["evidencia"] if k in ev}

# ── TOP-DOWN: 23 capacidades del Propietario ───────────────────
TD = [
 {"id":"C01","nombre":"flujos automáticos con intervención mínima","capa":4,"adrs":["ADR-043","PDR-001","ADR-060"],"modulos":["01_Motor_SSoT/tgd_orchestrator.py","06_Herramientas_Auditor/tgd_cierre_sesion.py","06_Herramientas_Auditor/tgd_trigger_engine.py"],"checks":["CICLO-7-PUERTAS","GATE-PLAN"],"estado":"PARCIAL","evidencia":["orchestrator_help","trigger_estado"],"ventana":"roles declarados; sin codigo de rol","hueco":"separacion de roles + jueces de contexto"},
 {"id":"C02","nombre":"validación multi-elemento por tarea atómica","capa":1,"adrs":["ADR-048","ADR-060","ADR-006"],"modulos":["01_Motor_SSoT/tgd_validate.py","01_Motor_SSoT/tgd_checks_v2.py","01_Motor_SSoT/tgd_diagnostic_check.py","01_Motor_SSoT/tgd_check_54.py","01_Motor_SSoT/tgd_dict_check.py","01_Motor_SSoT/tgd_tasks_check.py"],"checks":["GATE-PLAN","CICLO-7-PUERTAS","ANTI-HARDCODEO","TASKS"],"estado":"PARCIAL","evidencia":["dict_check"],"ventana":"54 checks; 20 con denominador","hueco":"34 checks sin denominador"},
 {"id":"C03","nombre":"ataques con medición de suficiencia","capa":4,"adrs":["ADR-051","ADR-021","PDR-002"],"modulos":["01_Motor_SSoT/tgd_battery.py","01_Motor_SSoT/tgd_battery_f8.py","01_Motor_SSoT/tgd_battery_f9.py","01_Motor_SSoT/tgd_battery_f10.py","01_Motor_SSoT/tgd_battery_f11.py","01_Motor_SSoT/tgd_battery_f11b.py","01_Motor_SSoT/tgd_battery_f11c.py","01_Motor_SSoT/tgd_battery_f11d.py","01_Motor_SSoT/tgd_battery_f15.py","01_Motor_SSoT/tgd_battery_f16.py","01_Motor_SSoT/tgd_jev_api.py"],"checks":["ADVERSARIAL-VERIFIED"],"estado":"PARCIAL","evidencia":["jev_api_help"],"ventana":"70/95 bateria; JEV no operativo","hueco":"suficiencia JEV (residual<eps) no medible sin endpoint"},
 {"id":"C04","nombre":"plan adaptativo por ciclo","capa":4,"adrs":["ADR-060","ADR-046","ADR-048","ADR-043"],"modulos":["01_Motor_SSoT/tgd_orchestrator.py","01_Motor_SSoT/tgd_diagnostic_check.py"],"checks":["CICLO-7-PUERTAS","GATE-PLAN"],"estado":"PARCIAL","evidencia":["orchestrator_help"],"ventana":"CICLO-7 y GATE-PLAN VERDE; audit_reasoning 133","hueco":"re-derivacion adaptativa no medida"},
 {"id":"C05","nombre":"JEV como selector de rutas","capa":3,"adrs":["ADR-021","ADR-044","ADR-065"],"modulos":["01_Motor_SSoT/tgd_jev_api.py"],"checks":[],"estado":"ROTA","evidencia":["jev_api_help"],"ventana":"endpoint 401/403; 0 lectores de gate (PDR-041)","hueco":"endpoint real + lector de gate"},
 {"id":"C06","nombre":"análisis de hipótesis","capa":1,"adrs":["ADR-024","ADR-030","ADR-050"],"modulos":["01_Motor_SSoT/tgd_audit.py","01_Motor_SSoT/tgd_diagnostic_check.py"],"checks":["HONESTY","DIAG-VERIFIED"],"estado":"PARCIAL","evidencia":["audit_verificar"],"ventana":"373 findings; 110 null","hueco":"audit --verificar ROJO por logs de evidencia ausentes"},
 {"id":"C07","nombre":"sandbox","capa":1,"adrs":["ADR-026","PDR-003","ADR-016"],"modulos":["01_Motor_SSoT/tgd_apply_change.py","01_Motor_SSoT/tgd_sanitize.py","01_Motor_SSoT/tgd_battery.py"],"checks":[],"estado":"COMPLETA","evidencia":[],"ventana":"sandbox2 A==B (P11); 95 casos sobre copias","hueco":"sanitize sin --help verificable"},
 {"id":"C08","nombre":"implementación determinista con huella","capa":1,"adrs":["ADR-015","ADR-068","ADR-031","ADR-039"],"modulos":["01_Motor_SSoT/tgd_amend.py","01_Motor_SSoT/tgd_apply_change.py","01_Motor_SSoT/tgd_contract_scan.py","01_Motor_SSoT/tgd_preflight.py"],"checks":["H01","PREFLIGHT","SPEC-ANCLA"],"estado":"COMPLETA","evidencia":["contract_verificar"],"ventana":"9 archivos byte-a-byte; #522/#523","hueco":"ninguno medido"},
 {"id":"C09","nombre":"absorción de documentación de dominios","capa":3,"adrs":["ADR-018","ADR-028","ADR-049","ADR-071"],"modulos":["06_Herramientas_Auditor/tgd_domain_extractor.py","06_Herramientas_Auditor/tgd_domain_adapter.py","06_Herramientas_Auditor/tgd_domain_runner.py","06_Herramientas_Auditor/tgd_domain_diag.py","06_Herramientas_Auditor/tgd_domain_evaluator.py","06_Herramientas_Auditor/tgd_criteria_runner.py"],"checks":["NEW-04"],"estado":"DUPLICADA","evidencia":["domain_runner_help"],"ventana":"3 copias padre + 1 hijo; solo Python","hueco":"deduplicar; extractores no-Python"},
 {"id":"C10","nombre":"grafos adaptativos por stack","capa":1,"adrs":["ADR-004","ADR-032","ADR-033","ADR-035"],"modulos":["01_Motor_SSoT/tgd_graph.py"],"checks":["H07","OBS-2","OBS-3"],"estado":"PARCIAL","evidencia":[],"ventana":"408 nodos; 97 aristas usa","hueco":"sin adaptadores por stack"},
 {"id":"C11","nombre":"documentación gestionada por modificación de archivos","capa":5,"adrs":["ADR-010","ADR-064","ADR-067","ADR-028"],"modulos":["01_Motor_SSoT/tgd_generate_views.py","01_Motor_SSoT/tgd_generate_estado.py","01_Motor_SSoT/tgd_generate_project_docs.py","06_Herramientas_Auditor/tgd_unificar_vistas.py"],"checks":["H01"],"estado":"COMPLETA","evidencia":["unificar_verificar"],"ventana":"16/16 vistas; biyeccion","hueco":"ninguno medido"},
 {"id":"C12","nombre":"generador de paquetes Linux/Windows para dominios nuevos","capa":5,"adrs":["ADR-038","ADR-057","ADR-016"],"modulos":["01_Motor_SSoT/tgd_package.py"],"checks":["OBS-1","HIJO-VERIFIED"],"estado":"PARCIAL","evidencia":["package_help"],"ventana":"zip ca5e3c95; GSH zip==vivo","hueco":"instalador Windows standalone no existe (medido)"},
 {"id":"C13","nombre":"multi-lenguaje","capa":3,"adrs":["ADR-008","ADR-003","ADR-069"],"modulos":[],"checks":["F09","MONO"],"estado":"DECLARADA","evidencia":[],"ventana":"44 contratos Python; 0 TS/Rust","hueco":"extractores/contratos no-Python"},
 {"id":"C14","nombre":"adquisición de skills/MCP/plugins/tools con registro permisivo","capa":3,"adrs":["ADR-011","ADR-053","PDR-004","PDR-008"],"modulos":["06_Herramientas_Auditor/tgd_scanner_contexto.py","01_Motor_SSoT/tgd_broker.py"],"checks":[],"estado":"PARCIAL","evidencia":["scanner_mostrar","broker_help"],"ventana":"registro 29 entradas","hueco":"broker P26 falla pre-existente; registro permisivo no probado"},
 {"id":"C15","nombre":"gestión de decisiones","capa":1,"adrs":["ADR-000","ADR-001","ADR-006","ADR-050"],"modulos":["01_Motor_SSoT/tgd_amend.py","01_Motor_SSoT/tgd_diagnostic_check.py"],"checks":["INTEGRIDAD-DECISION","NEW-01"],"estado":"PARCIAL","evidencia":[],"ventana":"83 decisiones; 54 con criterios","hueco":"29 ADRs sin criterios"},
 {"id":"C16","nombre":"autoregeneración ante rompimiento","capa":4,"adrs":["ADR-016","ADR-025","ADR-026","ADR-073"],"modulos":["01_Motor_SSoT/tgd_restore.py","01_Motor_SSoT/tgd_sanitize.py","01_Motor_SSoT/tgd_evolve.py"],"checks":["F05"],"estado":"ROTA","evidencia":["evolve_help"],"ventana":"evolve exit 1 (NEW-E)","hueco":"evolve rechaza el arbol por rastro ADR-069"},
 {"id":"C17","nombre":"automejora del TGD","capa":4,"adrs":["PDR-005","ADR-018","ADR-027","ADR-019"],"modulos":["01_Motor_SSoT/tgd_evolve.py","01_Motor_SSoT/tgd_memory_compiler.py","01_Motor_SSoT/tgd_pattern_arbiter.py"],"checks":[],"estado":"PARCIAL","evidencia":["evolve_help","pattern_arbiter_help"],"ventana":"evolve ROTA; PATTERN_SIN_FORMAS","hueco":"evolve + formas"},
 {"id":"C18","nombre":"memoria de patrones agnósticos","capa":4,"adrs":["ADR-018","ADR-027","ADR-019","ADR-046"],"modulos":["01_Motor_SSoT/tgd_memory.py","01_Motor_SSoT/tgd_memory_compiler.py","01_Motor_SSoT/tgd_pattern_arbiter.py"],"checks":["NEW-05","PATTERN"],"estado":"PARCIAL","evidencia":["memory_help","pattern_arbiter_help"],"ventana":"42 patrones; 36 operation sin operation_type","hueco":"sembrar operation_type (fase propia)"},
 {"id":"C19","nombre":"memoria de proyecto","capa":4,"adrs":["ADR-018","ADR-019","ADR-MICROTEST-CTX","ADR-028"],"modulos":["01_Motor_SSoT/tgd_memory.py","01_Motor_SSoT/tgd_memory_compiler.py"],"checks":["NEW-05","NEW-06"],"estado":"PARCIAL","evidencia":["memory_help","memory_compiler_help"],"ventana":"TGD_Pattern_Vault; 0 uso fresco medido","hueco":"sin evidencia de uso fresco"},
 {"id":"C20","nombre":"generador de harness/skills adaptativo por dominio","capa":5,"adrs":["ADR-028","ADR-071","ADR-067"],"modulos":["06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_extractor.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_adapter.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_diag.py","06_Herramientas_Auditor/kit_dominios/tgd_domain_evaluator.py","06_Herramientas_Auditor/kit_dominios/tgd_criteria_runner.py"],"checks":[],"estado":"DUPLICADA","evidencia":["domain_runner_help"],"ventana":"kit = copia de 07 (6x2)","hueco":"generacion adaptativa no medida"},
 {"id":"C21","nombre":"gestión de cualquier arquitectura","capa":2,"adrs":["ADR-008"],"modulos":[],"checks":[],"estado":"DECLARADA","evidencia":[],"ventana":"hexagonal declarada; solo Python","hueco":"adaptadores por arquitectura"},
 {"id":"C22","nombre":"sistema adversarial determinista","capa":4,"adrs":["ADR-051","PDR-002","ADR-006","ADR-024"],"modulos":["01_Motor_SSoT/tgd_battery.py","01_Motor_SSoT/tgd_battery_f8.py","01_Motor_SSoT/tgd_battery_f9.py","01_Motor_SSoT/tgd_battery_f10.py","01_Motor_SSoT/tgd_battery_f11.py","01_Motor_SSoT/tgd_battery_f11b.py","01_Motor_SSoT/tgd_battery_f11c.py","01_Motor_SSoT/tgd_battery_f11d.py","01_Motor_SSoT/tgd_battery_f15.py","01_Motor_SSoT/tgd_battery_f16.py"],"checks":["ADVERSARIAL-VERIFIED"],"estado":"PARCIAL","evidencia":[],"ventana":"70/95; A==B (P11)","hueco":"P31 pre-existente; 25 fallas"},
 {"id":"C23","nombre":"orquestación y separación de roles con jueces de contexto acumulativo","capa":4,"adrs":["ADR-043","ADR-044","ADR-050","PDR-002"],"modulos":["01_Motor_SSoT/tgd_orchestrator.py"],"checks":[],"estado":"DECLARADA","evidencia":["orchestrator_help"],"ventana":"roles declarados; sin codigo de rol","hueco":"implementar roles + jueces de contexto"},
]

for t in TD:
    t["modulos"] = mods_de(t["modulos"])
    t["n_modulos"] = len(t["modulos"])
    t["ops"] = sorted({o for m in t["modulos"] for o in mods[m].get("ops", [])})
    cs = crit_de(t["adrs"])
    t["criterios"] = [x["code"] for x in cs]
    t["n_criterios"] = len(cs)
    t["n_fallables"] = sum(1 for x in cs if x.get("puede_fallar"))
    t["evidencia_detalle"] = {k: ev.get(k) for k in t["evidencia"] if k in ev}
    # conexiones por imports de sus modulos
    t["depende_de"] = []
    t["conexiones_detalle"] = []

# conexiones: modulo -> capacidades; imports -> capacidades
mod2caps = {}
for t in TD + [{"id": b["id"], "modulos": b["modulos"]} for b in BU]:
    for m in t["modulos"]:
        mod2caps.setdefault(m, []).append(t["id"])
for t in TD:
    deps = set()
    for m in t["modulos"]:
        for imp in mods[m].get("imports", []):
            stem = imp.split(".")[-1]
            for m2, caps in mod2caps.items():
                if Path(m2).stem == stem:
                    for cap in caps:
                        if cap != t["id"]: deps.add(cap)
    t["depende_de"] = sorted(deps)

# ── CRUCE ──────────────────────────────────────────────────────
def cruce(t):
    bu = []
    for b in BU:
        if set(t["modulos"]) & set(b["modulos"]):
            bu.append(b["id"])
    if bu and t["modulos"]: return "CONFIRMADA", bu
    if t["modulos"]: return "CONFIRMADA (solo codigo)", bu
    return "DECLARADA SIN IMPLEMENTAR", bu

for t in TD:
    t["cruce"], t["bottom_up"] = cruce(t)

# ── HUECOS ─────────────────────────────────────────────────────
huecos = {
 "declarado_sin_implementar": [t["id"] for t in TD if not t["modulos"]],
 "real_sin_lista_top_down": [b["id"] for b in BU if not any(b["id"] in t["bottom_up"] for t in TD)],
 "duplicado": [b["id"] for b in BU if b["estado"] == "DUPLICADA"] + [t["id"] for t in TD if t["estado"] == "DUPLICADA"],
 "roto": [t["id"] for t in TD if t["estado"] == "ROTA"] + [b["id"] for b in BU if b["estado"] == "ROTA"],
 "desconectado_elementos": [e["ruta"] for e in c0["elementos"] if e["en_sistema"] and e["refs_codigo"] == 0],
 "sin_juez_adrs": [a["id"] for a in c0["adrs_pdrs"] if a["n_criterios"] > 0 and a["n_criterios_fallables"] == 0][:40],
 "sin_denominador_checks": [x["cid"] for x in c0["checks_gate"] if not x["denominador_declarado"]],
 "no_verificado": c0["no_verificado"],
}

# ── salida ─────────────────────────────────────────────────────
C1 = {
 "meta": {"fase": "C1 · mapeo a capacidades con evidencia", "gsh": c0["meta"]["gsh"],
          "c0_sha256": hashlib.sha256((E/"C0_ELEMENTOS.json").read_bytes()).hexdigest(),
          "c05_sha256": hashlib.sha256((E/"C0_5_COMPLEMENTO.json").read_bytes()).hexdigest(),
          "nota": "estados asignados con evidencia (modulos/criterios/checks/comandos); no por nombre"},
 "bottom_up": BU, "top_down": TD, "huecos": huecos,
}
(E/"C1_CAPACIDADES.json").write_text(json.dumps(C1, ensure_ascii=False, indent=1), encoding="utf-8")

# MD
L = ["# C1 · MAPA DE CAPACIDADES (bidireccional, con evidencia)", "",
     f"GSH `{c0['meta']['gsh']}` · C0 `{C1['meta']['c0_sha256'][:12]}…` · C0.5 `{C1['meta']['c05_sha256'][:12]}…`", "",
     "| ID | Capacidad | Capa | Estado | Crit. fallables | Módulos | Checks | Evidencia | Hueco |",
     "|---|---|---|---|---:|---:|---:|---|---|"]
for t in TD:
    evs = ", ".join(t["evidencia"]) or "—"
    L.append(f"| {t['id']} | {t['nombre']} | {t['capa']} | **{t['estado']}** | {t['n_fallables']}/{t['n_criterios']} | {t['n_modulos']} | {len(t['checks'])} | {evs} | {(t['hueco'] or '')[:90]} |")
L += ["", "## Bottom-up (función observada)", "",
      "| ID | Capacidad observada | Capa | Estado | Módulos | Ventana |", "|---|---|---|---|---:|---|"]
for b in BU:
    L.append(f"| {b['id']} | {b['nombre']} | {b['capa']} | **{b['estado']}** | {b['n_modulos']} | {b['ventana']} |")
(E/"C1_MAPA.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(E/"C1_HUECOS.json").write_text(json.dumps(huecos, ensure_ascii=False, indent=1), encoding="utf-8")
print("C1_CAPACIDADES.json:", (E/"C1_CAPACIDADES.json").stat().st_size)
print("C1_MAPA.md:", (E/"C1_MAPA.md").stat().st_size)
print("TD:", len(TD), "| BU:", len(BU))
print("estados TD:", {s: sum(1 for t in TD if t["estado"] == s) for s in sorted({t["estado"] for t in TD})})
print("estados BU:", {s: sum(1 for b in BU if b["estado"] == s) for s in sorted({b["estado"] for b in BU})})
print("huecos:", {k: len(v) for k, v in huecos.items()})

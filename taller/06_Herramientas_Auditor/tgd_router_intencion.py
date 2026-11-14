#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_router_intencion.py — F22-Q-V8.3 (Bloque E, pliego §3.7).
# Puertas cerradas con el camino iluminado: clasifica una petición en lenguaje
# natural contra una TAXONOMÍA CERRADA determinista (sin LLM) y devuelve el
# camino REAL — ops, comandos, checks que se dispararán, requisitos y errores
# probables con su escalón. La regla dura: las ops se derivan por AST de
# tgd_amend.py + tgd_telemetry.py — el router NO puede citar una op inexistente
# (check ROUTER-CONFORME; negativa: op inventada → ROJO).
# Vive en 06_Herramientas_Auditor/ (observador, precedente #338/339, ADR-053).
import argparse
import ast
import json
import sys
from pathlib import Path, PurePath

# ── Los 5 flujos del pliego (taxonomía cerrada) ──
FLUJOS = {
 "U1": {
  "nombre": "instalar el taller",
  "patrones": ("instalar", "instalación", "setup", "descomprimir el paquete",
               "arrancar", "primera vez", "onboarding"),
  "ops": ["meta_set"],
  "comandos": ["INSTALAR.sh (o descomprimir + TGD_CLAVE_RAIZ)",
               "01_Motor_SSoT/tgd_validate.py"],
  "checks": ["NEW-01", "NEW-02", "HIJO-VERIFIED"],
  "requisitos": ["clave raíz exportada", "árbol completo del paquete"],
  "errores": [("clave ausente", "RuntimeError fail-closed: exportar TGD_CLAVE_RAIZ"),
              ("GSH distinto", "paquete corrupto: re-descargar y comparar sumas")]},
 "U2": {
  "nombre": "incorporar software nuevo al taller",
  "patrones": ("software nuevo", "herramienta nueva", "módulo nuevo",
               "agregar", "declarar herramienta", "capability"),
  "ops": ["capability_declare", "criteria_insert", "task_upsert"],
  "comandos": ["06_Herramientas_Auditor/tgd_scanner_contexto.py (sonda)",
               "01_Motor_SSoT/tgd_amend.py <spec.json>"],
  "checks": ["PARED-PUERTA", "ADVERSARIAL-VERIFIED", "ANTI-HARDCODEO"],
  "requisitos": ["spec con expect_hash", "preflight APROBADO",
                 "batería de la mutación"],
  "errores": [("op fantasma", "PREFLIGHT_OP_FANTASMA: revisar el nombre de la op"),
              ("fanout excedido", "delegación con import diferido (precedente F13)")]},
 "U3": {
  "nombre": "mutar software existente",
  "patrones": ("cambiar", "mutar", "modificar", "arreglar", "corregir",
               "refactor", "actualizar el motor"),
  "ops": ["task_upsert", "contract_sync"],
  "comandos": ["01_Motor_SSoT/tgd_amend.py <spec.json> (con contract_sync)"],
  "checks": ["NEW-02 CONTRACT_DRIFT", "ADVERSARIAL-VERIFIED", "GATE-PLAN"],
  "requisitos": ["spec con expect_hash vigente", "batería ligada (battery_proof)"],
  "errores": [("STATE_OUTDATED", "re-redactar la spec sobre el GSH vigente"),
              ("CONTRACT_DRIFT", "contract_sync en la misma TX, nunca --sincronizar")]},
 "U4": {
  "nombre": "absorber un dominio",
  "patrones": ("absorber", "absorción", "normativa", "dominio", "pdf",
               "reglas del negocio", "descriptor"),
  "ops": ["absorcion_abrir", "criteria_insert", "entity_upsert",
          "dependency_add", "absorcion_cerrar"],
  "comandos": ["06_Herramientas_Auditor/tgd_domain_extractor.py",
               "06_Herramientas_Auditor/tgd_domain_runner.py (M0→M4)",
               "06_Herramientas_Auditor/tgd_criteria_runner.py",
               "01_Motor_SSoT/tgd_amend.py <spec_absorcion.json>"],
  "checks": ["NEW-04 DOMINIO_ANCLADO", "GATE-PLAN",
             "ADVERSARIAL-VERIFIED si toca motor"],
  "requisitos": ["descriptor con tipos", "≥3 ops reales del dominio",
                 "fuentes ancladas por sha256"],
  "errores": [("sin patrones heredados", "ABSORCION_SIN_PATRONES: el descriptor debe traer reglas"),
              ("categoría fuera de taxonomía", "enmienda ADR-018 por la puerta")]},
 "U5": {
  "nombre": "operar el taller / cerrar la sesión",
  "patrones": ("cerrar", "cierre", "publicar", "entregar", "empaquetar",
               "vistas", "informe", "validar"),
  "ops": ["task_upsert"],
  "comandos": ["06_Herramientas_Auditor/tgd_cierre_sesion.py --fase <fase>",
               "(interna: views → connections_index → estado → manifest)"],
  "checks": ["H01", "NEW-02", "OBS-1", "GATE-PLAN", "CICLO-7-PUERTAS"],
  "requisitos": ["validate VERDE ×2", "GSH zip == GSH vivo", "resguardo upload/"],
  "errores": [("VIEW_EDITED", "regenerar vistas antes de empaquetar"),
              ("placeholder en deliverables", "OBS-1: sha256 hex-64 real")]}}


def canon(p) -> str:
    return PurePath(str(p).replace("\\", "/")).as_posix()


def descubrir_raiz(inicio=None):
    p = Path(inicio or __file__).resolve()
    for c in [p, *p.parents]:
        if (c / "02_Base_Datos" / "tgd_core.db").exists():
            return c
    return None


def ops_reales(raiz: Path) -> list:
    """La regla dura: ops derivadas por AST del código de la puerta.
    La tabla base nace de globals() (nombre[3:] de cada def op_*), más las
    asignaciones OPERACIONES[...] de telemetría — el router no puede citar
    una op que no exista en ese código."""
    ops = {}
    for fname in ("tgd_amend.py", "tgd_telemetry.py"):
        f = raiz / "01_Motor_SSoT" / fname
        if not f.exists():
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for nd in ast.walk(tree):
            if isinstance(nd, ast.FunctionDef) and nd.name.startswith("op_"):
                ops[nd.name[3:]] = fname
    for fname in ("tgd_amend.py", "tgd_telemetry.py"):
        f = raiz / "01_Motor_SSoT" / fname
        if not f.exists():
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for nd in ast.walk(tree):
            if isinstance(nd, ast.Assign):
                for tgt in nd.targets:
                    if isinstance(tgt, ast.Subscript) and isinstance(tgt.value, ast.Name) \
                            and tgt.value.id == "OPERACIONES":
                        # py3.9+: el slice ES el Constant; py3.8-: Index(value=Constant)
                        sl = tgt.slice
                        clave = None
                        if isinstance(sl, ast.Constant):
                            clave = sl.value
                        elif hasattr(sl, "value") and isinstance(getattr(sl, "value"), ast.Constant):
                            clave = sl.value.value
                        if clave is not None:
                            ops[clave] = fname
                        elif isinstance(nd.value, ast.Constant):
                            ops[nd.value.value] = fname
                        elif isinstance(nd.value, ast.Attribute):
                            ops[nd.value.attr] = fname
            # también el dict base
            if isinstance(nd, ast.Assign):
                for tgt in nd.targets:
                    if isinstance(tgt, ast.Name) and tgt.id == "OPERACIONES" \
                            and isinstance(nd.value, ast.Dict):
                        for k in nd.value.keys:
                            if isinstance(k, ast.Constant):
                                ops[k.value] = fname
    return sorted(ops)


def clasificar(texto: str, raiz: Path) -> dict:
    t = texto.lower()
    mejor, mejor_p = None, 0.0
    for fid, flujo in FLUJOS.items():
        p = sum(1 for pat in flujo["patrones"] if pat in t) / len(flujo["patrones"])
        if p > mejor_p:
            mejor, mejor_p = fid, p
    if mejor is None or mejor_p == 0:
        return {"flujo": None, "detalle":
                "no clasificable: la petición no casa ningún flujo (U1-U5). "
                "Palabras ancla: instalar/software/cambiar/absorber/cerrar"}
    flujo = FLUJOS[mejor]
    reales = ops_reales(raiz)
    # ROUTER-CONFORME: cada op citada debe existir en la puerta
    inventadas = [o for o in flujo["ops"] if o not in reales]
    conformes = flujo["ops"] and not inventadas
    return {
        "flujo": f"{mejor} · {flujo['nombre']}",
        "ops": flujo["ops"],
        "comandos": flujo["comandos"],
        "checks_que_se_dispararan": flujo["checks"],
        "requisitos": flujo["requisitos"],
        "errores_probables_y_escalon": flujo["errores"],
        "router_conforme": {
            "ops_derivadas_por_ast_de": ["01_Motor_SSoT/tgd_amend.py",
                                          "01_Motor_SSoT/tgd_telemetry.py"],
            "ops_reales_encontradas": len(reales),
            "ops_inventadas": inventadas,
            "conforme": conformes},
    }


def main():
    ap = argparse.ArgumentParser(
        description="Router de intención: petición → flujo, ops reales, comandos, checks")
    ap.add_argument("peticion", help="la petición en lenguaje natural")
    ap.add_argument("--raiz", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    raiz = Path(args.raiz) if args.raiz else descubrir_raiz()
    if raiz is None:
        print(json.dumps({"error": "NO_VERIFICADO: raíz no hallada"},
                        ensure_ascii=False) if args.json else
              "NO_VERIFICADO: raíz no hallada", file=sys.stderr)
        return 2
    r = clasificar(args.peticion, raiz)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        if r["flujo"] is None:
            return 1
    else:
        if r["flujo"] is None:
            print(r["detalle"])
            return 1
        print(f"flujo: {r['flujo']}")
        print("ops:", ", ".join(r["ops"]))
        for c in r["comandos"]:
            print("  $", c)
        print("checks:", ", ".join(r["checks_que_se_dispararan"]))
        print("ROUTER-CONFORME:", "SÍ" if r["router_conforme"]["conforme"] else
              f"NO — ops inventadas: {r['router_conforme']['ops_inventadas']}")
    return 0 if r["router_conforme"]["conforme"] else 1


if __name__ == "__main__":
    sys.exit(main())

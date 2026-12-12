#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: ninguna (lectura AST del arbol vivo; no toca la DB).
"""tgd_cobertura.py — mapa de cobertura modulo/check <-> casos de bateria (A3/B5).

Consultivo como tgd_proceso: lee el arbol vivo y declara, por modulo del
motor, como se ejercita hoy: (a) caso nominal (su nombre aparece en las
fuentes de la bateria), (b) clausura de imports desde los entrypoints del
flujo completo (bateria, validate, amend, preflight, package, regen,
microtest, init), o (c) solo entrypoint propio (CLI que corre fuera de la
bateria: deps/proceso/encoding/dataset...). Por check: casos que lo corren
con --solo (nominal) y el resto, via validate completo en copias.
Sin --estricto sale 0 (informacion); con --estricto sale 1 si hay modulo
sin ninguna via o check sin ninguna via. No escribe BD ni archivos.
"""
import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

MOTOR = Path(__file__).resolve().parent
SEMILLAS = ("tgd_validate.py", "tgd_amend.py", "tgd_preflight.py", "tgd_package.py",
            "tgd_generate_views.py", "tgd_connections_index.py", "tgd_generate_estado.py",
            "tgd_manifest.py", "tgd_microtest_f11.py", "tgd_init.py", "tgd_contract_scan.py")


def _imports(nombre, textos):
    tx = textos.get(nombre, "")
    out = set()
    try:
        for n in ast.walk(ast.parse(tx)):
            if isinstance(n, ast.Import):
                out |= {a.name.split(".")[0] + ".py" for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module:
                out.add(n.module.split(".")[0] + ".py")
    except SyntaxError:
        pass
    return {x for x in out if x in textos}


def _resolver_lista(nombre_archivo, attr, textos, _tuplas, profundidad):
    """Codigos de una lista registrada en otro modulo (re-exportes de un
    salto, p. ej. tgd_diagnostic_check.CHECKS_CAP = tgd_capability_check...)."""
    if profundidad > 2 or nombre_archivo not in textos:
        return []
    try:
        arbol = ast.parse(textos[nombre_archivo])
    except SyntaxError:
        return []
    out = []
    for nd in ast.walk(arbol):
        if isinstance(nd, ast.Assign) and any(isinstance(t, ast.Name) and t.id == attr for t in nd.targets):
            if isinstance(nd.value, ast.List):
                out += _tuplas(nd.value)
            elif isinstance(nd.value, ast.Attribute) and isinstance(nd.value.value, ast.Name):
                out += _resolver_lista(nd.value.value.id + ".py", nd.value.attr, textos, _tuplas, profundidad + 1)
    return out


def mapa():
    textos = {p.name: p.read_text(encoding="utf-8", errors="ignore") for p in MOTOR.glob("*.py")}
    bateria = sorted(n for n in textos if n.startswith("tgd_battery"))
    grafo = {n: _imports(n, textos) for n in textos}
    semillas = [s for s in list(SEMILLAS) + bateria if s in textos]
    alcanzados, pila = set(), list(semillas)
    while pila:
        x = pila.pop()
        if x in alcanzados:
            continue
        alcanzados.add(x)
        pila.extend(grafo.get(x, ()))
    texto_bat = "\n".join(textos[n] for n in bateria)
    # Todo entrypoint (con __main__) es raiz por definicion: la clausura se
    # calcula desde semillas + bateria + entrypoints; la categoria propia
    # manda sobre la clausura (un CLI no es "cubierto" por importarse a si).
    raices = {n for n, tx in textos.items() if "__main__" in tx}
    pila = list(semillas) + sorted(raices)
    alcanzados, pila = set(), pila
    while pila:
        x = pila.pop()
        if x in alcanzados:
            continue
        alcanzados.add(x)
        pila.extend(grafo.get(x, ()))
    modulos = {}
    for nombre in sorted(textos):
        nominal = nombre in texto_bat
        tiene_main = nombre in raices
        via = ("nominal" if nominal else
               "entrypoint" if tiene_main else
               "clausura" if nombre in alcanzados else "SIN_VIA")
        modulos[nombre] = {"via": via, "caso_nominal": nominal,
                           "en_clausura": nombre in alcanzados, "tiene_main": tiene_main}
    # checks: registro completo de tgd_validate (lista CHECKS + appends +
    # extend de tgd_diagnostic_check.CHECKS_CAP), parseado por AST.
    codigos = []

    def _tuplas_de_lista(nodo_lista):
        out = []
        for elt in getattr(nodo_lista, "elts", []) or []:
            if isinstance(elt, ast.Tuple) and elt.elts and isinstance(elt.elts[0], ast.Constant):
                out.append(str(elt.elts[0].value))
        return out
    try:
        arbol = ast.parse(textos.get("tgd_validate.py", ""))
        for n in ast.walk(arbol):
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CHECKS" for t in n.targets):
                codigos += _tuplas_de_lista(n.value)
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "append" \
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == "CHECKS" and n.args:
                codigos += _tuplas_de_lista(ast.List(elts=[n.args[0]]))
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "extend" \
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == "CHECKS" and n.args \
                    and isinstance(n.args[0], ast.Attribute) and n.args[0].attr.startswith("CHECKS_"):
                codigos += _resolver_lista(n.args[0].value.id + ".py", n.args[0].attr, textos, _tuplas_de_lista, 0)
    except SyntaxError:
        pass
    codigos = sorted(set(codigos))
    solo = {}
    for cod in set(re.findall(r"--solo[\"' ,]+([A-Z0-9][A-Z0-9\-]*(?:,[A-Z0-9][A-Z0-9\-]*)*)", texto_bat)):
        for c in cod.split(","):
            solo.setdefault(c.strip(), 0)
            solo[c.strip()] += 1
    checks = {c: {"via": "solo" if c in solo else "validate_completo",
                  "usos_solo": solo.get(c, 0)} for c in codigos}
    sin_via = [n for n, d in modulos.items() if d["via"] == "SIN_VIA"]
    criterios = _mapa_criterios(textos, codigos, solo)
    return {"modulos": modulos, "checks": checks, "criterios": criterios,
            "resumen": {"modulos": len(modulos),
                        "sin_via": sin_via,
                        "nominal": sum(1 for d in modulos.values() if d["via"] == "nominal"),
                        "clausura": sum(1 for d in modulos.values() if d["via"] == "clausura"),
                        "entrypoint": sum(1 for d in modulos.values() if d["via"] == "entrypoint"),
                        "checks": len(checks),
                        "checks_solo": sorted(solo),
                        "criterios": len(criterios),
                        "criterios_sin_runner": sorted(c for c, d in criterios.items()
                                                       if d["clase"] == "sin_runner")}}


# Overrides manuales C4 (2026-12-12) con evidencia nombrable: clase y via
# verificables hoy; el mapa los cita en vez de declararlos sin runner.
_OVERRIDE_C4 = {
    "GRAPH_CYCLE": ("via_cotejo", ["tgd_checks_v2.py:H06 sin ciclos"]),
    "CAFE_ESCRITOR_UNICO": ("via_cotejo", ["H08 escritores declarados vs reales"]),
    "EMPTY_STORE": ("via_cotejo", ["CERTEZA-SIN-NULL"]),
    "GATE_EDIT_REQUIRES_AMENDMENT": ("via_cotejo", ["F09 CONTRACT_DRIFT + preflight"]),
    "TX_TOKEN_FORGERY": ("via_cotejo", ["P02/P03 bateria de tokens TX_OWNER"]),
    "MT-CONTEXTO-HONESTO": ("via_cotejo", ["tgd_microtest_f11.py scoreboard"]),
    "ONBOARDING_AUTORIZADO": ("via_cotejo", ["SKILL_TGD_ONBOARDING.md en el nucleo"]),
    "SIN LENGUAJE EN MEMORIA": ("via_cotejo", ["pattern_upsert (P29-P34 PATTERN)"]),
    "SCOPE_LIMITS_DECLARED": ("via_cotejo", ["regenerar_readme.py (seccion de limites)"]),
    "F16-CONFORMANCE": ("via_cotejo", ["check PATTERN post-umbral"]),
    "CORE_LIMPIO": ("historico", ["verificacion del nucleo limpio v17 cerrada"]),
    "JEV_EJE_CRITERIOS": ("historico", ["descubrimiento con la primera respuesta REAL (fase cerrada)"]),
    "MEMORIA_QUERY_ONLY": ("historico", ["RI-8 re-ejecutada en su auditoria"]),
    "VEREDICTO_ESTRUCTURADO_HERRAMIENTAS": ("historico", ["ataque S2 reproducido, log archivado"]),
    "F16-FOUNDERS": ("historico", ["verificacion de fundadores F16 cerrada"]),
    "CRIT-068-1": ("historico", ["SELECT de claves canonicas + revision de upserts (fase cerrada)"]),
    "CRIT-070-1": ("historico", ["corrida de vista comparada contra SELECT directo (fase cerrada)"]),
}


def _plegar(txt):
    """Minusculas sin acentos: los cotejos de la BD traen ? compuesta y los
    patrones se escriben ASCII (medido: 'inspecci?n' no casaba)."""
    import unicodedata as _ud
    return _ud.normalize("NFKD", txt or "").encode("ascii", "ignore").decode("ascii").lower()


def _mapa_criterios(textos, codigos_check, _solo):
    """C4: clasifica cada criterio por como se ejercita hoy, sin afirmar de
    mas: con_emisor (su codigo aparece en el motor ex-semilla y ex-bateria,
    o en 06_Herramientas_Auditor), dominio_dormido (su cotejo-SQL apunta a
    tablas que no existen en este taller: criterios de dominio para hijos,
    dormidos por perfil), via_cotejo (el cotejo nombra un check del
    registro, un caso Pxx existente o una herramienta tgd_* que existe),
    historico (verificacion puntual ya descargada en su fase: conteos,
    evidencia archivada, prefijos de fase F12/F13/F16 cerradas), normativo
    (el cotejo ES la instruccion de revision manual), o sin_runner
    (declarado: exige clasificacion explicita, ver P54). Los overrides
    manuales de arriba cierran casos con evidencia nombrable y citada."""
    try:
        conn = C.connect(readonly=True)
        filas = conn.execute("SELECT code, severity, cotejo FROM criteria").fetchall()
        tablas = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        C.cerrar_lector(conn)
    except Exception:
        return {}
    textos06 = {}
    dir06 = MOTOR.parent / "06_Herramientas_Auditor"
    if dir06.is_dir():
        for p06 in dir06.glob("*.py"):
            textos06[p06.name] = p06.read_text(encoding="utf-8", errors="ignore")
    corpus = {n: t for n, t in textos.items()
              if n != "tgd_seed_data.py" and not n.startswith("tgd_battery")}
    corpus.update(textos06)
    casos = set()
    for n, tx in textos.items():
        if n.startswith("tgd_battery"):
            casos |= set(re.findall(r"\bP\d+(?:\.\d+)?\b", tx))
    nombres_py = list(textos) + list(textos06)
    out = {}
    for code, severity, cotejo in filas:
        emisores = sorted(n for n, tx in corpus.items()
                          if code in tx or code.replace("_", "-") in tx)[:3]
        cot = cotejo or ""
        if code in _OVERRIDE_C4:
            clase, emisores = _OVERRIDE_C4[code]
        elif emisores:
            clase = "con_emisor"
        else:
            m = re.search(r"\bFROM\s+([a-z_][a-z0-9_]*)", cot)
            if m and m.group(1) not in tablas:
                clase = "dominio_dormido"
            elif (any(c in cot or c.lower() in cot.lower() for c in codigos_check)
                  or any(re.search(re.escape(cas) + r"\b", cot) for cas in casos)
                  or any(fn in cot or fn[:-3] in cot for fn in nombres_py)):
                clase = "via_cotejo"
            elif (code.startswith(("F12-", "F13-", "F16-"))
                    or re.search(r"SELECT\s+(COUNT|CASE)", cot)
                    or re.search(r"[\w/.-]+\.(json|log|mmd)\b", cot)
                    or "salida del validate" in cot or "salida del check" in cot
                    or cot.lower().startswith("re-derivaci")
                    or "sandbox" in cot.lower() or "negativa" in cot.lower()
                    or "corrida con" in cot.lower() or "re-ejecuc" in cot.lower()):
                clase = "historico"
            elif re.match(r"(verificar|contrastar|enumerar|revisar|comparar|ordenar|cruzar|comprobar|recorrer|inspeccion|inspeccionar|recalcular|auditar|valida|agrupar|diff)", _plegar(cot).strip()):
                clase = "normativo"
            else:
                clase = "sin_runner"
        out[code] = {"severity": severity, "clase": clase, "emisores": emisores}
    return out


def main():
    ap = argparse.ArgumentParser(description="Mapa de cobertura modulo/check <-> casos (consultivo)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--estricto", action="store_true", help="exit 1 si hay modulo/check sin via")
    a = ap.parse_args()
    m = mapa()
    if a.json:
        print(json.dumps(m, ensure_ascii=False, indent=1))
    else:
        r = m["resumen"]
        print(f"modulos={r['modulos']} nominal={r['nominal']} clausura={r['clausura']} "
              f"entrypoint={r['entrypoint']} SIN_VIA={len(r['sin_via'])}")
        for n in r["sin_via"]:
            print(f"  SIN_VIA {n}")
        print(f"checks={r['checks']} con_solo={r['checks_solo']}")
    if a.estricto and (m["resumen"]["sin_via"] or not m["checks"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

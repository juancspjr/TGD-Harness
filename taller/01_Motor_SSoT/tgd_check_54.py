#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: refs N1: ADR-069 ADR-042 ADR-027 ADR-068 ADR-053
"""tgd_check_54.py — 54 · ANTI-HARDCODEO (F22-Q-V8.2 · T-V81-008, ADR-069).

Cada clase de hardcoding es un patrón AST reconocible; el check reconoce el
patrón y atrapa TODOS los casos presentes y futuros de esa clase (una puerta
caza la clase entera). No grep ciego: AST con línea exacta.

12 clases (medidas en V8.1 sobre el código vivo del motor):
  H1  ruta absoluta POSIX          H7  dominio específico en el core
  H2  ruta absoluta Windows        H8  sys.platform sin rama else
  H3  sep nativo → clave de BD     H9  comando POSIX-only sin guarda
  H4  backslash en literal-ruta    H10 constante donde hay binding
  H5  open() relativo sin ancla    H11 ruta fuera del taller
  H6  open() texto sin encoding    H12 credencial hex64 literal

Historia exenta por LEY (ADR-069 · inventario, no defecto): 09_Ejemplos/ ·
04_Evidencia_Correcciones/. Whitelist declarada en el SSoT (domain_literals,
literal WHITELIST_ANTI_HARDCODEO) con motivo — no hardcodeada. Ventana
SIEMPRE en la salida (CRIT-069-4).
"""
import ast
import json
import os
import re

import tgd_common as C

MOTOR = C.disco(__file__).resolve().parent
TALLER = MOTOR.parent
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")
RUTA_POSIX_ABS = re.compile(r"^/(home|tmp|root|Users|var|opt)/")
RUTA_WIN_ABS = re.compile(r"^[A-Za-z]:[\\/]")
DOMINIOS = ("granos", "meteorologia", "cafeteria", "caja_de", "SILO_")
TABLAS_GOBERNADAS = ("contracts", "dependencies", "entities", "views",
                     "deliverables", "ssot_meta", "graph_derivaciones")


def _docstring_ids(tree):
    """Ids de los Constant que son docstrings (primer stmt de cuerpo)."""
    ids = set()
    cuerpos = [tree.body]
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            cuerpos.append(n.body)
    for cuerpo in cuerpos:
        if cuerpo and isinstance(cuerpo[0], ast.Expr) and isinstance(cuerpo[0].value, ast.Constant):
            ids.add(id(cuerpo[0].value))
    return ids


def _whitelist(conn):
    """Whitelist declarada en el SSoT (domain_literals.fuente), con motivo."""
    try:
        fila = conn.execute(
            "SELECT fuente FROM domain_literals WHERE literal=?",
            ("WHITELIST_ANTI_HARDCODEO",)).fetchone()
        if fila and fila[0]:
            d = json.loads(fila[0])
            return d if isinstance(d, dict) else {}
    except Exception:
        pass
    return {}


def _es_historia(ruta_posix):
    """Exención por ley (ADR-069): la historia es inventario, no defecto."""
    return (ruta_posix.startswith("09_Ejemplos/")
            or ruta_posix.startswith("04_Evidencia_Correcciones/"))


def _es_regex_o_plantilla(v):
    """Un literal con clases \\d \\s \\w o llaves {} es regex/plantilla, no ruta."""
    return bool(re.search(r"\\\\[dswWDSWB]", v)) or ("{" in v and "}" in v)


def _examinar_archivo(nombre, src, binds=None):
    """Un archivo → hallazgos H1-H12 con línea exacta (AST, no grep).
    binds: dict {clave: valor} de domain_bindings — para H10 (constante
    donde hay binding: el valor debía RESOLVER, no repetirse)."""
    h = []
    _claves = set(binds or {})
    _valores = {str(v) for v in (binds or {}).values()
                if len(str(v)) < 40 and " " not in str(v)}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return h
    docs = _docstring_ids(tree)
    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
            if id(nodo) in docs:
                continue  # docstring: prosa, no código
            v = nodo.value
            lin = getattr(nodo, "lineno", 0)
            if RUTA_POSIX_ABS.match(v):
                # H11 = H1 con scope: la ruta de la MÁQUINA DE DESARROLLO
                # (my-project, la que Windows reveló). Otras absolutas → H1.
                if "my-project" in v:
                    h.append(("H11", nombre, lin, v[:90]))
                else:
                    h.append(("H1", nombre, lin, v[:90]))
            if RUTA_WIN_ABS.match(v):
                # H2 real: 'X:\...' con dos puntos de unidad — un regex de
                # backslash no es una ruta (mide CLASE, no forma)
                if not _es_regex_o_plantilla(v) and ":" in v[1:3]:
                    h.append(("H2", nombre, lin, v[:90]))
            # H4: backslash en literal que PARECE ruta (excluye regexes)
            if "\\" in v and len(v) > 3 and not _es_regex_o_plantilla(v) \
                    and "import " not in v and "sys." not in v:
                segs = [s for s in v.split("\\") if s]
                if any(s.endswith((".py", ".md", ".txt", ".json", ".mmd", ".db"))
                       or ".." in s for s in segs):
                    h.append(("H4", nombre, lin, v[:90]))
            if HEX64.fullmatch(v.strip()):
                h.append(("H12", nombre, lin, v[:40]))
            for dom in DOMINIOS:
                if re.search(r"\b" + dom + r"\b", v) and len(v) < 60:
                    h.append(("H7", nombre, lin, v[:60]))
                    break
            # H10 (primario): constante-de-binding real — clave compuesta
            # (≥8 chars con _) o ID de decisión (ADR-/PDR- que ES valor de
            # un bind). 'D1'/'P4'/'veredicto' no son bindings: sin ruido.
            v_s = v.strip()
            if binds is not None and not HEX64.fullmatch(v_s):
                es_clave_compuesta = len(v_s) >= 8 and "_" in v_s and v_s in _claves
                es_id_de_bind = v_s.startswith(("ADR-", "PDR-")) and v_s in _valores
                if es_clave_compuesta or es_id_de_bind:
                    h.append(("H10", nombre, lin, v[:60]))
        # H6: open() texto sin encoding=
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) \
                and nodo.func.id == "open" and nodo.args:
            modo = None
            for kw in nodo.keywords:
                if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                    modo = kw.value.value
            if len(nodo.args) > 1 and isinstance(nodo.args[1], ast.Constant):
                modo = nodo.args[1].value
            tiene_enc = any(kw.arg == "encoding" for kw in nodo.keywords)
            es_texto = modo is None or (isinstance(modo, str) and "b" not in modo)
            if es_texto and not tiene_enc:
                h.append(("H6", nombre, getattr(nodo, "lineno", 0), str(modo)))
        # H5: open() con primer arg literal relativo sin ancla
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) \
                and nodo.func.id == "open" and nodo.args \
                and isinstance(nodo.args[0], ast.Constant) \
                and isinstance(nodo.args[0].value, str) \
                and not nodo.args[0].value.startswith(("/", "C:", "\\\\")) \
                and "://" not in nodo.args[0].value:
            h.append(("H5", nombre, getattr(nodo, "lineno", 0),
                      nodo.args[0].value[:70]))
        # H8: sys.platform sin rama else (literal, no substring)
        if isinstance(nodo, ast.If):
            t = ast.dump(nodo.test)
            es_platform = ("attr='platform'" in t and "id='sys'" in t)
            if es_platform and not nodo.orelse:
                h.append(("H8", nombre, getattr(nodo, "lineno", 0),
                          "sys.platform sin else"))
    # H9: subprocess POSIX-only sin guarda (primera llamada con comando nativo)
    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Call):
            d = ast.dump(nodo)
            if "subprocess" in d and re.search(r"'(grep|sed|chmod|tee|find|sha256sum)'", d):
                h.append(("H9", nombre, getattr(nodo, "lineno", 0),
                          "subprocess POSIX-only"))
                break
    # H3: DATAFLOW local — la variable nacida de join/relpath alimenta los
    # parámetros de un INSERT/UPDATE de tabla gobernada, y la función no
    # pasa la clave por canon(). Join solo para DISCO (rutas de archivos,
    # resultados intermedios) con INSERT que no la usa → conforme (ADR-068).
    for fun in [n for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        d = ast.dump(fun)
        if "attr='canon'" in d:
            continue  # frontera aplicada dentro de la función
        # vars nacidas de join/relpath (asignación directa)
        vars_join = set()
        for stmt in ast.walk(fun):
            if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call):
                fc = ast.dump(stmt.value.func)
                if "attr='join'" in fc or "attr='relpath'" in fc:
                    for tgt in stmt.targets:
                        if isinstance(tgt, ast.Name):
                            vars_join.add(tgt.id)
        if not vars_join:
            continue
        # ¿alguna de esas vars alimenta params de execute con INTO/UPDATE gobernada?
        for nd in ast.walk(fun):
            if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Attribute) \
                    and nd.func.attr == "execute":
                sql = ""
                if nd.args and isinstance(nd.args[0], ast.Constant) \
                        and isinstance(nd.args[0].value, str):
                    sql = nd.args[0].value
                toca = any((("INTO " + t) in sql) or (("UPDATE " + t) in sql)
                           or (("DELETE FROM " + t) in sql)
                           for t in TABLAS_GOBERNADAS)
                if toca:
                    # params: 2º arg o keywords del execute
                    params_dump = ast.dump(nd)
                    if any(("id='" + v + "'") in params_dump for v in vars_join):
                        h.append(("H3", nombre, fun.lineno,
                                  fun.name + ": join→clave de tabla gobernada sin canon()"))
                        break
    return h


def _h10_h11(conn, hallazgos):
    """H10: constante donde hay binding — el literal del core coincide con
    una CLAVE o un VALOR (no hex) de domain_bindings: debía resolver por el
    binding (NEW-04 parcial, el ejemplo medido del pliego). H11: rutas fuera
    del taller — H1 re-etiquetado con scope por el caller."""
    binds = {r[0]: r[1] for r in conn.execute(
        "SELECT clave, valor FROM domain_bindings")}
    claves = set(binds)
    valores = {v for v in binds.values() if len(str(v)) < 40 and " " not in str(v)}
    salida = []
    for (clase, nombre, lin, val) in hallazgos:
        if (clase in ("H7", "H12") or clase == "H10") and \
                (str(val).strip() in claves or str(val).strip() in valores):
            salida.append(("H10", nombre, lin, val))
        elif clase == "H12" and str(val).strip() in valores:
            salida.append(("H10", nombre, lin, val))
        else:
            salida.append((clase, nombre, lin, val))
    return salida


def check_54(conn):
    """54 · ANTI-HARDCODEO por AST. Ventana: código vivo del motor +
    herramientas de auditoría; historia = inventario; whitelist = SSoT."""
    wl = _whitelist(conn)
    _binds = {r[0]: r[1] for r in conn.execute(
        "SELECT clave, valor FROM domain_bindings")}
    hallazgos, examinados, exentos, inventario = [], 0, 0, 0
    # F22-Q-V8.3 (N-6): la historia ENTRA a la ventana para contarse como
    # inventario exento (la ley ADR-069 se APLICA y declara su conteo);
    # V8.2 daba «0 de historia» porque la historia no estaba en la ventana.
    for carpeta in (MOTOR, TALLER / "06_Herramientas_Auditor",
                    TALLER / "09_Ejemplos", TALLER / "04_Evidencia_Correcciones"):
        if not carpeta.is_dir():
            continue
        for p in sorted(carpeta.rglob("*.py")):
            rel = C.canon(p.relative_to(TALLER))
            if _es_historia(str(rel)) and carpeta != MOTOR:
                inventario += 1
                continue
            if str(rel) in wl:
                exentos += 1
                continue
            examinados += 1
            try:
                src = p.read_text(encoding="utf-8")
            except OSError:
                continue
            hallazgos.extend(_examinar_archivo(p.name, src, binds=_binds))
    hallazgos = _h10_h11(conn, hallazgos)
    bloqueantes = [x for x in hallazgos
                   if x[0] in ("H1", "H2", "H3", "H4", "H5", "H6", "H9", "H12")]
    avisos = [x for x in hallazgos if x[0] in ("H7", "H8", "H10")]
    ventana = (str(examinados) + " archivo(s) examinado(s) · " + str(exentos)
               + " exento(s) con motivo (SSoT) · " + str(inventario)
               + " de historia exentos por ley (inventario, no defecto)")
    if bloqueantes:
        muestra = " · ".join(x[0] + ":" + x[1] + ":" + str(x[2])
                             for x in bloqueantes[:4])
        return False, ("54 · ANTI-HARDCODEO: " + str(len(bloqueantes))
                       + " bloqueante(s) (" + muestra + "…) — " + ventana)
    return True, ("54 · ANTI-HARDCODEO: 0 bloqueante(s) · " + str(len(avisos))
                  + " aviso(s) H7/H8/H10 — " + ventana)

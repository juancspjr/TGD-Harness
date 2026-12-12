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
  H3  sep nativo → clave de BD     H9  subprocess externo sin guarda (literal)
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
from collections import deque
from pathlib import Path

import tgd_common as C

MOTOR = C.disco(__file__).resolve().parent
TALLER = MOTOR.parent
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")
RUTA_POSIX_ABS = re.compile(r"^/(home|tmp|root|Users|var|opt)/")
RUTA_WIN_ABS = re.compile(r"^[A-Za-z]:[\\/]")
DOMINIOS = ("granos", "meteorologia", "cafeteria", "caja_de", "SILO_")
# F22-Q-V62 (1.6a): regex de dominio precompilada (una sola búsqueda por
# constante; antes: hasta 5 re.search con patrón armado por constante, y
# antes del filtro barato de longitud).
_RE_DOMINIO = re.compile(r"\b(?:granos|meteorologia|cafeteria|caja_de|SILO_)\b")
_RE_PLANTILLA = re.compile(r"\\\\[dswWDSWB]")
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
            if isinstance(d, dict):
                # Compatibilidad: las semillas hist?ricas guardan basenames;
                # el barrido usa rutas relativas. Se resuelve el basename S?LO
                # dentro de la casa del motor, nunca en cualquier subdirectorio.
                base = C.canon(MOTOR.relative_to(TALLER))
                for clave in list(d):
                    if "/" not in clave and "\\" not in clave:
                        d[f"{base}/{clave}"] = d[clave]
                # B7 (2026-12-11): segunda fila declarada para la zona JS
                fila_js = conn.execute(
                    "SELECT fuente FROM domain_literals WHERE literal=?",
                    ("WHITELIST_ANTI_HARDCODEO_JS",)).fetchone()
                if fila_js and fila_js[0]:
                    d_js = json.loads(fila_js[0])
                    if isinstance(d_js, dict):
                        d.update(d_js)
                return d
    except Exception:
        pass
    return {}


def _es_historia(ruta_posix):
    """Exención por ley (ADR-069): la historia es inventario, no defecto."""
    return (ruta_posix.startswith("09_Ejemplos/")
            or ruta_posix.startswith("04_Evidencia_Correcciones/"))


def _es_fuente_normativa(nombre):
    """Semilla, remediaciones y baterías definen/atacan datos; no son consumo core."""
    return (nombre in ("tgd_seed_data.py", "tgd_apply_change.py", "tgd_microtest_f11.py")
            or nombre.startswith("tgd_battery"))


def _literales_semilla():
    ruta = Path(__file__).with_name("tgd_seed_data.py")
    try:
        # F22-Q-V62: árbol cacheado del proceso en vez de re-parsear la semilla.
        import tgd_contract_scan as _SCAN
        arbol = _SCAN.arbol_cacheado(str(ruta))
    except (OSError, SyntaxError):
        return set()
    return {n.value for n in ast.walk(arbol)
            if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def _es_regex_o_plantilla(v):
    """Un literal con clases \\d \\s \\w o llaves {} es regex/plantilla, no ruta."""
    return bool(_RE_PLANTILLA.search(v)) or ("{" in v and "}" in v)


def _programa_literal(call):
    """H9 (propiedad): programa literal de un subprocess/os.system.
    Devuelve el primer token de un literal str, o el primer elemento de una
    lista/tupla de literales. Un comando dinamico (variable/parametro) no es
    concluyente en AST local: se declara fuera del alcance de H9."""
    if not call.args:
        return None
    a = call.args[0]
    if isinstance(a, ast.Constant) and isinstance(a.value, str):
        partes = a.value.strip().split()
        return partes[0] if partes else None
    if isinstance(a, (ast.List, ast.Tuple)) and a.elts:
        e = a.elts[0]
        if isinstance(e, ast.Constant) and isinstance(e.value, str):
            return e.value
        if isinstance(e, ast.Attribute) and e.attr == "executable":
            return "python"
    return None


def _examinar_archivo(nombre, src, binds=None, valores_dominio=None, tree=None):
    """Un archivo → hallazgos H1-H12 con línea exacta (AST, no grep).
    binds: dict {clave: valor} de domain_bindings — para H10 (constante
    donde hay binding: el valor debía RESOLVER, no repetirse)."""
    h = []
    _claves = set(binds or {})
    _valores = ({str(v) for v in valores_dominio} if valores_dominio is not None else
                {str(v) for v in (binds or {}).values()
                 if len(str(v)) < 40 and " " not in str(v)})
    # F22-Q-V62: árbol cacheado del proceso si el caller lo trae (mismo
    # árbol que parsea ast_sha256; aquí solo se lee, nunca se muta).
    if tree is None:
        try:
            tree = ast.parse(src)
        except SyntaxError:
            return h
    # Una pasada BFS construye padres, docstrings, guardas H9, dumps de If y
    # listas de llamadas/funciones (antes: 5 walks + dump por funcion en H3).
    docs = set()
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        docs.add(id(tree.body[0].value))
    padres = {}
    guardas = []
    llamadas = []
    funciones = []
    dumps_if = {}
    _cola = deque([tree])
    while _cola:
        nodo = _cola.popleft()
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if nodo.body and isinstance(nodo.body[0], ast.Expr) and isinstance(nodo.body[0].value, ast.Constant):
                docs.add(id(nodo.body[0].value))
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funciones.append(nodo)
        if isinstance(nodo, ast.Call):
            llamadas.append(nodo)
        if isinstance(nodo, ast.If):
            _t = ast.dump(nodo.test)
            dumps_if[id(nodo)] = _t
            if (("id='sys'" in _t and "attr='platform'" in _t)
                    or ("id='os'" in _t and "attr='name'" in _t)
                    or ("id='platform'" in _t and "attr='system'" in _t)):
                guardas.append((nodo.lineno, getattr(nodo, "end_lineno", nodo.lineno) or nodo.lineno))
        for hijo in ast.iter_child_nodes(nodo):
            padres[hijo] = nodo
            _cola.append(hijo)

    def uso_de_dominio(nodo, valor):
        """True sólo si el literal es un valor ejecutable, no una clave/etiqueta."""
        if valor.startswith(("ADR-", "PDR-")) or valor in _claves:
            return False
        padre = padres.get(nodo)
        if isinstance(padre, ast.Dict) and nodo in padre.keys:
            return False
        if isinstance(padre, ast.JoinedStr):
            return False
        if isinstance(padre, ast.Call):
            fn = padre.func
            nombre = fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else ""
            if nombre in ("get", "pop", "setdefault", "print", "_emitir", "log",
                          "RuntimeError", "ValueError", "TypeError"):
                return False
        ancestro = padre
        while ancestro is not None:
            if isinstance(ancestro, ast.FunctionDef):
                nombre_fn = ancestro.name.lower()
                if "spec" in nombre_fn or "declarar" in nombre_fn:
                    return False
            ancestro = padres.get(ancestro)
        return True

    def plataforma_con_default_seguro(nodo):
        funcion = None
        a = padres.get(nodo)
        while a is not None:
            if isinstance(a, ast.FunctionDef):
                funcion = a
                break
            a = padres.get(a)
        if funcion is None:
            return False
        asignados = set()
        for sentencia in nodo.body:
            for n in ast.walk(sentencia):
                if isinstance(n, ast.Assign):
                    for objetivo in n.targets:
                        if isinstance(objetivo, ast.Name):
                            asignados.add(objetivo.id)
                elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                    asignados.add(n.target.id)
        seguros = set()
        for sentencia in funcion.body:
            if sentencia is nodo:
                break
            if isinstance(sentencia, ast.Assign):
                valor = sentencia.value
                seguro = (isinstance(valor, ast.Constant) and valor.value in (None, False, 0, ""))
                seguro |= (isinstance(valor, (ast.List, ast.Tuple, ast.Dict)) and not getattr(valor, "elts", getattr(valor, "keys", [])))
                if seguro:
                    for objetivo in sentencia.targets:
                        if isinstance(objetivo, ast.Name):
                            seguros.add(objetivo.id)
        despues, usados = False, set()
        for sentencia in funcion.body:
            if sentencia is nodo:
                despues = True
                continue
            if despues:
                for n in ast.walk(sentencia):
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                        usados.add(n.id)
        return (asignados & usados).issubset(seguros)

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
            if len(v) < 60 and _RE_DOMINIO.search(v):
                h.append(("H7", nombre, lin, v[:60]))
            # H10: valor de dominio hardcodeado en contexto ejecutable. Las
            # claves de binding son la indirección correcta; ADR/PDR son
            # referencias normativas; diccionarios, .get y mensajes no son uso.
            v_s = v.strip()
            if binds is not None and not HEX64.fullmatch(v_s) and v_s in _valores:
                if uso_de_dominio(nodo, v_s):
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
            t = dumps_if.get(id(nodo)) or ast.dump(nodo.test)
            es_platform = ("attr='platform'" in t and "id='sys'" in t)
            if es_platform and not nodo.orelse and not plataforma_con_default_seguro(nodo):
                h.append(("H8", nombre, getattr(nodo, "lineno", 0),
                          "sys.platform sin else"))
    # H9 (PROPIEDAD, #612): todo subprocess/os.system con programa LITERAL
    # externo (no Python) exige guarda de plataforma. No es una lista de 6
    # nombres: cualquier binario literal sin guarda dispara. El comando
    # dinamico (cmd/parametro) es NO CONCLUYENTE en AST local y se declara.
    for nodo in llamadas:
        f = nodo.func
        fn = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
        if fn not in ("run", "Popen", "call", "check_call", "check_output", "system", "popen"):
            continue
        d = ast.dump(f)
        if "subprocess" not in d and "os" not in d:
            continue
        prog = _programa_literal(nodo)
        if not prog or prog.lower().replace(".exe", "") in ("python", "python3", "py"):
            continue
        if any(a < nodo.lineno <= b for a, b in guardas):
            continue
        h.append(("H9", nombre, getattr(nodo, "lineno", 0),
                  f"subprocess externo sin guarda: {prog}"))
    # H3: DATAFLOW local — la variable nacida de join/relpath alimenta los
    # parámetros de un INSERT/UPDATE de tabla gobernada, y la función no
    # pasa la clave por canon(). Join solo para DISCO (rutas de archivos,
    # resultados intermedios) con INSERT que no la usa → conforme (ADR-068).
    for fun in funciones:
        # Una pasada por funcion: frontera canon() (estructural, con el caso
        # patologico de literal que contiene el texto del dump), vars de
        # join/relpath y llamadas execute. Antes: dump(fun) entero + 2 walks.
        vars_join = set()
        executes = []
        tiene_canon = False
        for stmt in ast.walk(fun):
            if isinstance(stmt, ast.Attribute) and stmt.attr == "canon":
                tiene_canon = True
            elif isinstance(stmt, ast.Constant) and isinstance(stmt.value, str) \
                    and "attr='canon'" in stmt.value:
                tiene_canon = True
            if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call):
                fc = stmt.value.func
                es_join = any(
                    (isinstance(x, ast.Attribute) and x.attr in ("join", "relpath"))
                    or (isinstance(x, ast.Constant) and isinstance(x.value, str)
                        and ("attr='join'" in x.value or "attr='relpath'" in x.value))
                    for x in ast.walk(fc))
                if es_join:
                    for tgt in stmt.targets:
                        if isinstance(tgt, ast.Name):
                            vars_join.add(tgt.id)
            if isinstance(stmt, ast.Call) and isinstance(stmt.func, ast.Attribute) \
                    and stmt.func.attr == "execute":
                executes.append(stmt)
        if tiene_canon:
            continue  # frontera aplicada dentro de la función
        if not vars_join:
            continue
        # ¿alguna de esas vars alimenta params de execute con INTO/UPDATE gobernada?
        for nd in executes:
            sql = ""
            if nd.args and isinstance(nd.args[0], ast.Constant) \
                    and isinstance(nd.args[0].value, str):
                sql = nd.args[0].value
            toca = any((("INTO " + t) in sql) or (("UPDATE " + t) in sql)
                       or (("DELETE FROM " + t) in sql)
                       for t in TABLAS_GOBERNADAS)
            if toca:
                # params: nombres Name en la llamada (+ literales con el texto)
                nombres = {x.id for x in ast.walk(nd) if isinstance(x, ast.Name)}
                textos = [x.value for x in ast.walk(nd)
                          if isinstance(x, ast.Constant) and isinstance(x.value, str)]
                if (vars_join & nombres) or any(("id='" + v + "'") in s
                                                for s in textos for v in vars_join):
                    h.append(("H3", nombre, fun.lineno,
                              fun.name + ": join→clave de tabla gobernada sin canon()"))
                    break
    return h


def _h10_h11(conn, hallazgos):
    """H10 ya se decide por AST y contexto; no se reclasifican claves, ADR/PDR
    ni credenciales H12. H11 conserva su identidad de ruta fuera del taller."""
    return list(hallazgos)


_RE_RUTA_MAQ_JS = re.compile(r"""[A-Za-z]:(?:\\|/)+Users(?:\\|/)|/home/[^/\s'"]+/|/Users/[^/\s'"]+/""")
_RE_STR_JS = re.compile(r"""['"`]([^'"`\n]{1,80})['"`]""")
_RE_EXEC_JS = re.compile(r"""\b(?:execFile|spawn|exec)\s*\(\s*['"`]([A-Za-z0-9_.\-]+)['"`]""")


def _examinar_js(nombre, src, valores_dominio=None):
    """Examen textual de una superficie .mjs/.js (B7): las clases AST de
    Python no aplican; se espejan H1 (ruta de maquina literal), H2 (literal
    igual a un valor de dominio, debia resolverse) y H9 (programa literal
    de subproceso) sobre el texto, con linea exacta. Las clases restantes
    se declaran fuera de alcance para JS en el detalle de la ventana."""
    h = []
    for m in _RE_RUTA_MAQ_JS.finditer(src):
        h.append(("H1", nombre, src.count("\n", 0, m.start()) + 1, "ruta de maquina literal en JS"))
    for m in _RE_EXEC_JS.finditer(src):
        h.append(("H9", nombre, src.count("\n", 0, m.start()) + 1, "programa literal " + m.group(1)))
    if valores_dominio:
        for m in _RE_STR_JS.finditer(src):
            if m.group(1) in valores_dominio:
                h.append(("H2", nombre, src.count("\n", 0, m.start()) + 1, m.group(1)[:60]))
    return h


def check_54(conn):
    """54 · ANTI-HARDCODEO por AST. Ventana: código vivo del motor +
    herramientas de auditoría; historia = inventario; whitelist = SSoT."""
    wl = _whitelist(conn)
    _binds = {r[0]: r[1] for r in conn.execute(
        "SELECT clave, valor FROM domain_bindings")}
    normativos = ({r[0] for r in conn.execute("SELECT code FROM criteria")}
                  | {r[0] for r in conn.execute("SELECT id FROM decisions")}
                  | _literales_semilla()
                  | {"veredicto", "estado", "code", "id", "nombre", "ruta", "sha256",
                     "gsh", "fecha", "plazo", "motivo", "categoria", "tipo", "descripcion",
                     "rol", "writer", "tech", "severity", "criterion", "cotejo"})
    valores_dominio = {v for v in _binds.values()
                       if len(str(v)) < 40 and " " not in str(v)
                       and not str(v).startswith(("ADR-", "PDR-")) and v not in normativos}
    hallazgos, examinados, exentos, inventario, fuentes_normativas = [], 0, 0, 0, 0
    # F22-Q-V62 (1.6a): import único fuera del bucle (antes: por archivo).
    import tgd_contract_scan as _SCAN54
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
            if _es_fuente_normativa(p.name):
                fuentes_normativas += 1
                continue
            examinados += 1
            # F22-Q-V62 (1.6a): árbol primero; el texto solo se lee si no hay
            # árbol cacheado (src solo alimenta el fallback ast.parse).
            _tree = None
            try:
                _tree = _SCAN54.arbol_cacheado(str(p))
            except Exception:
                _tree = None
            if _tree is None:
                try:
                    src = p.read_text(encoding="utf-8")
                except OSError:
                    continue
            else:
                src = ""
            hallazgos.extend(_examinar_archivo(p.name, src, binds=_binds,
                                               valores_dominio=valores_dominio,
                                               tree=_tree))
    # B7 (2026-12-11): la ventana deja de ser parcial por zona ? el
    # frontend vivo (.mjs/.js) entra con examen textual H1/H2/H9; el
    # universo lo calcula este bucle en cada corrida (sin tope fijo).
    _front = TALLER / "10_Frontend"
    if _front.is_dir():
        for p in sorted([q for q in _front.rglob("*") if q.suffix in (".mjs", ".js")
                         and "node_modules" not in q.parts]):
            rel = C.canon(p.relative_to(TALLER))
            if str(rel) in wl:
                exentos += 1
                continue
            try:
                src = p.read_text(encoding="utf-8")
            except OSError:
                continue
            examinados += 1
            hallazgos.extend(_examinar_js(p.name, src, valores_dominio=valores_dominio))
    hallazgos = _h10_h11(conn, hallazgos)
    bloqueantes = [x for x in hallazgos
                   if x[0] in ("H1", "H2", "H3", "H4", "H5", "H6", "H9", "H12")]
    avisos = [x for x in hallazgos if x[0] in ("H7", "H8", "H10")]
    ventana = (str(examinados) + " archivo(s) examinado(s) · " + str(exentos)
               + " exento(s) con motivo (SSoT) · " + str(fuentes_normativas)
               + " fuente(s) normativa(s)/prueba · " + str(inventario)
               + " de historia exentos por ley (inventario, no defecto)")
    if bloqueantes:
        muestra = " · ".join(x[0] + ":" + x[1] + ":" + str(x[2])
                             for x in bloqueantes[:4])
        return False, ("54 · ANTI-HARDCODEO: " + str(len(bloqueantes))
                       + " bloqueante(s) (" + muestra + "…) — " + ventana)
    return True, ("54 · ANTI-HARDCODEO: 0 bloqueante(s) · " + str(len(avisos))
                  + " aviso(s) H7/H8/H10 — " + ventana)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_contract_scan.py — Contract-First: genera el contrato inicial de cada archivo
# del motor escaneando el código con el AST de Python (ast.parse + ast.walk).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (escritura de contracts cuando se
# invoca con --sincronizar; lectura con --verificar); ast -> archivos .py del motor;
# tgd_rust_extract/tgd_go_extract -> crates/modulos de dominio declarados (ancla por perfil).
# Autoriza: ADR-003 (contratos por archivo y Ley del Código), ADR-010 (SSoT).
# Implementa: P3 (Contratos y sincronización) con generación automática de estructura.
import argparse
import ast
import datetime
import hashlib
import hmac
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_go_extract
import tgd_js_extract
import tgd_rust_extract
import tgd_telemetry

# Fase 13 (ADR-023, decisión del Propietario): techo de tamaño 48000→53248 B
# (52 KiB) CON NOTA — un changeset que deje un archivo del motor entre
# 48000 y 53248 B declara en su motivo por qué (criterio F13-TECHO-52K-
# NOTA). Los límites de exports y fan-out quedan intactos.
# F22-L (ADR-039 §4, precedente F13/ADR-023 con declaración): techo
# 53248→57344 B (56 KiB) y exports 30→34 — la gobernanza de tareas (tabla
# tasks + op task_upsert + GATE) no cabe en el techo anterior y no admite
# carve-out sin partir la transacción. Cambio de MOTOR dentro del mismo
# changeset F22-L, con contrato re-anclado y deuda DEUDA-F22L-TECHO-56K
# registrada (revisar al próximo cambio de motor).
LIMITES = {"limite_tamano": 57344, "limite_exports": 34, "limite_fanout": 8}
# C2 (ADR-074): excepcion de techo para el dispatch de tgd_amend (precedente ADR-058)
def _techo_amend_desde_ssot():
    """Lee TECHO_AMEND de ssot_meta; el literal de LIMITES_POR_ARCHIVO es solo fallback."""
    try:
        conn = C.connect(readonly=True)
        try:
            fila = conn.execute(
                "SELECT value FROM ssot_meta WHERE key='TECHO_AMEND'").fetchone()
        finally:
            C.cerrar_lector(conn)
        return int(fila[0]) if fila else None
    except Exception:
        return None


# fanout 10 de amend: A2b/C1b (2026-12-11) sumaron dos imports estaticos
# deliberados (tgd_delivery, tgd_jev_gate) para hacer visibles sus consumos;
# 9 > 8 default abortaba la fundacion de un hijo fresco (medido en genesis).
LIMITES_POR_ARCHIVO = {"tgd_amend.py": {"limite_tamano": 61440, "limite_fanout": 10},
                       # F6 (2026-12-11): ocupacion firmada en la pared
                       # (validacion + solape) deja el modulo en 61123B
                       # medidos; excepcion de tamano declarada.
                       "tgd_preflight.py": {"limite_tamano": 62000},
                       # ADR-CHECKPOINT-BLOCKS-1244 / CORE v15: módulo canónico
                       # único; excepción F13 explícita por exports y tamano
                       # (autorizada por el Propietario 2026-12-09 para el
                       # bisect de cobertura sin reescribir el modulo).
                       "tgd_checkpoints.py": {"limite_exports": 74, "limite_tamano": 64000},
                       # #95: guard de adaptadores en F09 (+1 import en validate)
                       # F22-Q-V62: --solo para la batería (subconjunto declarado
                       # de checks; default = los 72, intacto). Excepción de
                       # techo declarada en ADR-HQ-VALIDATE-SOLO; sin ella el
                       # flag no cabe (57307/57344 B medido).
                       "tgd_validate.py": {"limite_fanout": 10, "limite_tamano": 60000},
                       # F22-Q-V62: NO_APLICA de perfil en AGENTS-NUCLEO; el
                       # archivo medía 57213/57344 B y el flag no cabe sin
                       # excepción declarada en ADR-HQ-PERFIL-AGNOSTICO.
                       "tgd_checks_v2.py": {"limite_tamano": 60000},
                       # BATOPT S3 (ADR-HQ-BATOPT-HARDCOPY): hardcopy con
                       # hardlinks de solo lectura + _escribible + guardian
                       # por stat en tgd_battery.py (59717B/37 exports medidos;
                       # sin excepcion declarada el slice aborta por techo).
                       # F4b (2026-12-11): P44 benchmark de impacto registrado
                       # en PRUEBAS (61180B medido > 61000B); excepcion de
                       # tamano declarada como las anteriores, exports intactos.
                       # OPT-CUANTIADA (2026-12-12): _copia híbrida (copia real
                       # en paralelo + zips enlazados) medida en exp_hibrida;
                       # el modulo crece por esa implementacion, exports intactos.
                       "tgd_battery.py": {"limite_exports": 38, "limite_tamano": 66000},
                       # F6 (2026-12-11): casos P44/P45/P46 en f11d lo dejan en
                       # 59269B medidos > techo default 57344B; excepcion
                       # declarada de tamano (exports se miden en el slice).
                       # B6 (2026-12-11): P48 lo deja en 62364B/35 exports
                       # medidos; excepcion declarada de ambos limites.
                       "tgd_battery_f11d.py": {"limite_tamano": 86000, "limite_exports": 44},
                       # C5 (2026-12-11): capability_rewire suma 1 export
                       # a amend_ops (35 medidos > default 34).
                       "tgd_amend_ops.py": {"limite_exports": 40},
                       # A1 calidad (2026-12-11, plan adaptativo): techos
                       # JUSTIFICADOS sin partir (decision del Propietario).
                       # Medido: telemetry 57335B sobre el default 57344 (9B
                       # de margen) y diagnostic_check 54209B (94.5%): ambos
                       # son hubs transversales de responsabilidad unica
                       # (telemetria del gate / diagnostico de checks) cuyo
                       # corte a la fuerza dispersaria invariantes que hoy se
                       # leen en un solo modulo. Techo definitivo declarado
                       # con revision obligada si cualquier slice los toca y
                       # supera el 98%: ahi la descomposicion se re-discute
                       # con numeros nuevos, no por inercia.
                       "tgd_telemetry.py": {"limite_tamano": 62000},
                       "tgd_diagnostic_check.py": {"limite_tamano": 60000}}
REF_RE = re.compile(r"(?:ADR|PDR)-\d{3}")




def _valor_ast_estable(v):
    """Representaci?n AST independiente de la versi?n de Python."""
    if isinstance(v, ast.AST):
        campos = {}
        for nombre, valor in ast.iter_fields(v):
            if nombre in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
                continue
            if nombre in ("type_params", "is_lazy") and not valor:
                continue
            estable = _valor_ast_estable(valor)
            if valor is None or valor == "" or valor == [] or valor == {}:
                continue
            campos[nombre] = estable
        return {"tipo": type(v).__name__, "campos": campos}
    if isinstance(v, (list, tuple)):
        return [_valor_ast_estable(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _valor_ast_estable(valor) for k, valor in sorted(v.items(), key=lambda kv: str(kv[0]))}
    if isinstance(v, bytes):
        return {"bytes": v.hex()}
    if isinstance(v, float):
        return {"float": repr(v)}
    return v


def _sha_desde_arbol(arbol) -> str:
    return hashlib.sha256(json.dumps(_valor_ast_estable(arbol), sort_keys=True,
                                     ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


# Cache por proceso: el mismo archivo se hashea por AST en varios checks de
# una sola corrida (medido: 450 llamadas sobre 90 rutas). La clave incluye
# mtime_ns y tamano: si el archivo cambia en disco, la clave cambia.
_AST_CACHE = {}
_TREE_CACHE = {}
_LOCALES_CACHE = {}


def ast_sha256(ruta: str) -> str:
    """SHA256 AST canonico portable entre Python 3.14/3.15 (con cache)."""
    _abs = os.path.abspath(ruta)
    try:
        _st = os.stat(_abs)
        _clave = (_abs, _st.st_mtime_ns, _st.st_size)
    except OSError:
        _clave = None
    if _clave is not None and _clave in _AST_CACHE:
        return _AST_CACHE[_clave]
    # F22-Q-V62 (H2): cache persistente FIRMADA entre procesos, opt-in por
    # entorno (TGD_AST_CACHE_DIR + TGD_CLAVE_RAIZ). Sin ambas, ni se intenta
    # (validate humano no escribe nada). Clave por CONTENIDO (sha256 de los
    # bytes leidos una vez) + version de CPython + version de algoritmo;
    # entrada texto con HMAC (dominio ASTCACHE_V1) verificada con
    # compare_digest ANTES de confiar; cualquier duda = miss y recomputo
    # por la via stdlib de abajo. El hit no puebla _TREE_CACHE (no hay arbol:
    # quien lo necesite re-parsea, correcto por construccion).
    _dir_cache = os.environ.get("TGD_AST_CACHE_DIR")
    _clave_raiz = os.environ.get("TGD_CLAVE_RAIZ")
    if _dir_cache and _clave_raiz:
        _mac_key = hashlib.sha256(_clave_raiz.encode("utf-8")).digest()
        with open(_abs, "rb") as _fh:
            _data = _fh.read()
        _src = hashlib.sha256(_data).hexdigest()
        _ckey = hashlib.sha256(
            f"AST_STABLE_V1|{sys.version_info[0]}.{sys.version_info[1]}|{_src}".encode("utf-8")).hexdigest()
        _ruta_cache = os.path.join(_dir_cache, _ckey + ".json")
        try:
            _ent = json.loads(open(_ruta_cache, encoding="utf-8").read())
            _ast_hit = _ent.get("ast", "")
            _mac_esp = hmac.new(_mac_key, f"ASTCACHE_V1:{_ckey}:{_ast_hit}".encode("utf-8"),
                                hashlib.sha256).hexdigest()
            if (_ent.get("v") == 1 and _ent.get("src") == _src
                    and len(_ast_hit) == 64 and hmac.compare_digest(_ent.get("mac", ""), _mac_esp)):
                if _clave is not None:
                    _AST_CACHE[_clave] = _ast_hit
                return _ast_hit
        except (OSError, ValueError, TypeError):
            pass  # miss silencioso: se recomputa abajo y se reescribe
        _a = ast.parse(_data)
        _h = _sha_desde_arbol(_a)
        if _clave is not None:
            _AST_CACHE[_clave] = _h
            _TREE_CACHE[_clave] = _a
        try:
            os.makedirs(_dir_cache, exist_ok=True)
            _mac = hmac.new(_mac_key, f"ASTCACHE_V1:{_ckey}:{_h}".encode("utf-8"),
                            hashlib.sha256).hexdigest()
            _tmp = _ruta_cache + f".tmp{os.getpid()}"
            with open(_tmp, "w", encoding="utf-8") as _f:
                _f.write(json.dumps({"v": 1, "src": _src, "ast": _h, "mac": _mac}))
            os.replace(_tmp, _ruta_cache)
            _fs = [os.path.join(_dir_cache, x) for x in os.listdir(_dir_cache)
                   if x.endswith(".json")]
            _total = sum(os.path.getsize(x) for x in _fs)
            _restan = len(_fs)
            for _old in sorted(_fs, key=lambda x: os.path.getmtime(x)):
                if _restan <= 8192 and _total <= 64 * 1024 * 1024:
                    break
                try:
                    _total -= os.path.getsize(_old)
                    os.unlink(_old)
                    _restan -= 1
                except OSError:
                    pass
        except OSError:
            pass
        return _h
    with open(ruta, encoding="utf-8") as f:
        _a = ast.parse(f.read())
    _h = _sha_desde_arbol(_a)
    if _clave is not None:
        _AST_CACHE[_clave] = _h
        _TREE_CACHE[_clave] = _a
    return _h


def arbol_cacheado(ruta: str):
    """Arbol AST cacheado por (ruta, mtime_ns, tamano): el analisis lo recorre
    sin mutarlo. Si no esta en cache, lo pobla via ast_sha256."""
    _abs = os.path.abspath(ruta)
    try:
        _st = os.stat(_abs)
        _clave = (_abs, _st.st_mtime_ns, _st.st_size)
    except OSError:
        _clave = None
    if _clave is not None and _clave in _TREE_CACHE:
        return _TREE_CACHE[_clave]
    ast_sha256(ruta)
    if _clave is not None and _clave in _TREE_CACHE:
        return _TREE_CACHE[_clave]
    with open(ruta, encoding="utf-8") as f:
        return ast.parse(f.read())


def extraer_contrato(ruta: str) -> dict:
    """Extrae símbolos, conexiones y refs al Nivel 1 de un archivo .py vía AST."""
    # F22-Q-V62 · reusa el árbol cacheado por ast_sha256 en este proceso en
    # vez de re-parsear el archivo (medido: misma huella de contrato, menos
    # tiempo). El árbol se solo-lee aquí (walk + body), nunca se muta; el
    # texto se sigue leyendo solo para la cabecera de conexiones.
    with open(ruta, encoding="utf-8") as f:
        src = f.read()
    tree = arbol_cacheado(ruta)
    simbolos = []
    for nodo in tree.body:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [a.arg for a in nodo.args.args]
            simbolos.append(f"{nodo.name}({', '.join(args)})")
        elif isinstance(nodo, ast.ClassDef):
            metodos = sum(1 for m in nodo.body if isinstance(m, ast.FunctionDef))
            simbolos.append(f"class {nodo.name}" + (f" · {metodos} métodos" if metodos else ""))
    directorio = os.path.dirname(os.path.abspath(ruta))
    try:
        _clave_dir = (directorio, os.stat(directorio).st_mtime_ns)
    except OSError:
        _clave_dir = None
    if _clave_dir is not None and _clave_dir in _LOCALES_CACHE:
        locales = _LOCALES_CACHE[_clave_dir]
    else:
        locales = {os.path.splitext(f)[0] for f in os.listdir(directorio) if f.endswith(".py")}
        if _clave_dir is not None:
            _LOCALES_CACHE[_clave_dir] = locales
    conexiones = set()
    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Import):
            for a in nodo.names:
                mod = a.name.split(".")[0]
                if mod in locales:
                    conexiones.add(mod + ".py")
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            mod = nodo.module.split(".")[0]
            if mod in locales:
                conexiones.add(mod + ".py")
        elif isinstance(nodo, ast.Call):
            fn = nodo.func
            dinamico = ((isinstance(fn, ast.Name) and fn.id == "__import__") or
                        (isinstance(fn, ast.Attribute) and fn.attr == "import_module"))
            if dinamico and nodo.args and isinstance(nodo.args[0], ast.Constant) \
                    and isinstance(nodo.args[0].value, str):
                mod = nodo.args[0].value.split(".")[0]
                if mod in locales:
                    conexiones.add(mod + ".py")
    cabecera = "\n".join(src.splitlines()[:15])
    _base = os.path.basename(ruta)
    _extra = LIMITES_POR_ARCHIVO.get(_base)
    lim = dict(LIMITES)
    if isinstance(_extra, dict):
        lim.update(_extra)
    elif _extra:
        lim["limite_tamano"] = _extra
    if _base == "tgd_amend.py":
        _techo = _techo_amend_desde_ssot()
        if _techo:
            lim["limite_tamano"] = _techo
    return {
        # F22-Q-V8.2 (ADR-068): la clave es IDENTIDAD — canon() POSIX, invariante
        # al SO. El relpath nativo contaminaba la PK con el sep de quien corría
        # (H3: en Windows inserta 43 + retira 43 = 86 defectos, GSH cambia).
        "ruta_archivo": C.canon(os.path.relpath(ruta, os.path.dirname(C.DB_PATH))),
        "limite_tamano": lim["limite_tamano"],
        "limite_exports": lim["limite_exports"],
        "limite_fanout": lim["limite_fanout"],
        "simbolos": "\n".join(simbolos),
        "conexiones": "\n".join(sorted(conexiones)),
        "refs_nivel1": " ".join(sorted(set(REF_RE.findall(cabecera)))),
        "version": 1,
        # F22-Q-V62 (1.1): reusa el hash ya calculado por ast_sha256 en este
        # proceso en vez de re-hashear el arbol (mismo valor, cache-hit).
        "hash_codigo": ast_sha256(ruta),
        "generador": "ast",
        "ts_sincronizado": datetime.date.today().isoformat(),
        "n_simbolos": len(simbolos),
        "n_conexiones": len(conexiones),
        "tiene_cabecera": "Cabecera de conexiones" in cabecera,
        "tamano": os.path.getsize(ruta),
    }


def archivos_motor(directorio: str):
    for f in sorted(os.listdir(directorio)):
        if f.endswith(".py") and f != "__init__.py":
            yield os.path.join(directorio, f)


# BATOPT A1 · ancla de dominio por perfil (Rust/Go): un proyecto hijo declara
# sus raices de dominio en ssot_meta DOMINIO_EXTRAER_RAICES (JSON: lista de
# {"raiz": "<relativa a la raiz del proyecto>", "lenguaje": "rust"|"go"|"js"}),
# gobernado por meta_set en su propia puerta. Sin esa meta (el taller y todo
# proyecto que no declara dominio) el ancla no genera nada: cero efecto.
# PUERTA ABIERTA para otros lenguajes: nuevo extractor tgd_<lang>_extract con
# extraer(raiz) -> {items, aristas, hash_superficie, archivos_sha256} +
# entrada en este mapa + capacidad declarada. El resto (contratos, derivacion
# al grafo, drift en F09, Atlas/deps) ya es generico sobre la tabla contracts.
_EXTRACTORES_DOMINIO = {"rust": (tgd_rust_extract, "extractor-rust", ".rs"),
                        "go": (tgd_go_extract, "extractor-go", ".go"),
                        "js": (tgd_js_extract, "extractor-js", ".mjs")}
_SALTA_DIRS = {"target", "vendor", "node_modules", ".git", "__pycache__"}


def _raices_dominio(conn):
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='DOMINIO_EXTRAER_RAICES'").fetchone()
    if not fila or not fila[0]:
        return []
    datos = json.loads(fila[0])
    if not isinstance(datos, list):
        raise RuntimeError("DOMINIO_EXTRAER_RAICES malformado: se espera una lista de {raiz, lenguaje}")
    for e in datos:
        if not isinstance(e, dict) or e.get("lenguaje") not in _EXTRACTORES_DOMINIO or not e.get("raiz"):
            raise RuntimeError(f"DOMINIO_EXTRAER_RAICES entrada invalida: {e!r}")
    return datos


def _archivos_dominio(raiz_abs, ext):
    out = []
    for root, dirs, files in os.walk(raiz_abs):
        dirs[:] = [d for d in dirs if d not in _SALTA_DIRS]
        for f in sorted(files):
            if f.endswith(ext):
                out.append(os.path.join(root, f))
    return sorted(out)


def _contratos_dominio(conn, raiz_base):
    """Contratos de archivos .rs/.go de las raices declaradas (misma tabla)."""
    import datetime as _dt
    out = []
    for entrada in _raices_dominio(conn):
        mod, generador, ext = _EXTRACTORES_DOMINIO[entrada["lenguaje"]]
        raiz_abs = os.path.normpath(os.path.join(raiz_base, entrada["raiz"]))
        if not os.path.isdir(raiz_abs):
            continue
        res = mod.extraer(raiz_abs)
        por_archivo = {}
        for d in res["items"]:
            _clave_d = d["archivo"].replace(os.sep, "/")
            if _clave_d.startswith("src/"):
                _clave_d = _clave_d[4:]
            por_archivo.setdefault(_clave_d, []).append(d)
        # mapa modulo -> basename (Rust) y dir -> basenames (Go) para resolver
        # solo aristas INTERNAS (las externas/std no son nodos del grafo).
        modmap, dirmap = {}, {}
        for ruta in _archivos_dominio(raiz_abs, ext):
            rel = os.path.relpath(ruta, raiz_abs).replace(os.sep, "/")
            if ext == ".rs":
                _padre = os.path.dirname(rel.replace(os.sep, "/"))
                partes = [p for p in _padre.split("/") if p not in ("", ".", "src")]
                stem = os.path.splitext(os.path.basename(rel))[0]
                ruta_mod = "::".join(partes + ([] if stem in ("lib", "main", "mod") else [stem])) or "crate"
                modmap[ruta_mod if ruta_mod.startswith("crate") else f"crate::{ruta_mod}"] = os.path.basename(ruta)
                modmap.setdefault("crate", os.path.basename(ruta)) if stem in ("lib", "main") else None
            else:
                dirmap.setdefault(os.path.dirname(rel).replace(os.sep, "/"), []).append(os.path.basename(ruta))
        modulo_go = res.get("modulo") or ""
        for ruta in _archivos_dominio(raiz_abs, ext):
            rel = os.path.relpath(ruta, raiz_abs).replace(os.sep, "/")
            # Clave del extractor: Rust relata desde src/ (parser.rs), Go desde
            # la raiz del modulo (strkit/strkit.go). Normalizar quita src/.
            clave = rel[4:] if (ext == ".rs" and rel.startswith("src/")) else rel
            items = por_archivo.get(clave, por_archivo.get(rel, []))
            campo = "modulo" if items and "modulo" in items[0] else "paquete"
            sup = "\n".join(sorted(f"{d['kind']}:{d['nombre']}@{d[campo]}" for d in items))
            conex = {mod.__name__.split(".")[-1] + ".py"}
            for a in res["aristas"]:
                if a.get("archivo", "").replace(os.sep, "/") not in (rel, clave):
                    continue
                if ext == ".rs" and a.get("tipo") == "use":
                    hacia = a["hacia"].lstrip(":")
                    desde = a.get("desde", "")
                    if hacia.startswith("crate::"):
                        destino = hacia
                    elif hacia.startswith("self::"):
                        destino = desde + "::" + hacia[6:] if desde else hacia[6:]
                    elif hacia.startswith("super::"):
                        n_sup = 0
                        while hacia.startswith("super::"):
                            n_sup += 1; hacia = hacia[7:]
                        base = desde.split("::")[:-n_sup] if n_sup else desde.split("::")
                        destino = "::".join(base + [hacia] if hacia else base)
                    else:
                        continue
                    if destino in modmap:
                        conex.add(modmap[destino])
                elif ext == ".go" and a.get("clase") == "interno":
                    sub = a["hacia"][len(modulo_go) + 1:] if modulo_go and a["hacia"].startswith(modulo_go) else a["hacia"]
                    conex.update(dirmap.get(sub.replace(os.sep, "/"), []))
                elif ext == ".mjs" and a.get("tipo") == "import":
                    # JS: la arista ya trae la ruta normalizada del dominio;
                    # la conexion es el basename si el destino es del dominio.
                    _h = a["hacia"].replace(os.sep, "/")
                    if _h.endswith((".mjs", ".js")):
                        conex.add(os.path.basename(_h))
            tam = os.path.getsize(ruta)
            out.append({
                "ruta_archivo": C.canon(os.path.relpath(ruta, os.path.dirname(C.DB_PATH))),
                "limite_tamano": max(57344, tam),
                "limite_exports": max(34, len(items)),
                "limite_fanout": max(8, len(conex)),
                "simbolos": "\n".join(sorted(f"{d['kind']} {d['nombre']}" for d in items)),
                "conexiones": "\n".join(sorted(conex)),
                "refs_nivel1": "",
                "version": 1,
                "hash_codigo": hashlib.sha256(sup.encode()).hexdigest(),
                "generador": generador,
                "ts_sincronizado": _dt.date.today().isoformat(),
                "n_simbolos": len(items),
                "n_conexiones": len(conex),
                "tiene_cabecera": True,
                "tamano": tam,
            })
    return out


def validar_limites(contrato: dict):
    """Cotejo de los límites del contrato (FILE_TOO_LARGE / CONTRACT_FANOUT_EXCEEDED /
    HEADER_LINE_MISSING). Deviene lista de defectos; vacía = conforme."""
    defectos = []
    if contrato["tamano"] > contrato["limite_tamano"]:
        defectos.append(f"FILE_TOO_LARGE: {contrato['tamano']}B > {contrato['limite_tamano']}B")
    if contrato["n_simbolos"] > contrato["limite_exports"]:
        defectos.append(f"FILE_TOO_LARGE(exports): {contrato['n_simbolos']} > {contrato['limite_exports']}")
    if contrato["n_conexiones"] > contrato["limite_fanout"]:
        defectos.append(f"CONTRACT_FANOUT_EXCEEDED: {contrato['n_conexiones']} > {contrato['limite_fanout']}")
    if not contrato["tiene_cabecera"]:
        defectos.append("HEADER_LINE_MISSING: sin línea de cabecera de conexiones")
    return defectos


def sincronizar(conn, directorio: str, log=print):
    """Genera/re-genera los contratos dentro de la transacción del caller.
    Herencia agnóstica (demo comercial v11 → taller): incluye el RETIRO por
    event sourcing — el contrato de un archivo que ya no vive en el motor se
    retira en esta misma transacción (la fila muere; la historia queda en el
    diario de changesets)."""
    filas = 0
    vivos = set()
    # F22-Q-V62 (1.10): generadores precargados (antes un SELECT por archivo).
    _gen_previo = {r[0]: r[1] for r in conn.execute(
        "SELECT ruta_archivo, generador FROM contracts")}
    for ruta in archivos_motor(directorio):
        c = extraer_contrato(ruta)
        defectos = validar_limites(c)
        if defectos:
            raise RuntimeError(f"contrato de {c['ruta_archivo']} excede límites: " + "; ".join(defectos))
        # Fase 9 (A9-D08, changeset #102): al regenerar un contrato se
        # PRESERVA generador='capability_declare' si la fila almacenada ya lo
        # tenía — el sync re-ancla el AST, no la procedencia gobernanza del
        # contrato (la marca del gate de absorción es de la puerta, no del
        # análisis: normalizarla a 'ast' la perdía).
        if _gen_previo.get(c["ruta_archivo"]) == "capability_declare":
            c["generador"] = "capability_declare"
        conn.execute(
            "INSERT OR REPLACE INTO contracts (ruta_archivo, limite_tamano, limite_exports, limite_fanout, "
            "simbolos, conexiones, refs_nivel1, version, hash_codigo, generador, ts_sincronizado) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (c["ruta_archivo"], c["limite_tamano"], c["limite_exports"], c["limite_fanout"],
             c["simbolos"], c["conexiones"], c["refs_nivel1"], c["version"], c["hash_codigo"],
             c["generador"], c["ts_sincronizado"]))
        filas += 1
        vivos.add(c["ruta_archivo"])
        log(f"   [CONTRATO] {c['ruta_archivo']}: {c['n_simbolos']} símbolos, "
            f"{c['n_conexiones']} conexiones, refs N1: {c['refs_nivel1'] or '(ninguna)'}")
    # Ancla de dominio por perfil (BATOPT A1): contratos .rs/.go de las raices
    # declaradas en DOMINIO_EXTRAER_RAICES; sin meta declarada no genera nada.
    for c in _contratos_dominio(conn, os.path.dirname(os.path.dirname(C.DB_PATH))):
        conn.execute(
            "INSERT OR REPLACE INTO contracts (ruta_archivo, limite_tamano, limite_exports, limite_fanout, "
            "simbolos, conexiones, refs_nivel1, version, hash_codigo, generador, ts_sincronizado) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (c["ruta_archivo"], c["limite_tamano"], c["limite_exports"], c["limite_fanout"],
             c["simbolos"], c["conexiones"], c["refs_nivel1"], c["version"], c["hash_codigo"],
             c["generador"], c["ts_sincronizado"]))
        filas += 1
        vivos.add(c["ruta_archivo"])
        log(f"   [CONTRATO-DOMINIO] {c['ruta_archivo']}: {c['n_simbolos']} símbolos, "
            f"{c['n_conexiones']} conexiones, generador {c['generador']}")
    # Retiro por event sourcing (herencia agnóstica v11.1): sin ejecutor,
    # retirar un script del motor dejaría un CONTRACT_ORPHAN eterno y el
    # manifiesto rehusaría re-firmar (A9-D07) — el drift prometía "retirar por
    # event sourcing"; ahora el sync lo cumple dentro de la transacción.
    for (ruta,) in conn.execute("SELECT ruta_archivo FROM contracts").fetchall():
        if ruta not in vivos:
            conn.execute("DELETE FROM contracts WHERE ruta_archivo=?", (ruta,))
            log(f"   [RETIRO] {ruta}: contrato retirado por event sourcing "
                "(sin archivo vivo en el motor)")
    return filas


def verificar(conn, directorio: str, log=print):
    """Re-extrae y compara contra lo almacenado: caza CONTRACT_DRIFT (hash de código)."""
    drifts, ok = [], 0
    almacenados = {r[0]: r[1] for r in conn.execute("SELECT ruta_archivo, hash_codigo FROM contracts")}
    for ruta in archivos_motor(directorio):
        c = extraer_contrato(ruta)
        if c["ruta_archivo"] not in almacenados:
            drifts.append(f"CONTRACT_MISSING: {c['ruta_archivo']} sin contrato almacenado")
        elif almacenados[c["ruta_archivo"]] != c["hash_codigo"]:
            drifts.append(f"CONTRACT_DRIFT: {c['ruta_archivo']} cambió sin sincronizar contrato "
                          f"(hash almacenado {almacenados[c['ruta_archivo']][:12]}… ≠ actual {c['hash_codigo'][:12]}…)")
        else:
            ok += 1
    # Ancla de dominio (BATOPT A1): mismo cotejo para .rs/.go declarados; sus
    # filas no cuentan como huerfanas Python (las caza el retiro de dominio).
    _dom = _contratos_dominio(conn, os.path.dirname(os.path.dirname(C.DB_PATH)))
    _dom_rutas = set()
    for c in _dom:
        _dom_rutas.add(c["ruta_archivo"])
        if c["ruta_archivo"] not in almacenados:
            drifts.append(f"CONTRACT_MISSING: {c['ruta_archivo']} sin contrato almacenado (dominio)")
        elif almacenados[c["ruta_archivo"]] != c["hash_codigo"]:
            drifts.append(f"CONTRACT_DRIFT: {c['ruta_archivo']} cambió sin sincronizar contrato (dominio; "
                          f"hash almacenado {almacenados[c['ruta_archivo']][:12]}… ≠ actual {c['hash_codigo'][:12]}…)")
        else:
            ok += 1
    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH)).replace(os.sep, "/")
                                    for r in archivos_motor(directorio)} - _dom_rutas
    for r in sorted(huerfanos):
        drifts.append(f"CONTRACT_ORPHAN: contrato de {r} sin archivo vivo (retirar por event sourcing)")
    # #95 ? guard de NO-REGRESI?N del frente de adaptadores (meta m?vil).
    # La lista NO est? hardcodeada: se deriva de ssot_meta.ADAPTER_MIGRADOS,
    # sembrada por la puerta. Cubre Import e ImportFrom y falla cerrado si el
    # m?dico migrado desaparece (renombrado).
    _raw = None
    try:
        _fila = conn.execute("SELECT value FROM ssot_meta WHERE key='ADAPTER_MIGRADOS'").fetchone()
        _raw = _fila[0] if _fila else None
    except sqlite3.Error:
        _raw = None
    if not _raw:
        drifts.append("ADAPTER_REGRESSION_SIN_FUENTE: falta ssot_meta.ADAPTER_MIGRADOS")
    else:
        for _stem in json.loads(_raw):
            _nombre = _stem if _stem.endswith(".py") else _stem + ".py"
            _ruta = os.path.join(directorio, _nombre)
            if not os.path.isfile(_ruta):
                _contratado = conn.execute(
                    "SELECT COUNT(*) FROM contracts WHERE ruta_archivo LIKE ?",
                    ("%" + _nombre,)).fetchone()[0]
                if _contratado:
                    drifts.append(f"ADAPTER_REGRESSION: {_nombre} no existe (renombrado/ausente)")
                continue
            with open(_ruta, encoding="utf-8", errors="replace") as _f:
                _arbol = ast.parse(_f.read(), filename=_nombre)
            if any((isinstance(_n, ast.Import)
                    and any(_a.name.split(".")[0] == "sqlite3" for _a in _n.names))
                   or (isinstance(_n, ast.ImportFrom)
                       and (_n.module or "").split(".")[0] == "sqlite3")
                   for _n in ast.walk(_arbol)):
                drifts.append(f"ADAPTER_REGRESSION: {_nombre} importa sqlite3 directamente")
    for d in drifts:
        log(f"   [DRIFT] {d}")
    log(f"   contratos verificados conformes: {ok} · drifts: {len(drifts)}")
    return drifts


def main():
    ap = argparse.ArgumentParser(description="Contract-First TGD: AST → contratos")
    ap.add_argument("--sincronizar", action="store_true", help="genera contratos dentro de una transacción propia")
    ap.add_argument("--verificar", action="store_true", help="re-extrae y compara (CONTRACT_DRIFT)")
    args = ap.parse_args()
    directorio = os.path.dirname(os.path.abspath(__file__))
    if not (args.sincronizar or args.verificar):
        print("[SCAN] uso: --sincronizar | --verificar")
        return
    conn = C.connect(readonly=not args.sincronizar)
    if args.sincronizar:
        conn.execute("BEGIN IMMEDIATE")
        # ADR-015: sesión de motor con token nonce:HMAC — el guard total cubre
        # contracts (gobernada) y changesets (diario).
        conn.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'", (C.nuevo_token_tx(),))
        try:
            h0 = C.state_hash(conn)
            n = sincronizar(conn, directorio)
            h1 = C.state_hash(conn)
            conn.execute("INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado) "
                         "VALUES (datetime('now'), 'Contract-First: regeneración AST de contratos', ?, ?, ?, 'aplicado')",
                         (h0, h1, n))
            # Cierre del juez (ADR-019 R3a): todo changeset cerrado desde V4
            # lleva su fila changeset_outcome; sin ella el validador marca
            # USO_DENOMINADOR_HUECO (NEW-06) — el sync standalone también es
            # telemetría visible.
            cid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            tgd_telemetry.juez_cerrar_changeset(conn.cursor(), cid, "aplicado", n_ops=1)
            conn.execute("UPDATE ssot_meta SET value = ? WHERE key = 'GLOBAL_STATE_HASH'", (h1,))
            conn.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
            conn.commit()
            print(f"[SCAN] {n} contratos sincronizados por AST · hash {h0[:12]}… → {h1[:12]}…")
        except Exception as exc:
            conn.rollback()
            print(f"[SCAN][ROLLBACK] {exc}")
            sys.exit(1)
        C.checkpoint_cerrado(conn)
        return
    if args.verificar:
        # Fase 6 (S2, handoff del Auditor 6): veredicto ESTRUCTURADO ante un
        # esquema malformado — la v5 moría con traceback si faltaba la tabla
        # contracts; ahora el exit 1 lleva causa legible por máquina.
        try:
            drifts = verificar(conn, directorio)
        except sqlite3.Error as exc:
            print(f"VEREDICTO: ROJO — SCHEMA_ILEGIBLE: la verificación contract-first no puede "
                  f"leer el esquema del SSoT ({type(exc).__name__}: {exc}) — fail-closed "
                  "(fase 6, S2)")
            C.cerrar_lector(conn)
            sys.exit(1)
        except Exception as exc:
            print(f"VEREDICTO: ROJO — COTEJO_IMPOSIBLE: la verificación contract-first abortó "
                  f"por {type(exc).__name__}: {exc} — fail-closed (fase 6, S2)")
            C.cerrar_lector(conn)
            sys.exit(1)
        print(f"[SCAN] verificación contract-first: {'VERDE' if not drifts else 'ROJO (' + str(len(drifts)) + ' drifts)'}")
        print(f"VEREDICTO: {'VERDE' if not drifts else 'ROJO'} — contratos AST: "
              f"{len(drifts)} drift(s) de código del motor contra el ancla firmada")
        C.cerrar_lector(conn)
        sys.exit(0 if not drifts else 1)


if __name__ == "__main__":
    main()

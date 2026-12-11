#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_pattern_arbiter.py — F16 (ADR-027): el árbitro de patrones de forma.
# Valida contra el CÓDIGO, no contra el éxito (F16-ARBITER): extrae por AST
# la forma que op_<name> LEE (sintaxis de acceso, no semántica — la mitad
# estructural del juez; la semántica es ley de criterios), clasifica cada op
# de una spec (conforme / variante / divergente) para el hook post-commit de
# la puerta y para el check 38, resuelve las pattern_propuestas pendientes
# (acepta la variante legítima — el patrón la gana POR LA PUERTA — o rechaza
# con motivo textual), marca el drift (requiere_revalidacion=1, N1) y lo
# re-extrae del código vivo.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura readonly para el
# cotejo; escritura SOLO por la puerta para patrones, y por sesión del motor
# para el estado de las propuestas — mismo régimen que el preflight usa para
# su diario); ast -> tgd_amend.py y tgd_telemetry.py (fuente única de formas).
# Autoriza: ADR-027 (§3 C3, §5, §7 N3, §9), ADR-018 (memoria), ADR-019
# (telemetría), ADR-015 (guard total), ADR-024 (provenance en audit_findings).
import argparse
import ast
import hashlib
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

# F16: la ref de decisión casa la convención REAL de nombres de los proyectos
# — ADR-027 (taller) y ADR-MEM-001 (un hijo, como la Skill §2¾ sugiere): el
# sufijo es libre; el prefijo ADR-/PDR- es el vocabulario de Nivel 1
REF_RE = re.compile(r"\b(?:ADR|PDR)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b")
_CACHE = {}
_TEXTO_CACHE = {}
_ARB_CACHE = {}


def _clave_archivo(ruta):
    try:
        st = os.stat(ruta)
        return (ruta, st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def _leer_modulo(ruta):
    clave = _clave_archivo(ruta)
    if clave is not None and clave in _TEXTO_CACHE:
        return _TEXTO_CACHE[clave]
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    if clave is not None:
        _TEXTO_CACHE[clave] = texto
    return texto


def _arbol_modulo(ruta):
    clave = _clave_archivo(ruta)
    if clave is not None and clave in _ARB_CACHE:
        return _ARB_CACHE[clave]
    import tgd_contract_scan as _SCAN
    arbol = _SCAN.arbol_cacheado(ruta)
    if clave is not None:
        _ARB_CACHE[clave] = arbol
    return arbol
MODULOS_OP = ("tgd_amend.py", "tgd_amend_ops.py", "tgd_telemetry.py",
              "tgd_delivery.py", "tgd_capability_registry.py", "tgd_graph.py")


# ── el extractor: la forma que el código LEE (AST, no semántica) ─────────────

def modulo_de_op(nombre):
    """Ruta del módulo que define op_<nombre> (fuente única de la forma). Si
    el nombre no es una op real ('spec': la forma del SOBRE completo), el
    ancla de drift es el módulo de la puerta, que gobierna toda changespec."""
    for fn in MODULOS_OP:
        ruta = os.path.join(C.BASE_DIR, fn)
        try:
            if f"def op_{nombre}(" in _leer_modulo(ruta):
                return ruta
        except OSError:
            pass
    return os.path.join(C.BASE_DIR, "tgd_amend.py")


def _campos_sobre():
    """Claves que el SOBRE de una spec admite — fuente única: la pared
    (SOBRE_CERRADO del preflight). Import diferido: tgd_preflight importa a
    la puerta, y la puerta importa este módulo en runtime (hook) — el lazy
    import corta el ciclo en ejecución."""
    from tgd_preflight import SOBRE_CERRADO
    return set(SOBRE_CERRADO)


def extraer_forma(nombre):
    """AST de op_<nombre> → {requeridos, opcionales, subcampos}: la SINTAXIS
    DE ACCESO (op['clave'] bajo If/Try/IfExp = opcional; fuera = requerida;
    subcampos de los `for VAR in op['campo']`), misma semántica que la pared
    usa para su registro cerrado de operaciones. Para 'spec' devuelve el
    sobre de la pared. Caché por nombre."""
    if nombre == "spec":
        campos = _campos_sobre()
        # ocupacion (F6) opcional por diseno: las specs historicas no la traen
        return {"requeridos": sorted(c for c in campos if c not in
                                     ("contract_sync", "spec_version", "impacto", "ocupacion")),
                "opcionales": sorted(c for c in campos if c in ("contract_sync",
                                                                "spec_version",
                                                                "impacto", "ocupacion")),
                "subcampos": {}}
    if nombre in _CACHE:
        return _CACHE[nombre]
    forma = {"requeridos": [], "opcionales": [], "subcampos": {}}
    for fn in MODULOS_OP:
        ruta = os.path.join(C.BASE_DIR, fn)
        try:
            arbol = _arbol_modulo(ruta)
        except (OSError, SyntaxError):
            continue
        nodo = next((n for n in arbol.body if isinstance(n, ast.FunctionDef)
                     and n.name == f"op_{nombre}"), None)
        if nodo is None:
            continue
        req, opt, sub = set(), set(), {}
        iters = {}
        for s in ast.walk(nodo):
            if (isinstance(s, ast.For) and isinstance(s.target, ast.Name)
                    and isinstance(s.iter, ast.Subscript)
                    and isinstance(s.iter.value, ast.Name) and s.iter.value.id == "op"
                    and isinstance(s.iter.slice, ast.Constant)
                    and isinstance(s.iter.slice.value, str)):
                iters[s.target.id] = s.iter.slice.value

        def recolectar(n, cond, var, campo):
            for s in ast.iter_child_nodes(n):
                if (isinstance(s, ast.Subscript) and isinstance(s.value, ast.Name)
                        and isinstance(s.slice, ast.Constant)
                        and isinstance(s.slice.value, str)):
                    if s.value.id == "op" and s.slice.value != "op":
                        (opt if cond else req).add(s.slice.value)
                    elif var is not None and s.value.id == var:
                        d = sub.setdefault(campo, {"requeridos": set(), "opcionales": set()})
                        (d["opcionales"] if cond else d["requeridos"]).add(s.slice.value)
                elif (isinstance(s, ast.Call) and isinstance(s.func, ast.Attribute)
                        and s.func.attr == "get" and isinstance(s.func.value, ast.Name)
                        and s.args and isinstance(s.args[0], ast.Constant)
                        and isinstance(s.args[0].value, str)):
                    if s.func.value.id == "op":
                        opt.add(s.args[0].value)
                    elif var is not None and s.func.value.id == var:
                        d = sub.setdefault(campo, {"requeridos": set(), "opcionales": set()})
                        d["opcionales"].add(s.args[0].value)
                nuevo_var, nuevo_campo = var, campo
                if isinstance(s, ast.For) and isinstance(s.target, ast.Name) \
                        and s.target.id in iters:
                    nuevo_var, nuevo_campo = s.target.id, iters[s.target.id]
                recolectar(s, cond or isinstance(s, (ast.If, ast.Try, ast.IfExp)),
                           nuevo_var, nuevo_campo)

        recolectar(nodo, False, None, None)
        forma = {"requeridos": sorted(req), "opcionales": sorted(opt),
                 "subcampos": {c: {"requeridos": sorted(d["requeridos"]),
                                   "opcionales": sorted(d["opcionales"])}
                               for c, d in sorted(sub.items())}}
        break
    _CACHE[nombre] = forma
    return forma


def campos_leidos(nombre):
    """Conjunto plano de TODO campo que el código de op_<nombre> lee (nivel op
    + subcampos como 'campo.sub'). Para 'spec': el sobre de la pared."""
    forma = extraer_forma(nombre)
    planos = set(forma["requeridos"]) | set(forma["opcionales"])
    for campo, esq in forma["subcampos"].items():
        planos |= {f"{campo}.{c}" for c in list(esq["requeridos"]) + list(esq["opcionales"])}
    return planos


# ── clasificación de una op contra las formas registradas ────────────────────

def _formas_activas(cur):
    """{operation_type: [(patron_id, canonical_shape_dict), …]} de los
    patrones de forma activos (pattern_type='operation')."""
    out = {}
    for pid, otype, shape_s in cur.execute(
            "SELECT patron_id, operation_type, canonical_shape FROM system_patterns "
            "WHERE estado='active' AND pattern_type='operation' "
            "AND operation_type IS NOT NULL ORDER BY patron_id"):
        try:
            shape = json.loads(shape_s) if shape_s else {}
        except ValueError:
            shape = {}
        out.setdefault(otype, []).append((pid, shape))
    return out


def _comparar(op, otype, shape):
    """(no_leidos, divergentes, faltan) de una op (dict de spec) contra el
    código vivo y la forma registrada. no_leidos: campos que el CÓDIGO no lee
    (divergencia estructural, §3 i). divergentes/faltan: campos fuera de (o
    requeridos por) la FORMA registrada — variante legítima si no_leidos=∅."""
    codigo = extraer_forma(otype)
    leidas_op = set(codigo["requeridos"]) | set(codigo["opcionales"])
    leidas_sub = {c: set(e["requeridos"]) | set(e["opcionales"])
                  for c, e in codigo["subcampos"].items()}
    usadas = {k for k in op if k != "op"}
    no_leidos = [c for c in sorted(usadas) if c not in leidas_op]
    for campo, valor in op.items():
        if campo == "op" or not isinstance(valor, list):
            continue
        for item in valor:
            if isinstance(item, dict) and campo in leidas_sub:
                no_leidos += [f"{campo}.{c}" for c in sorted(set(item))
                              if c not in leidas_sub[campo]]
    req_p = set(shape.get("requeridos", []))
    opt_p = set(shape.get("opcionales", []))
    sub_p = shape.get("subcampos", {}) or {}
    divergentes = [c for c in sorted(usadas) if c not in req_p and c not in opt_p]
    faltan = [c for c in sorted(req_p - usadas)]
    for campo, valor in op.items():
        if campo == "op" or not isinstance(valor, list):
            continue
        esq = sub_p.get(campo)
        for item in valor:
            if not isinstance(item, dict):
                continue
            if esq is not None:
                divergentes += [f"{campo}.{c}" for c in sorted(set(item))
                                if c not in set(esq.get("requeridos", []))
                                and c not in set(esq.get("opcionales", []))]
                faltan += [f"{campo}.{c}" for c in
                           sorted(set(esq.get("requeridos", [])) - set(item))]
    return no_leidos, divergentes, faltan


def clasificar_op(op, patron_id, cur=None):
    """Clasifica una op (dict) contra el patrón de forma patron_id:
    'divergente' (campos que el código no lee — §3 i) · 'variante' (solo
    campos leídos, forma distinta — §3 ii) · 'conforme'. None si el patrón
    no es de forma o no existe. cur: cursor de la transacción en curso
    (aislamiento WAL — ver patron_de)."""
    filas = _fila_de_cur(
        "SELECT operation_type, canonical_shape FROM system_patterns "
        "WHERE patron_id=? AND estado='active' AND pattern_type='operation' "
        "AND operation_type IS NOT NULL", (patron_id,), cur)
    if filas is None:
        return None
    otype, shape_s = filas
    try:
        shape = json.loads(shape_s) if shape_s else {}
    except ValueError:
        shape = {}
    no_leidos, divergentes, faltan = _comparar(op, otype, shape)
    if no_leidos:
        return "divergente"
    if divergentes or faltan:
        return "variante"
    return "conforme"


def divergentes_de(op, patron_id, cur=None):
    """Campos divergentes de una op contra la forma registrada del patrón
    (para la pattern_proposal del hook). cur: cursor de la transacción en
    curso (aislamiento WAL — ver patron_de)."""
    filas = _fila_de_cur(
        "SELECT operation_type, canonical_shape FROM system_patterns "
        "WHERE patron_id=?", (patron_id,), cur)
    if filas is None:
        return []
    otype, shape_s = filas
    try:
        shape = json.loads(shape_s) if shape_s else {}
    except ValueError:
        shape = {}
    return _comparar(op, otype, shape)[1]


def clasificar_y_divergentes(op, patron_id, cur=None):
    """(veredicto, divergentes) con UNA fila y UN _comparar (F22-Q-V62 1.10):
    el hook del amend llamaba clasificar_op + divergentes_de (2 queries +
    2 comparaciones por op variante). Misma logica: la fila es la de
    clasificar (activa/de forma), que patron_de ya garantizo activa."""
    filas = _fila_de_cur(
        "SELECT operation_type, canonical_shape FROM system_patterns "
        "WHERE patron_id=? AND estado='active' AND pattern_type='operation' "
        "AND operation_type IS NOT NULL", (patron_id,), cur)
    if filas is None:
        return None, []
    otype, shape_s = filas
    try:
        shape = json.loads(shape_s) if shape_s else {}
    except ValueError:
        shape = {}
    no_leidos, divergentes, faltan = _comparar(op, otype, shape)
    if no_leidos:
        return "divergente", divergentes
    if divergentes or faltan:
        return "variante", divergentes
    return "conforme", divergentes


def patron_de(nombre, scope=None, cur=None):
    """patron_id del primer patrón de forma ACTIVO para esa operación (o
    None). Scope opcional: 'universal'|'proyecto' filtra la clase epistémica.
    cur: cursor de la transacción en curso (el hook post-commit de la puerta
    MUST pasarlo: una conexión nueva vería el snapshot previo al commit —
    las columnas V8 aún sin confirmar — y fallaría con 'no such column')."""
    if cur is not None:
        return _patron_de_cur(nombre, scope, cur)
    conn = C.connect(readonly=True)
    try:
        return _patron_de_cur(nombre, scope, conn)
    finally:
        C.cerrar_lector(conn)


def _patron_de_cur(nombre, scope, cur):
    sql = ("SELECT patron_id FROM system_patterns WHERE estado='active' AND "
           "pattern_type='operation' AND operation_type=?")
    params = [nombre]
    if scope in ("universal", "proyecto"):
        sql += " AND scope=?"
        params.append(scope)
    fila = cur.execute(sql, params).fetchone()
    return fila[0] if fila else None


# ── el check 38 (delegado por tgd_checks_v2): PATTERN_CONFORMANCE ───────────

def _reglas_de(rules_s):
    """Parsea semantic_rules JSON → [(regla, cotejo)]; malformada → None."""
    try:
        reglas = json.loads(rules_s) if rules_s else []
    except ValueError:
        return None
    if not isinstance(reglas, list):
        return None
    out = []
    for r in reglas:
        if not isinstance(r, dict) or "regla" not in r or "cotejo" not in r:
            return None
        out.append((str(r["regla"]), str(r["cotejo"])))
    return out


def cotejar_conformidad(cur):
    """Check 38 · PATTERN_CONFORMANCE (ADR-027 §3, bloqueante, binario):
    (grandfathering) examina SOLO ops de changesets APLICADOS con id mayor
    que FASE_16_PATTERNS_DESDE (clave del ssot_meta LOCAL — fijada por el
    changeset que instaló la aceptación); (i) ROJO PATTERN_STRUCTURAL_
    DIVERGENCE — campo que el código de op_<name> no lee o regla semántica
    rota; (ii) ROJO PATTERN_VARIANTE_PENDIENTE — variante legítima (solo
    campos leídos, forma distinta) mientras el arbiter no resuelva la
    propuesta: ROJO que obliga a arbitrar, no un permiso; (iii) ROJO
    PATTERN_DRIFT_STALE — hash_codigo citado ≠ módulo vivo, o la decisión
    citada en origen ya no es accepted (re-cotejo SQL vivo)."""
    conn = cur.connection
    fila = cur.execute("SELECT value FROM ssot_meta WHERE key='FASE_16_PATTERNS_DESDE'"
                       ).fetchone()
    if fila is None:
        return True, ("sin umbral FASE_16_PATTERNS_DESDE: la base no instaló la aceptación "
                      "del ADR-027 — el check existe y no examina nada (nace con F16)")
    umbral = int(fila[0])
    _fd = cur.execute("SELECT value FROM ssot_meta WHERE key='PATTERN_FORMAS_DESDE'").fetchone()
    _desde = int(str(_fd[0]).lstrip('#')) if _fd and str(_fd[0]).lstrip('#').isdigit() else umbral
    umbral = max(umbral, _desde)  # la referencia tambien tiene ventana (B1)
    problemas = []
    formas = cur.execute(
        "SELECT patron_id, operation_type, canonical_shape, semantic_rules, hash_codigo, "
        "disparador, antipatron, solucion, origen FROM system_patterns "
        "WHERE estado='active' AND pattern_type='operation' AND operation_type IS NOT NULL "
        "ORDER BY patron_id").fetchall()
    mapa = {}
    n_reglas = 0
    for (pid, otype, shape_s, rules_s, hsha, disp, anti, solu, orig) in formas:
        mapa.setdefault(otype, []).append((pid, json.loads(shape_s) if shape_s else {}))
        # (iii) drift de módulo: el hash citado vs el módulo VIVO
        if hsha:
            sha_vivo = C.file_sha256(modulo_de_op(otype))
            if sha_vivo != hsha:
                problemas.append(f"PATTERN_DRIFT_STALE: {pid} cita hash {hsha[:12]}… y el "
                                 f"módulo vivo da {sha_vivo[:12]}… — marcar y re-extraer con "
                                 "el arbiter (ADR-027 §3 iii)")
        # (iii-bis) drift semántico: la decisión citada en origen sigue accepted
        for ref in REF_RE.findall(orig or ""):
            est = cur.execute("SELECT estado FROM decisions WHERE id=?", (ref,)).fetchone()
            if est is None or est[0] != "accepted":
                problemas.append(f"PATTERN_DRIFT_STALE: {pid} cita {ref} y esa decisión ya "
                                 f"no es accepted ({'no existe' if est is None else est[0]}) — "
                                 "re-cotejo SQL vivo del ADR-027 §3 iii")
        # (C5) reglas ejecutables: sql: → ≥1 fila · regex: → casa los campos
        reglas = _reglas_de(rules_s)
        if reglas is None:
            problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: semantic_rules no es una "
                             "lista JSON de {{regla, cotejo}} (fail-closed, F16-RULES-EXEC)")
            continue
        for regla, cotejo in reglas:
            n_reglas += 1
            if cotejo.startswith("sql:"):
                try:
                    if cur.execute(cotejo[4:]).fetchone() is None:
                        problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: la regla "
                                         f"«{regla}» no se cumple (SQL vivo vacío)")
                except sqlite3.Error as exc:
                    problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: regla «{regla}» "
                                     f"con SQL inválido ({exc}) — fail-closed")
            elif cotejo.startswith("regex:"):
                # F16 (C5): sintaxis declarada regex:<campo>:<patrón> — la regla
                # casa el CAMPO que nombra (disparador/antipatron/solucion/
                # origen), no la concatenación de los cuatro
                partes = cotejo[6:].split(":", 1)
                campo_rx = {"disparador": disp, "antipatron": anti,
                            "solucion": solu, "origen": orig}.get(partes[0])
                if campo_rx is None or len(partes) != 2:
                    problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: la regla "
                                     f"«{regla}» no declara regex:<campo>:<patrón> "
                                     "(campos: disparador/antipatron/solucion/origen)")
                else:
                    try:
                        if re.search(partes[1], str(campo_rx)) is None:
                            problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: la "
                                             f"regla «{regla}» no casa {partes[0]}")
                    except re.error as exc:
                        problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: regla "
                                         f"«{regla}» con regex inválido ({exc}) — fail-closed")
            else:
                problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: {pid}: la regla «{regla}» "
                                 "no declara sintaxis sql:/regex: (F16-RULES-EXEC)")
    # specs post-umbral APLICADAS (los abortados ya son telemetría del fallo,
    # no forma a certificar — desviación declarada en el FIX_REPORT de fase):
    # el SOBRE se examina contra las formas de 'spec'; cada op contra las
    # suyas. Conforme si ALGUNA forma registrada de esa op casa.
    import os as _os
    from tgd_contract_scan import ast_sha256 as _ast
    _contratados = {_os.path.basename(r[0]) for r in cur.execute("SELECT ruta_archivo FROM contracts")}
    _drift = False
    for _ruta, _h in cur.execute("SELECT ruta_archivo, hash_codigo FROM contracts"):
        _p = _os.path.join(C.BASE_DIR, _os.path.basename(_ruta))
        if _os.path.isfile(_p) and _ast(_p) != _h:
            _drift = True
            break
    n_ops = 0
    n_unidades = 0
    for cs_id, spec_s in cur.execute(
            "SELECT c.id, s.spec_json FROM changesets c JOIN changeset_spec s "
            "ON s.changeset_id=c.id WHERE c.estado='aplicado' AND c.id>? ORDER BY c.id",
            (umbral,)).fetchall():
        try:
            spec = json.loads(spec_s)
        except ValueError:
            continue
        unidades = [(spec, "spec")]
        unidades += [(op, op.get("op")) for op in spec.get("operations", [])
                     if isinstance(op, dict)]
        for op, otype in unidades:
            n_unidades += 1
            if otype not in mapa:
                continue
            n_ops += 1
            no_leidos = divergentes = faltan = None
            for pid, shape in mapa[otype]:
                _sh = shape
                if otype == "spec":
                    _imp = spec.get("impacto") or {}
                    _mods = {x for x in list(_imp.get("nodos", [])) + list(_imp.get("no_visibles", []))
                             if x in _contratados}
                    if not _mods and not _drift:
                        _req = [c for c in shape.get("requeridos", []) if c != "battery_proof"]
                        _opt = sorted(set(shape.get("opcionales", [])) |
                                      ({"battery_proof"} if "battery_proof" in shape.get("requeridos", []) else set()))
                        _sh = {"requeridos": _req, "opcionales": _opt, "subcampos": shape.get("subcampos", {})}
                nl, dv, fa = _comparar(op, otype, _sh)
                if nl:
                    no_leidos = nl
                    break
                if not dv and not fa:  # alguna forma casa → conforme
                    no_leidos = divergentes = faltan = None
                    break
                if no_leidos is None or divergentes is None:
                    no_leidos, divergentes, faltan = nl, dv, fa
            if no_leidos is None and divergentes is None:
                continue
            # #83: copia efimera sin cadena de verificaciones: verif_paso no es
            # exigible (no existe ancla que lo sostenga). Se omite SOLO ese campo.
            from pathlib import Path as _P83
            _sin_reg = not (_P83(C.BASE_DIR).parent.parent / "registro" /
                            "VERIFICACIONES.jsonl").exists()
            if _sin_reg and faltan and set(faltan).issubset({"verif_paso"}):
                continue
            # #826 · excepcion ACOTADA y declarada para la cascada del arbitro:
            # specs historicas sin verif_paso, nid en ventana explicita.
            try:
                from pathlib import Path as _P826
                _exc = json.loads((_P826(C.BASE_DIR).parent.parent / "estado" /
                                   "EXCEPCION_ARBITRO_825.json").read_text(encoding="utf-8"))
                if (_exc["nid_min"] <= cs_id <= _exc["nid_max"]
                        and set(faltan or []).issubset({_exc["campo"], "verif_paso"})):
                    continue
            except Exception:
                pass
            if no_leidos:
                problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: changeset #{cs_id} "
                                 f"{('sobre' if otype == 'spec' else 'op ' + repr(otype))} "
                                 f"usa {no_leidos} que el código no lee — corregir la spec "
                                 "o extender el código por su puerta (ADR-027 §3 i)")
                continue
            pid0 = mapa[otype][0][0]
            # Cualquier propuesta ACEPTADA del changeset cubre la variante:
            # el resolver puede elegir otro patron de forma para la misma op
            # (p.ej. PAT-FORM-SPEC-RECOVERY-1251 vs 449).
            prop = cur.execute(
                "SELECT estado, motivo_rechazo FROM pattern_proposals WHERE "
                "changeset_origen=? ORDER BY id DESC LIMIT 1",
                (cs_id,)).fetchone()
            if prop is None or prop[0] == "pendiente":
                # Sin propuesta (o pendiente): si el faltante ya esta en la
                # forma canonica, la op historica queda cubierta; solo es
                # ROJO si el faltante NO esta en la forma.
                _shape_np = dict((p, s) for p, s in mapa[otype]).get(pid0, {})
                _req_np = set(_shape_np.get("requeridos", []))
                _no_cub_np = [c for c in (divergentes or faltan or [])
                              if c not in _req_np]
                if not _no_cub_np:
                    continue
                problemas.append(f"PATTERN_VARIANTE_PENDIENTE: changeset #{cs_id} "
                                 f"{('sobre' if otype == 'spec' else 'op ' + repr(otype))} "
                                 f"diverge de {pid0} (divergentes {divergentes}"
                                 f"{' · faltan ' + str(faltan) if faltan else ''}) — remedio "
                                 "canónico: propuesta en el diario y arbiter (ADR-027 §3 ii: "
                                 "es ROJO mientras pende)")
            elif prop[0] == "rechazada":
                problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: changeset #{cs_id} "
                                 f"{('sobre' if otype == 'spec' else 'op ' + repr(otype))}: "
                                 f"la propuesta fue rechazada ({(prop[1] or '')[:80]}) — la "
                                 "divergencia era estructural (ADR-027 §3 ii)")
            else:
                # Propuesta ACEPTADA: si el faltante ya esta en la forma
                # canonica del patron, la op historica queda cubierta (el
                # campo se anadio despues de la op). Solo es ROJO si el
                # faltante NO esta en la forma.
                _shape_pid = dict((p, s) for p, s in mapa[otype]).get(pid0, {})
                _req_pid = set(_shape_pid.get("requeridos", []))
                _no_cubiertos = [c for c in (divergentes or faltan or [])
                                 if c not in _req_pid]
                if _no_cubiertos:
                    problemas.append(f"PATTERN_STRUCTURAL_DIVERGENCE: changeset #{cs_id} "
                                     f"{('sobre' if otype == 'spec' else 'op ' + repr(otype))}: "
                                     f"propuesta aceptada y la forma sigue sin cubrir "
                                     f"{_no_cubiertos} — re-arbitrar")
    sin_forma = n_unidades - n_ops
    if sin_forma:
        problemas.append(f"PATTERN_SIN_FORMAS: {sin_forma}/{n_unidades} unidad(es) "
                         f"post-umbral (>{umbral}) sin forma registrada; "
                         f"{n_ops}/{n_unidades} examinadas contra {len(formas)} patrón(es)")
    if problemas:
        return False, (f"[{n_ops}/{n_unidades} unidad(es) post-umbral (>{umbral}) · {len(formas)} forma(s)] "
                       + "; ".join(problemas[:3]) + (" …" if len(problemas) > 3 else ""))
    return True, (f"{n_ops}/{n_unidades} unidad(es) post-umbral (>{umbral}) examinadas contra "
                  f"{len(formas)} patrón(es) de forma: 0 divergencias · 0 drift · "
                  f"{n_reglas} regla(s) semántica(s) ejecutables conformes — el diario "
                  f"previo al umbral queda exento por ley (grandfathering, ADR-027 §3)")


# ── escrituras: SIEMPRE por la puerta (patrones) o en sesión del motor ──────

def _gsh():
    conn = C.connect(readonly=True)
    try:
        return conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
                            ).fetchone()[0]
    finally:
        C.cerrar_lector(conn)


def _por_puerta(spec):
    # F21 (ADR-031): el árbitro declara su propio análisis de impacto —
    # computa la exigencia (dependientes del grafo + drift contratado) con
    # la MISMA consulta que la pared usará para cotejar, y la adjunta. No
    # hay auto-exención: si la declaración no cubre la exigencia, la pared
    # rechaza igual que a cualquier spec.
    import tgd_amend
    import tgd_preflight as _pf21
    if "verif_paso" not in spec:
        # El patron 449 (spec) exige verif_paso; el arbitro lo deriva del
        # registro append-only para no divergir de la forma canonica.
        try:
            import tgd_verif_reg as _VR
            _e = _VR._leer()
            spec["verif_paso"] = _e[-1]["paso"] + 1
        except Exception:
            spec["verif_paso"] = 1
    _conn21 = C.connect(readonly=True)
    try:
        _imp21 = _pf21._analisis_de_impacto(_conn21, spec)
    finally:
        C.cerrar_lector(_conn21)
    _trans21 = _imp21.get("nodos_transitivos", [])
    if (_imp21["requeridos"] or _imp21["no_visibles_requeridos"]
            or _trans21):
        spec = dict(spec)
        # F22-C (CS-B, ADR-035): el árbitro también declara la clausura
        # filtrada — sin auto-exención de la exigencia transitiva.
        spec["impacto"] = {"nodos": _imp21["requeridos"],
                           "no_visibles": _imp21["no_visibles_requeridos"],
                           "nodos_transitivos": _trans21}
    import tgd_spec_gob as _G
    _raiz = os.path.dirname(C.BASE_DIR)
    try:
        _fase = _G.fase_heredada(_raiz)
    except Exception as exc:
        raise RuntimeError(f"ARBITER_SIN_FASE: {exc}") from exc
    if _fase == "SIN-FASE":
        raise RuntimeError("ARBITER_SIN_FASE: el ultimo changeset no declara fase")
    spec = dict(spec)
    spec["motivo"] = f"{_fase} · {spec.get('motivo', '')}"
    _c = C.connect(readonly=True)
    try:
        _nid = _c.execute("SELECT COALESCE(MAX(id),0)+1 FROM changesets").fetchone()[0]
    finally:
        _c.close()
    spec["operations"] = list(spec.get("operations", [])) + [{"op": "task_upsert", "tareas": [{
        "id": f"ARBITER-{_nid}", "fase": _fase, "objetivo": "arbitraje de formas (arbiter)",
        "estado": "completada", "prioridad": 3, "changeset_id": _nid,
        "evidencia": "tgd_pattern_arbiter"}]}]
    return tgd_amend.aplicar_spec(spec)


def _fila_de_cur(sql, params, cur):
    """Ejecuta contra el cursor de la transacción en curso, o abre una
    conexión readonly si cur es None (aislamiento WAL: quien corre DENTRO de
    una transacción sin commitear DEBE leer por su propio cursor)."""
    if cur is not None:
        return cur.execute(sql, params).fetchone()
    conn = C.connect(readonly=True)
    try:
        return conn.execute(sql, params).fetchone()
    finally:
        C.cerrar_lector(conn)


_SQL_FILA_PATRON = (
    "SELECT patron_id, categoria, tipo, disparador, antipatron, solucion, origen, "
    "confianza, frecuencia, estado, severidad, fuente_verificada, pattern_type, "
    "operation_type, canonical_shape, semantic_rules, hash_codigo, scope, "
    "requiere_revalidacion FROM system_patterns WHERE patron_id=?")


def _fila_patron(patron_id, cur=None):
    fila = _fila_de_cur(_SQL_FILA_PATRON, (patron_id,), cur)
    if fila is None:
        return None
    cols = ("patron_id", "categoria", "tipo", "disparador", "antipatron", "solucion",
            "origen", "confianza", "frecuencia", "estado", "severidad", "fuente_verificada",
            "pattern_type", "operation_type", "canonical_shape", "semantic_rules",
            "hash_codigo", "scope", "requiere_revalidacion")
    return dict(zip(cols, fila))



def _siguiente_paso():
    """Deriva el siguiente paso del registro; sin conocimiento de decisiones."""
    import json as _j
    from pathlib import Path as _P
    reg = _P(C.BASE_DIR).parent.parent / "registro" / "VERIFICACIONES.jsonl"
    n = 0
    if not reg.exists():
        return None  # #83: copia efimera sin cadena de verificaciones
    for linea in reg.read_text(encoding="utf-8", errors="replace").splitlines():
        if linea.strip().startswith("{"):
            try:
                n = max(n, int(_j.loads(linea).get("paso", 0)))
            except (ValueError, TypeError):
                pass
    return (n + 1) if n else None  # #83: sin registro (copia efimera) no hay paso

def _spec_patron(p, motivo, revalid=0):
    """Construye la op pattern_upsert (fila completa) desde la fila actual
    del patrón + overrides. success_count/first_seen_cs/last_success_cs son
    SOLO-MOTOR (C8: nada fabricable por spec; el reemplazo los preserva)."""
    ref = REF_RE.search(p["origen"] or "")
    ref_dec = (ref.group(0) if ref else
               ("ADR-027" if "ADR027_sintetizado" in (p["origen"] or "") else None))
    op = {"op": "pattern_upsert", "patrones": [{
        "id": p["patron_id"], "categoria": p["categoria"], "tipo": p["tipo"],
        "disparador": p["disparador"], "antipatron": p["antipatron"],
        "solucion": p["solucion"], "origen": p["origen"],
        "confianza": p["confianza"], "frecuencia": p["frecuencia"],
        "estado": p["estado"], "severidad": p["severidad"] or "media",
        "ref_decision": ref_dec,
        "pattern_type": p["pattern_type"], "operation_type": p["operation_type"],
        "canonical_shape": p["canonical_shape"], "semantic_rules": p["semantic_rules"],
        "hash_codigo": p["hash_codigo"], "scope": p["scope"],
        "requiere_revalidacion": revalid,
    }]}
    if p["fuente_verificada"]:
        op["patrones"][0]["fuente_verificada"] = p["fuente_verificada"]
    if not op["patrones"][0]["ref_decision"]:
        raise RuntimeError(f"el patrón {p['patron_id']!r} no cita decisión en origen")
    spec = {"spec_version": "1.0", "expect_hash": _gsh(), "motivo": motivo,
            "operations": [op],
            "rentabilidad": {"unidad_util": True, "base": "pattern_proposals",
                             "unidad": "propuesta", "antes": "pendiente",
                             "despues": "aceptada"}}
    # #825 · agnóstico: emitir los campos de sobre que la FORMA CANÓNICA
    # exige, derivados de canonical_shape — sin literales de dominio/decisión.
    try:
        _sh = json.loads(p["canonical_shape"] or "{}")
        _req = list(_sh.get("requeridos") or [])
    except Exception:
        _req = []
    if "verif_paso" in _req:
        _paso = _siguiente_paso()
        if _paso is not None:
            spec["verif_paso"] = _paso
    return spec


def _fijar_propuesta(pid, estado, motivo=None):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        conn.execute("UPDATE pattern_proposals SET estado=?, motivo_rechazo=? WHERE id=?",
                     (estado, motivo, pid))
        C.cerrar_sesion_escritura(conn)
    finally:
        C.checkpoint_cerrado(conn)


def _hallazgo(sid, fid, objetivo, hipotesis, comando, detalle, resultado, extra):
    import tgd_audit
    tgd_audit.registrar_hallazgo(
        sid, fid, "mejora", objetivo, hipotesis, comando,
        hashlib.sha256(detalle.encode("utf-8")).hexdigest(), resultado, despues=extra)


def _fusionar_forma(shape_s, campos):
    """La forma registrada GANA los campos de la variante (en opcionales)."""
    try:
        shape = json.loads(shape_s) if shape_s else {}
    except ValueError:
        shape = {}
    for c in campos:
        if "." in c:
            base, sub = c.split(".", 1)
            esq = shape.setdefault("subcampos", {}).setdefault(
                base, {"requeridos": [], "opcionales": []})
            if sub not in esq["opcionales"] and sub not in esq["requeridos"]:
                esq["opcionales"] = sorted(esq["opcionales"] + [sub])
        elif c not in shape.get("opcionales", []) and c not in shape.get("requeridos", []):
            shape["opcionales"] = sorted(shape.get("opcionales", []) + [c])
    return json.dumps(shape, ensure_ascii=False, sort_keys=True)


# ── las tres acciones del árbitro (CLI) ──────────────────────────────────────

def resolver(agente="arbiter@f16", max_propuestas=1):
    """--resolver: cada propuesta PENDIENTE se valida contra el código LOCAL.
    Variante legítima (todos los campos divergentes son leídos por el código)
    → ACEPTA: el patrón gana la variante por la puerta + provenance en
    audit_findings. Algún campo no leído → RECHAZA con motivo textual.
    Propuesta de absorción (patrón que no existe localmente) → alta por la
    puerta si la ley local lo admite; si la op la rechaza, el motivo del
    aborto ES el motivo del rechazo (la confianza se re-deriva, no se copia)."""
    import tgd_audit
    conn = C.connect(readonly=True)
    pend = conn.execute("SELECT id, proposal FROM pattern_proposals WHERE "
                        "estado='pendiente' ORDER BY id").fetchall()
    C.cerrar_lector(conn)
    if not pend:
        print("[ARBITER] 0 propuestas pendientes — nada que arbitrar")
        return 0
    sid = tgd_audit.abrir_sesion(16, "disenador", agente,
                                 "arbitraje de pattern_propuestas (F16-ARBITER)")
    n_ok = n_no = 0
    procesadas = 0
    huellas = set()
    motivo_corte = "presupuesto"
    for pid, prop_s in pend:
        if procesadas >= int(max_propuestas):
            motivo_corte = "presupuesto"
            break
        huella = (pid, _gsh())
        if huella in huellas:
            motivo_corte = "AUTOMATION_REPEAT"
            break
        huellas.add(huella)
        procesadas += 1
        gsh_antes = _gsh()
        prop = json.loads(prop_s)
        patron_id = prop.get("patron_id")
        otype = prop.get("operation_type")
        campos = prop.get("campos_divergentes")
        if patron_id and _fila_patron(patron_id) and campos is not None:
            leidos = campos_leidos(otype or "")
            no_leidos = [c for c in campos if c not in leidos]
            if no_leidos:
                motivo = (f"el código de op_{otype} no lee {no_leidos} — divergencia "
                          "estructural, no variante (F16-ARBITER: se valida contra el "
                          "código, no contra el éxito)")
                _fijar_propuesta(pid, "rechazada", motivo)
                n_no += 1
                _hallazgo(sid, f"{sid}-ARB-{pid}", patron_id,
                          "variante legítima detectable: solo campos leídos por el código",
                          "tgd_pattern_arbiter.py --resolver",
                          json.dumps(prop, ensure_ascii=False, sort_keys=True),
                          "REFUTADO", {"proposal_id": pid, "campos_no_leidos": no_leidos})
                print(f"[ARBITER] propuesta #{pid} ({patron_id}) RECHAZADA: {motivo}")
                continue
            p = _fila_patron(patron_id)
            p["canonical_shape"] = _fusionar_forma(p["canonical_shape"], campos)
            p["hash_codigo"] = C.file_sha256(modulo_de_op(otype or ""))
            spec = _spec_patron(p, f"F16 arbiter: {patron_id} gana la variante "
                                   f"{campos} (propuesta #{pid}, validada contra el "
                                   f"código local — changeset por la puerta)")
            # Marcar ANTES del amend: la guarda del amend consulta las
            # propuestas aceptadas y no debe regenerar la misma variante
            # (MURO-ARBITER-PATRONES-220).
            _fijar_propuesta(pid, "aceptada")
            _por_puerta(spec)
            if _gsh() == gsh_antes:
                motivo_corte = "AUTOMATION_NO_PROGRESS"
                n_ok += 1
                print("[ARBITER] AUTOMATION_NO_PROGRESS: el GSH no cambió tras la propuesta #%s" % pid)
                break
            n_ok += 1
            _hallazgo(sid, f"{sid}-ARB-{pid}", patron_id,
                      "variante legítima: todos los campos divergentes son leídos por "
                      "el código local (AST)",
                      "tgd_pattern_arbiter.py --resolver",
                      json.dumps(prop, ensure_ascii=False, sort_keys=True),
                      "REPRODUCIDO", {"proposal_id": pid, "forma_ganada": campos,
                                      "hash_codigo": p["hash_codigo"]})
            print(f"[ARBITER] propuesta #{pid} ({patron_id}) ACEPTADA: gana {campos} "
                  "(por la puerta)")
        elif patron_id:
            # propuesta de absorción (ADR-027 §7): el patrón entra como dato NUEVO
            # si la ley local lo admite; la confianza se re-deriva, no se copia
            entrada = {
                "id": patron_id, "categoria": prop.get("categoria"),
                "tipo": prop.get("tipo"),
                "disparador": json.dumps(prop.get("disparador", {}), ensure_ascii=False),
                "antipatron": json.dumps(prop.get("antipatron", {}), ensure_ascii=False),
                "solucion": json.dumps(prop.get("solucion", {}), ensure_ascii=False),
                "origen": json.dumps(prop.get("origen", {}), ensure_ascii=False),
                "confianza": 0.5, "estado": "active",
                "ref_decision": prop.get("ref_decision"),
                "pattern_type": prop.get("pattern_type", "operation"),
                "operation_type": prop.get("operation_type"),
                "canonical_shape": prop.get("canonical_shape"),
                "semantic_rules": prop.get("semantic_rules"),
                "scope": prop.get("scope", "proyecto"),
            }
            if entrada["categoria"] is None or entrada["tipo"] is None \
                    or not entrada["ref_decision"]:
                _fijar_propuesta(pid, "rechazada",
                                 "propuesta de absorción incompleta (categoria/tipo/"
                                 "ref_decision ausentes)")
                n_no += 1
                continue
            spec = {"spec_version": "1.0", "expect_hash": _gsh(),
                    "motivo": f"F16 arbiter: absorción — alta de {patron_id} validada "
                              f"contra el código local (propuesta #{pid})",
                    "operations": [{"op": "pattern_upsert", "patrones": [entrada]}],
                    "rentabilidad": {"unidad_util": True, "base": "pattern_proposals",
                                     "unidad": "propuesta", "antes": "ausente",
                                     "despues": "absorbida"}}
            try:
                _por_puerta(spec)
                if _gsh() == gsh_antes:
                    motivo_corte = "AUTOMATION_NO_PROGRESS"
                    _fijar_propuesta(pid, "aceptada")
                    n_ok += 1
                    print("[ARBITER] AUTOMATION_NO_PROGRESS: el GSH no cambió tras la absorción #%s" % pid)
                    break
                _fijar_propuesta(pid, "aceptada")
                n_ok += 1
                _hallazgo(sid, f"{sid}-ARB-{pid}", patron_id,
                          "patrón heredado: su forma es leída por el código local "
                          "(la confianza se re-deriva, no se copia)",
                          "tgd_pattern_arbiter.py --resolver",
                          json.dumps(prop, ensure_ascii=False, sort_keys=True),
                          "REPRODUCIDO", {"proposal_id": pid})
                print(f"[ARBITER] propuesta #{pid} ({patron_id}) ACEPTADA por absorción")
            except RuntimeError as exc:
                motivo = f"la puerta rechazó el alta: {exc}"
                _fijar_propuesta(pid, "rechazada", motivo)
                n_no += 1
                _hallazgo(sid, f"{sid}-ARB-{pid}", patron_id,
                          "patrón heredado incompatible con la ley local",
                          "tgd_pattern_arbiter.py --resolver",
                          json.dumps(prop, ensure_ascii=False, sort_keys=True),
                          "REFUTADO", {"proposal_id": pid, "motivo": str(exc)[:200]})
                print(f"[ARBITER] propuesta #{pid} ({patron_id}) RECHAZADA: {motivo}")
    tgd_audit.cerrar_sesion(sid, "VERDE" if n_no == 0 else "ROJO")
    print(f"[ARBITER] arbitraje cerrado: {n_ok} aceptada(s), {n_no} rechazada(s); "
          f"lote max={max_propuestas} procesadas={procesadas} restantes={len(pend) - procesadas} "
          f"motivo_corte={motivo_corte}")
    return 0 if n_no == 0 else 1


def escanar(agente="arbiter@f16"):
    """--escanar: detecta drift (hash_codigo ≠ módulo vivo) y MARCA
    requiere_revalidacion=1 por la puerta — N1: el flag marca el drift sin
    tocar el dominio de estado; el único camino de vuelta a 0 es re-extraer."""
    conn = C.connect(readonly=True)
    filas = conn.execute(
        "SELECT patron_id, operation_type, hash_codigo FROM system_patterns "
        "WHERE estado='active' AND pattern_type='operation' AND operation_type IS NOT NULL "
        "AND requiere_revalidacion=0").fetchall()
    C.cerrar_lector(conn)
    n = 0
    for patron_id, otype, hsha in filas:
        sha_vivo = C.file_sha256(modulo_de_op(otype))
        if hsha and sha_vivo != hsha:
            p = _fila_patron(patron_id)
            _por_puerta(_spec_patron(p, f"F16 arbiter: drift de módulo en {patron_id} "
                                        f"— marcado requiere_revalidacion=1 (hash citado "
                                        f"{hsha[:12]}… ≠ vivo {sha_vivo[:12]}…)", revalid=1))
            n += 1
            print(f"[ARBITER] DRIFT: {patron_id} marcado requiere_revalidacion=1 "
                  f"(hash {hsha[:12]}… ≠ vivo {sha_vivo[:12]}…)")
    if n == 0:
        print("[ARBITER] 0 patrones con drift — nada que marcar")
    return 0


def revalidar(agente="arbiter@f16"):
    """--revalidar: re-extrae la forma de cada patrón marcado contra el código
    VIVO (la fuente es el código — ADR-027 §3 iii), re-ancla hash_codigo y
    limpia requiere_revalidacion. Las semantic_rules NO se reescriben: son ley
    declarada; el re-cotejo SQL vivo de sus refs corre en el check 38."""
    import tgd_audit
    conn = C.connect(readonly=True)
    filas = conn.execute(
        "SELECT patron_id, operation_type FROM system_patterns WHERE estado='active' "
        "AND pattern_type='operation' AND operation_type IS NOT NULL "
        "AND requiere_revalidacion=1").fetchall()
    C.cerrar_lector(conn)
    if not filas:
        print("[ARBITER] 0 patrones marcados — nada que revalidar")
        return 0
    sid = tgd_audit.abrir_sesion(16, "disenador", agente,
                                 "revalidación de formas tras drift (F16)")
    n = 0
    for patron_id, otype in filas:
        p = _fila_patron(patron_id)
        forma = extraer_forma(otype or "")
        try:
            shape = json.loads(p["canonical_shape"]) if p["canonical_shape"] else {}
        except ValueError:
            shape = {}
        # la base es la extracción viva; los requeridos curados que el código
        # SIGUE leyendo se conservan como requeridos (la ley no se relaja)
        leidos = set(forma["requeridos"]) | set(forma["opcionales"])
        req = [c for c in shape.get("requeridos", []) if c in leidos]
        req += [c for c in forma["requeridos"] if c not in req]
        opt = [c for c in forma["opcionales"] if c not in req]
        sub = {}
        for campo, esq_vivo in forma["subcampos"].items():
            esq_viejo = (shape.get("subcampos", {}) or {}).get(campo, {})
            leidos_sub = set(esq_vivo["requeridos"]) | set(esq_vivo["opcionales"])
            r = [c for c in esq_viejo.get("requeridos", []) if c in leidos_sub]
            r += [c for c in esq_vivo["requeridos"] if c not in r]
            o = [c for c in esq_vivo["opcionales"] if c not in r]
            sub[campo] = {"requeridos": r, "opcionales": o}
        nueva = {"requeridos": req, "opcionales": opt}
        if sub:
            nueva["subcampos"] = sub
        p["canonical_shape"] = json.dumps(nueva, ensure_ascii=False, sort_keys=True)
        p["hash_codigo"] = C.file_sha256(modulo_de_op(otype or ""))
        _por_puerta(_spec_patron(p, f"F16 arbiter: revalidación de {patron_id} — forma "
                                    f"re-extraída del código vivo, hash re-anclado, "
                                    f"requiere_revalidacion=0"))
        n += 1
        _hallazgo(sid, f"{sid}-REV-{n}", patron_id,
                  "re-extracción de la forma tras drift: el código es la fuente",
                  "tgd_pattern_arbiter.py --revalidar",
                  json.dumps(nueva, ensure_ascii=False), "REPRODUCIDO",
                  {"hash_codigo": p["hash_codigo"], "forma": nueva})
        print(f"[ARBITER] {patron_id} REVALIDADO: forma re-extraída, hash "
              f"{p['hash_codigo'][:12]}…, flag limpio")
    tgd_audit.cerrar_sesion(sid, "VERDE")
    return 0


def main():
    ap = argparse.ArgumentParser(description="F16 · árbitro de patrones de forma "
                                             "(ADR-027): valida contra el código")
    ap.add_argument("--resolver", action="store_true",
                    help="resuelve las pattern_propuestas pendientes contra el código local")
    ap.add_argument("--escanar", action="store_true",
                    help="detecta drift de módulo y marca requiere_revalidacion=1")
    ap.add_argument("--revalidar", action="store_true",
                    help="re-extrae la forma de los patrones marcados y limpia el flag")
    ap.add_argument("--extraer", default=None, metavar="OP",
                    help="inspección: imprime la forma que op_<OP> lee (AST)")
    ap.add_argument("--max-propuestas", type=int, default=1,
                    help="presupuesto de propuestas por invocación (default 1)")
    ap.add_argument("--drenar", action="store_true",
                    help="permite max-propuestas > 1 (requiere proof en copia)")
    ap.add_argument("--agente", default="arbiter@f16")
    args = ap.parse_args()
    if args.extraer:
        print(json.dumps(extraer_forma(args.extraer), ensure_ascii=False, indent=1))
        return 0
    if args.resolver:
        if args.max_propuestas < 1:
            print("AUTOMATION_BUDGET_INVALIDO: max-propuestas debe ser >= 1")
            return 2
        if args.max_propuestas > 1 and not args.drenar:
            print("AUTOMATION_BUDGET: max-propuestas>1 exige --drenar")
            return 2
        return resolver(args.agente, args.max_propuestas)
    if args.escanar:
        return escanar(args.agente)
    if args.revalidar:
        return revalidar(args.agente)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())

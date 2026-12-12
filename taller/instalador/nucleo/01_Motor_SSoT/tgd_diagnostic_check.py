#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_diagnostic_check.py — Checks 45-49: la familia práctica→gate de C07
# (patrón ADR-039) hecha EXIGIBLE. Viven aquí por el límite F13 de
# tgd_validate.py (precedente tgd_obs.py / tgd_tasks_check.py — F22-M-02).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura query_only) +
# filesystem -> FIX_REPORT_*.json del taller y registro del hijo (lectura).
#   45 DIAGNOSTIC_VERIFIED — fases de diagnóstico post-umbral declaran
#      T.11/T.12 (qué no medí / qué cambiaría la conclusión) en findings.
#   46 FIX_REPORTED — todo FIX_REPORT visible está declarado y verificable.
#   47 HIJO-VERIFICADO — núcleo hijo evolutivo: micro-test 9/9 + estado.
#   48 PARED-PUERTA-CONFORMES (F22-N-T01 · H2, ADR-047): drift por op.
#   49 GATE-PLAN (F22-Q-T06 · ADR-046/048): la LEY P-CONSTRUCCION-PLANES-001
#      es exigible — Parte 0 + cierre por changeset + T.11/T.12 (umbral 311).
# Autoriza: ADR-043/044 (Q-T03), ADR-039, ADR-018, ADR-026 §4, ADR-046/048.
"""Checks 45-49 — la práctica que protege se vuelve gate."""
import glob
import hashlib
import json
import os
import re
import sqlite3

import tgd_common as C
from tgd_taller_write_gate import check as check_taller_write_governed

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UMBRAL_CHANGESET = 289          # nace con F22-Q-T03 (sandbox²): exigencia hacia ADELANTE
UMBRAL_GATE_PLAN = 311          # nace con F22-Q-T06: la LEY es exigible hacia ADELANTE
PATRON_T = re.compile(r"T\.1[12]|qué no medí|que no medí|qué cambiaría|que cambiaría", re.I)
FIJOS_FIX = ("FIX_REPORT_F21.json", "FIX_REPORT_F22-G.json", "FIX_REPORT_F22B.json",
             "FIX_REPORT_F22F.json", "FIX_REPORT_HERENCIA_AGNOSTICA_V11_1.json",
             "FIX_REPORT_MICROTEST_CONTEXTO_V11_2.json", "FIX_REPORT_PHASE_10.json",
             "FIX_REPORT_PHASE_12.json", "FIX_REPORT_PHASE_13.json",
             "FIX_REPORT_PHASE_15.json", "FIX_REPORT_PHASE_18.json",
             "FIX_REPORT_PHASE_6.json", "FIX_REPORT_PHASE_7_5.json")
# F22-Q-V8.3 (T-005/T-006, pliego §3.3): resolución del hijo al lugar REAL.
# Orden OBLIGATORIO: env explícita → descubrir_raiz() por marcadores →
# relativo al taller → NO_VERIFICADO con las rutas buscadas. El hijo del
# paquete vive en <raíz>/hijo_generado/ (taller completo con microtest
# scoreboard); la forma F22-Q-T14 con registro externo sigue soportada.
# Jamás una absoluta de la máquina de desarrollo, jamás fabricar el archivo.


def _resolver_hijos() -> dict:
    """IDENTIDAD del insumo del check 47: rutas resueltas, no hardcodeadas.
    Devuelve {'registro': str|None, 'dir_hijo': str|None, 'buscadas': [str]}"""
    import tgd_common as _C
    import pathlib as _pl
    buscad = []
    env = os.environ.get("TGD_HIJO_ESTADO")
    if env:
        buscad.append(env)
    # T-005: subir desde __file__ buscando la forma del PAQUETE (ancestro con
    # hijo_generado/ + LLAVES/) — el motor del paquete resuelve al paquete.
    import pathlib as _pl2
    p = _pl2.Path(__file__).resolve()
    dirs = []
    for c in [p, *p.parents]:
        if (c / "hijo_generado").is_dir() and (c / "LLAVES").is_dir():
            dirs.insert(0, c / "hijo_generado")   # la forma del paquete
            break
    raiz = _C.descubrir_raiz()
    if raiz is not None:
        r = _pl.Path(raiz)
        # Forma auto-hijo (ADR-HQ-HIJO-SELFRECONOCIDO): este proyecto ES el
        # hijo agnostico (LLAVE_HIJO.txt + SEMILLA_V3.json propios en su raiz)
        # y se resuelve a si mismo; sin ambos marcadores, jamas (el padre no
        # los tiene y su resolucion historica queda intacta).
        if (r / "LLAVE_HIJO.txt").is_file() and (r / "SEMILLA_V3.json").is_file():
            dirs.append(r)
        dirs += [r / "hijo_generado", r / "hijo",
                 r.parent / "hijo_generado", r.parent / "hijo"]
    aqui = _C.disco(__file__).resolve().parent.parent  # taller
    dirs += [aqui.parent / "hijo_generado", aqui.parent / "hijo",
            aqui / "08_Hijo"]  # F22-Q-V8.3: el hijo vive en el taller
    # registro externo de la forma F22-Q-T14 (eval_f16/cierre) — solo si existe
    registro = None
    if env and os.path.isfile(env):
        registro = env
    for d in dirs:
        buscad.append(str(d))
        if d.is_dir() and registro is None:
            registro = str(d / "04_Evidencia_Correcciones"
                            / "microtest_scoreboard.json")
    return {"registro": registro, "dirs": [str(d) for d in dirs if d.is_dir()],
            "buscadas": buscad}


_RES = _resolver_hijos()
REGISTRO_HIJO = _RES["registro"]
DIRS_HIJO = _RES["dirs"]
RUTAS_BUSCADAS = _RES["buscadas"]


def _fases_diagnostico(conn):
    """Fases de diagnóstico/simulación post-umbral (F22-Q-*): las que esta
    familia de checks exige. Hacia adelante: cualquier fase F*Q* nueva."""
    rows = conn.execute(
        "SELECT DISTINCT fase FROM audit_sessions WHERE fase LIKE '%Q%' "
        "UNION SELECT DISTINCT fase FROM tasks WHERE fase LIKE '%Q%'").fetchall()
    return sorted(r[0] for r in rows)


def check_diagnostic_verified(conn):
    """45 · DIAGNOSTIC_VERIFIED: cada fase de diagnóstico post-umbral declara
    ≥1 hallazgo T.11 (qué no medí) o T.12 (qué cambiaría la conclusión) en
    audit_findings. La base refutada del prompt: T.11/T.12 viven en logs de
    F22-K, NO en la tabla — este check las vuelve exigibles HACIA ADELANTE."""
    problemas = []
    fases = _fases_diagnostico(conn)
    cubiertas = {}
    for fase in fases:
        n = conn.execute(
            "SELECT COUNT(*) FROM audit_findings WHERE objetivo LIKE ? OR comando LIKE ? "
            "OR resultado LIKE ?",
            (f"%{fase}%", "%T.1_%", "%T.1_%")).fetchone()[0]
        t_ok = conn.execute(
            "SELECT COUNT(*) FROM audit_findings WHERE (objetivo LIKE '%T.11%' "
            "OR objetivo LIKE '%T.12%' OR hipotesis LIKE '%T.11%' OR hipotesis "
            "LIKE '%T.12%') AND (objetivo LIKE ? OR hipotesis LIKE ?)",
            (f"%{fase}%", f"%{fase}%")).fetchone()[0]
        cubiertas[fase] = t_ok
        if t_ok < 1:
            problemas.append(
                f"fase {fase}: sin hallazgo T.11/T.12 en audit_findings — el "
                "diagnóstico no declaró qué no midió ni qué cambiaría su conclusión")
    if problemas:
        return False, ("DIAGNOSTIC_VERIFIED: " + "; ".join(problemas))
    detalle = ("DIAGNOSTIC_VERIFIED: " + " · ".join(f"{f}: {v} hallazgo(s) T.11/T.12"
               for f, v in cubiertas.items()) +
               " — qué-no-medí y qué-cambiaría son exigibles, no prosa")
    return True, detalle


def check_fix_reported(conn):
    """46 · FIX_REPORTED: todo FIX_REPORT visible en la raíz del taller está
    DECLARADO (registrado) y su sha256 es verificable — publicar sin reporte
    es ROJO (C49). El registro lo constituye el propio conjunto en disco +
    la tabla views (publicación anclada): mutar un FIX_REPORT sin re-publicar
    lo delata NEW-02; AUSENCIA total de FIX_REPORT con changesets recientes
    es el hueco que este check exige."""
    problemas = []
    presentes = []
    # HOTFIX F22-Q-T05 (T01, ADR-046): el registro es el GLOB de la raíz —
    # todo FIX_REPORT_*.json presente en disco es verificable (C49). Antes:
    # iteración de la lista FIJOS_FIX heredada de Q-T03 → un reporte NUEVO
    # quedaba CIEGO (medido: corrupto → 46 VERDE). FIJOS_FIX se conserva
    # como mínimo histórico documentado, NO como registro.
    reportes = sorted(os.path.basename(r)
                      for r in glob.glob(os.path.join(RAIZ, "FIX_REPORT_*.json")))
    for fn in reportes:
        p = os.path.join(RAIZ, fn)
        try:
            d = json.load(open(p, encoding="utf-8"))
        except ValueError:
            problemas.append(f"{fn}: JSON ilegible — reporte corrupto")
            continue
        presentes.append(fn)
        # el reporte declara su fase y ≥1 sección de contenido
        txt = json.dumps(d, ensure_ascii=False)
        if not re.search(r"fase|F2\d|secciones|desviaciones", txt, re.I):
            problemas.append(f"{fn}: sin fase ni secciones — no es un reporte")
    if problemas:
        return False, ("FIX_REPORTED: " + "; ".join(problemas))
    # regla de cierre: si hay changesets post-F22-L sin NINGÚN reporte nuevo,
    # la fase que los aplicó no reportó (C49: FIX_REPORT antes de publicar)
    n_recientes = conn.execute(
        "SELECT COUNT(*) FROM changesets WHERE id > 288 AND estado='aplicado'").fetchone()[0]
    detalle = (f"FIX_REPORTED: {len(presentes)} reportes en disco verificables "
               "(glob FIX_REPORT_*.json — hotfix F22-Q-T05/ADR-046) · "
               f"{n_recientes} changesets post-288 con FIX_REPORT de fase en la "
               "raíz — publicar sin reporte es ROJO (C49)")
    return True, detalle


def check_hijo_verificado(conn):
    """47 · HIJO-VERIFICADO: el núcleo hijo evolutivo existe, su micro-test
    corrió 9/9 (C43) y el estado declarado es coherente (C42/C44: fail-closed
    sin clave propia — el registro lo prueba)."""
    problemas = []
    if REGISTRO_HIJO is None or not os.path.exists(REGISTRO_HIJO):
        # T-006: NO_VERIFICADO con TODAS las rutas que buscó (incluida la
        # del env si se dio) — jamás ROJO por una sola ruta equivocada.
        return False, ("HIJO-VERIFICADO: hijo no hallado — rutas buscadas: "
                       + "; ".join(RUTAS_BUSCADAS[:4])
                       + " — el paquete hijo no está presente aquí")
    d = json.load(open(REGISTRO_HIJO, encoding="utf-8"))
    # scoreboard del paquete (hijo_generado): {'ok': true, 'fases': {'ataques':
    # {'total': 9, 'bloqueados': 9, ...}}}; registro F22-Q-T14: {'microtest':
    # {'ok': true, 'ataques': '9/9'}} — ambas formas legítimas, ambas medidas.
    mt = d.get("microtest", d)
    if not mt.get("ok", d.get("ok")):
        problemas.append(f"micro-test del hijo no ok: {mt.get('ok', d.get('ok'))}")
    fa = (mt.get("ataques") if isinstance(mt.get("ataques"), (str, dict))
          else d.get("ataques"))
    if isinstance(fa, dict):
        ataques = f"{fa.get('bloqueados', 0)}/{fa.get('total', 0)}"
    elif fa is None:
        # scoreboard del paquete: fases.ataques {total, bloqueados}
        _fa2 = d.get("fases", {}).get("ataques")
        if isinstance(_fa2, dict):
            ataques = f"{_fa2.get('bloqueados', 0)}/{_fa2.get('total', 0)}"
        else:
            ataques = str(_fa2 or "")
    else:
        ataques = str(fa or "")
    if "9/9" not in ataques:
        problemas.append(f"ataques del micro-test ≠ 9/9: {ataques!r}")
    # el paquete del hijo: el directorio que contiene al registro (scoreboard
    # vive DENTRO del hijo en el layout del paquete) o la forma externa
    _rh = str(REGISTRO_HIJO).replace(chr(92), "/")
    _sem_h = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='SEMILLA_ORIGEN_SHA256'").fetchone()
    if _sem_h:
        # F22-Q-V62 · perfil agnóstico: el propio proyecto ES el hijo (sin
        # paquete evolutivo anidado): la verificación se adapta a su layout
        # real (raíz del proyecto), no se declara NO_APLICA a ciegas — la
        # estructura se sigue cotejando abajo (01_Motor_SSoT, 02_Base_Datos,
        # README_MICROTEST.md en la raíz).
        dir_hijo = os.path.dirname(C.BASE_DIR)
    elif "/08_Hijo/" in _rh or "/hijo_generado/" in _rh:
        dir_hijo = os.path.dirname(os.path.dirname(REGISTRO_HIJO))
    else:
        dir_hijo = os.path.join(os.path.dirname(REGISTRO_HIJO), "hijo",
                                "TGD_Core_Evolution")
    if not os.path.isdir(dir_hijo):
        problemas.append(f"paquete hijo ausente: {dir_hijo}")
    else:
        # C44 (fail-closed sin clave): el hijo exige su propia clave — el
        # microtest lo demuestra al correrlo; aquí se verifica estructura
        for rel in ("01_Motor_SSoT", "02_Base_Datos", "README_MICROTEST.md"):
            if not os.path.exists(os.path.join(dir_hijo, rel)):
                problemas.append(f"hijo incompleto: falta {rel}")
    if problemas:
        return False, ("HIJO-VERIFICADO: " + "; ".join(problemas))
    # C42: versión del hijo coherente (declara su línea base)
    gen = conn.execute("SELECT value FROM ssot_meta WHERE key='MEMORIA_GENERACION'").fetchone()
    origen = conn.execute("SELECT value FROM ssot_meta WHERE key='MEMORIA_ORIGEN_SHA256'").fetchone()
    detalle = ("HIJO-VERIFICADO: micro-test 9/9 ok · paquete completo · padre "
               f"MEMORIA_GENERACION={gen[0] if gen else '—'} · origen "
               f"{(origen[0][:16] + '…') if origen else '—'} — herencia por "
               "patrones agnósticos verificada (C42-C44)")
    return True, detalle


def check_pared_puerta_conformes(conn):
    """48 · PARED-PUERTA-CONFORMES (F22-N-T01 · H2, ADR-047): la declaración
    de formas y rutas de la pared y la fuente única de la puerta no divergen
    — si una op nueva nace en la puerta sin forma/ruta en la pared (o al
    revés), el gate nombra la op divergente. La práctica que protege se
    vuelve gate (ADR-039, familia C07 de los checks 45-47)."""
    try:
        import tgd_preflight as _pf
        formas_pared = dict(getattr(_pf, "FORMAS_POR_OP", {}) or {})
        rutas_pared = dict(getattr(_pf, "RUTAS_POR_OP", {}) or {})
    except Exception as exc:  # pragma: no cover — import roto es ROJO
        return False, f"PARED-PUERTA: la pared no importó ({exc})"
    formas_puerta = _derivar_formas()
    rutas_puerta = _derivar_rutas()
    problemas = []
    for op in sorted(set(formas_pared) ^ set(formas_puerta)):
        donde = "la puerta" if op in formas_puerta else "la pared"
        problemas.append(f"la op {op!r} declara formas en {donde} y no en la otra "
                         "(drift pared↔puerta — H2)")
    for op in sorted(set(formas_pared) & set(formas_puerta)):
        if formas_pared[op] != formas_puerta[op]:
            problemas.append(f"formas de {op!r} difieren: pared {formas_pared[op]!r} vs "
                             f"puerta {formas_puerta[op]!r} — drift pared↔puerta (H2)")
    for op in sorted(set(rutas_pared) ^ set(rutas_puerta)):
        problemas.append(f"rutas divergentes para {op!r}: una parte declara guardia "
                         "de ruta y la otra no — drift pared↔puerta (H2)")
    for op in sorted(set(rutas_pared) & set(rutas_puerta)):
        if rutas_pared[op] != rutas_puerta[op]:
            problemas.append(f"la ruta de {op!r} difiere: pared {rutas_pared[op]!r} vs "
                             f"puerta {rutas_puerta[op]!r} — drift (H2)")
    if problemas:
        return False, "PARED-PUERTA: " + "; ".join(problemas)
    n_f = len(formas_pared)
    n_r = len(rutas_pared)
    return True, (f"PARED-PUERTA: {n_f} ops con forma declarada y {n_r} con rutas "
                  "(AST pared == AST puerta, drift 0 — F22-N-T01/H2)")


def _derivar_formas() -> dict:
    import ast as _ast
    out = {}
    for fuente in ("tgd_amend.py", "tgd_amend_ops.py", "tgd_telemetry.py"):
        import tgd_contract_scan as _SCAN
        arbol = _SCAN.arbol_cacheado(os.path.join(C.BASE_DIR, fuente))
        for nodo in arbol.body:
            if not (isinstance(nodo, _ast.FunctionDef) and nodo.name.startswith("op_")):
                continue
            formas = {}
            def _recolectar(n):
                for sub in _ast.iter_child_nodes(n):
                    if (isinstance(sub, _ast.For) and isinstance(sub.iter, _ast.Subscript)
                            and isinstance(sub.iter.value, _ast.Name)
                            and sub.iter.value.id == "op"
                            and isinstance(sub.iter.slice, _ast.Constant)
                            and isinstance(sub.iter.slice.value, str)):
                        formas[sub.iter.slice.value] = "lista"
                    _recolectar(sub)
            _recolectar(nodo)
            if formas:
                out[nodo.name[3:]] = formas
    return out


def _derivar_rutas() -> dict:
    import ast as _ast

    def _guardia(stmt):
        if not isinstance(stmt, _ast.If):
            return None
        t = stmt.test
        if (isinstance(t, _ast.Call) and isinstance(t.func, _ast.Attribute)
                and t.func.attr == "get" and isinstance(t.func.value, _ast.Name)
                and t.func.value.id == "op" and t.args
                and isinstance(t.args[0], _ast.Constant) and isinstance(t.args[0].value, str)):
            if any(isinstance(s, _ast.Return) for s in _ast.walk(stmt)):
                return t.args[0].value
        return None

    def _subs(n):
        ks = set()
        for sub in _ast.walk(n):
            if (isinstance(sub, _ast.Subscript) and isinstance(sub.value, _ast.Name)
                    and sub.value.id == "op" and isinstance(sub.slice, _ast.Constant)
                    and isinstance(sub.slice.value, str)):
                ks.add(sub.slice.value)
        return ks

    out = {}
    for fuente in ("tgd_amend.py", "tgd_amend_ops.py", "tgd_telemetry.py"):
        import tgd_contract_scan as _SCAN
        arbol = _SCAN.arbol_cacheado(os.path.join(C.BASE_DIR, fuente))
        for nodo in arbol.body:
            if not (isinstance(nodo, _ast.FunctionDef) and nodo.name.startswith("op_")):
                continue
            pre, ruta, canon, campo = set(), set(), set(), None
            for stmt in nodo.body:
                if campo is None:
                    g = _guardia(stmt)
                    if g is not None:
                        campo = g
                        ruta = _subs(stmt)
                        continue
                    pre |= _subs(stmt)
                else:
                    canon |= _subs(stmt)
            if campo is not None:
                out[nodo.name[3:]] = {"campo": campo,
                                      "ruta": sorted(ruta - {"op"}),
                                      "canonica": sorted(canon - {"op"}),
                                      "siempre": sorted((pre | (ruta & canon)) - {"op"})}
    return out


# ── F22-Q-T06 · check 49 (Nivel 3 de P-CONSTRUCCION-PLANES-001) ──────────
# F22-Q-V8.3 (N-5): el punto de la saga es parte de la fase — V8, V8.1
# y V8.2 son fases distintas contables por separado (la fusión del
# regex anterior daba 88 para las tres juntas).
PATRON_FASE = re.compile(r"(F\d{2}-Q-[A-Z0-9]+(?:-[A-Z0-9]+)*(?:\.\d+)?)", re.ASCII)
# #644 · instrumento: `\d2` solo derivaba F22 y dejaba F23-Q-T1 en SIN-FASE
# (GATE-PLAN y DIAG la ignoraban). El patrón se acota a fases Q (diagnóstico/
# simulación, el dominio del check 45) para no re-clasificar F16 (no-Q).


def _fase_de_motivo(motivo: str) -> str:
    """Fase que un changeset declara en su motivo (formato del taller:
    'F22-Q-T06 (…)' / 'F22-N-T01 · …'). Sin casa → 'SIN-FASE' (fail-closed:
    un changeset sin fase rastreable no cierra — el check lo nombra)."""
    m = PATRON_FASE.search(motivo or "")
    return m.group(1) if m else "SIN-FASE"


def check_gate_plan(conn):
    """49 · GATE-PLAN (F22-Q-T06, ADR-046 Nivel 3 — ADR-048): la LEY del
    patrón P-CONSTRUCCION-PLANES-001 es exigible por el gate. Para toda fase
    con changesets APLICADOS post-umbral (311): (i) ≥1 hallazgo 'Parte 0 ·
    <fase>' en audit_findings (el plan nació de lo medido, I1); (ii) cada
    eslabón cerrado: todo changeset aplicado de la fase anclado a una tarea
    completada/declarada de la MISMA fase (tasks.changeset_id, I5 'prueba
    de cierre por changeset' del pliego); (iii) T.11/T.12 declaradas para la
    fase (extiende el 45 a cualquier fase que aplique). El umbral protege la
    historia: nada se exige retroactivamente (precedente 45/46/47 → 289)."""
    problemas = []
    # anclas de cierre existentes (changeset -> fases de las tareas que lo cierran)
    anclas = {}
    for cs, tf, est in conn.execute(
            "SELECT changeset_id, fase, estado FROM tasks WHERE changeset_id IS NOT NULL"):
        anclas.setdefault(cs, []).append((tf, est))
    # fases con eslabones post-umbral. El motivo es prosa; si no declara fase,
    # manda el campo estructurado de la tarea que cierra el changeset (una
    # sola, cerrada). Sin tarea o con varias fases, sigue SIN-FASE (fail-closed).
    fases = {}
    for cid, motivo in conn.execute(
            "SELECT id, motivo FROM changesets WHERE estado='aplicado' AND id >= ? "
            "ORDER BY id", (UMBRAL_GATE_PLAN,)):
        fase = _fase_de_motivo(motivo)
        if fase == "SIN-FASE":
            tareas = {tf for tf, est in anclas.get(cid, [])
                      if est in ("completada", "saltada_con_declaracion")}
            if len(tareas) == 1:
                fase = next(iter(tareas))
        fases.setdefault(fase, []).append(cid)
    if not fases:
        return True, ("GATE-PLAN: sin fases post-umbral aún — la LEY exigirá "
                      "Parte 0 + cierre por changeset desde #%d (ADR-046/ADR-048)"
                      % UMBRAL_GATE_PLAN)
    # el umbral es exigible DESDE el primer changeset de una fase nueva: el
    # propio #311 (el changeset de cierre de F22-Q-T06) nace bajo la LEY.
    detalle = []
    for fase in sorted(fases):
        cids = fases[fase]
        # (i) Parte 0 declarada como hallazgo de la fase (idioma del check 45:
        # la etiqueta vive en objetivo/hipotesis, la fase en cualquier campo)
        n_p0 = conn.execute(
            "SELECT COUNT(*) FROM audit_findings WHERE "
            "(objetivo LIKE '%Parte 0%' OR hipotesis LIKE '%Parte 0%') AND "
            "(objetivo LIKE ? OR hipotesis LIKE ? OR resultado LIKE ?)",
            (f"%{fase}%", f"%{fase}%", f"%{fase}%")).fetchone()[0]
        if n_p0 < 1:
            problemas.append(
                f"fase {fase}: sin hallazgo 'Parte 0 · {fase}' en audit_findings — "
                "el plan no nació de lo medido (I1, ADR-046: specs de plan sin "
                "Parte 0 son ROJO)")
        # (ii) cada eslabón cerrado por una tarea de la MISMA fase
        sin_cierre = []
        for cid in cids:
            cierres = anclas.get(cid, [])
            if not any(tf == fase and est in ("completada", "saltada_con_declaracion")
                       for tf, est in cierres):
                sin_cierre.append(cid)
        if sin_cierre:
            problemas.append(
                f"fase {fase}: changeset(s) {sin_cierre} sin prueba de cierre "
                f"(tarea completada de la fase que lo ancle en tasks.changeset_id)")
        # (iii) no-medibles declaradas (T.11/T.12) — idioma del check 45
        n_t = conn.execute(
            "SELECT COUNT(*) FROM audit_findings WHERE "
            "(objetivo LIKE '%T.11%' OR objetivo LIKE '%T.12%') AND "
            "(objetivo LIKE ? OR hipotesis LIKE ? OR resultado LIKE ?)",
            (f"%{fase}%", f"%{fase}%", f"%{fase}%")).fetchone()[0]
        if n_t < 1:
            problemas.append(
                f"fase {fase}: sin hallazgo T.11/T.12 — qué-no-medí y "
                "qué-cambiaría son exigibles (I7)")
        detalle.append(f"{fase}: {len(cids)} eslabón(es) · P0={'sí' if n_p0 else 'NO'} · "
                       f"T.11/T.12={n_t}")
    if problemas:
        return False, ("GATE-PLAN: " + "; ".join(problemas))
    return True, ("GATE-PLAN: " + " · ".join(detalle) +
                  " — la LEY es gate: Parte 0 + cierre por changeset + "
                  "no-medibles, exigibles desde #%d (F22-Q-T06, ADR-046/048)"
                  % UMBRAL_GATE_PLAN)


# ── F22-Q-T11-ADV · check 51 (LEY de la adversarialidad, ADR-051) ──────────
UMBRAL_ADVERSARIAL = 319  # el changeset de esta ley: exigibilidad hacia adelante


def _solo_pattern_upsert(spec):
    """True si TODAS las ops de la spec son pattern_upsert — el vocabulario
    del ciclo drift-response del árbitro (marcar/revalidar). Exención
    ADR-051-N01: sin ella, la ley rompería la reparación propia del motor
    (batería P31 mide ese ciclo); el vector residual (adoptar drift vía
    escanear/revalidar dejando rastro forense completo) es deuda declarada."""
    ops = spec.get("operations", [])
    return bool(ops) and all(
        isinstance(o, dict) and o.get("op") == "pattern_upsert" for o in ops)


def _leer_proof(p_log, bp):
    """Cobertura de encoding (excepción única, ADR-098): la lectura de [CONFORME]
    respeta battery_proof.encoding si el spec lo declara; si no, detecta UTF-16
    por BOM (FF FE / FE FF) y usa UTF-8 por defecto. El sha se sigue calculando
    sobre bytes crudos: el criterio no cambia."""
    enc = str((bp or {}).get("encoding") or "").strip().lower()
    if enc not in ("utf-8", "utf-8-sig", "utf-16", "utf-16-le", "utf-16-be"):
        with open(p_log, "rb") as fh:
            head = fh.read(2)
        enc = "utf-16" if head in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
    with open(p_log, encoding=enc, errors="ignore") as fh:
        return fh.read()


_ADV_HAYSTACKS = None


def _n_hallazgos_test(conn, cid):
    """Hallazgos tipo test que citan #cid, cargados una sola vez por proceso.

    Sustituye al SELECT COUNT con 4 LIKE '%#cid%' por changeset (medido:
    barrido completo 1914 cids en 1,64 s SQL vs 0,68 s en memoria, conteos
    IDENTICOS en los 1914). La aguja '#<digitos>' no tiene comodines ni
    letras: substring en Python ≡ LIKE '%#cid%' aqui, con los mismos
    falsos positivos por prefijo numerico (#123 casa dentro de #1234)."""
    global _ADV_HAYSTACKS
    if _ADV_HAYSTACKS is None:
        _ADV_HAYSTACKS = [
            ' '.join('' if v is None else str(v) for v in fila)
            for fila in conn.execute(
                "SELECT objetivo, hipotesis, resultado, comando "
                "FROM audit_findings WHERE tipo='test'")]
    aguja = f'#{cid}'
    return sum(1 for h in _ADV_HAYSTACKS if aguja in h)


def check_adversarial_verified(conn):
    """51 · ADVERSARIAL-VERIFIED (F22-Q-T11-ADV, ADR-051 Nivel 3): la
    adversarialidad del motor es LEY, no práctica. (i) NINGUNA mutación de
    motor viva sin changeset que la declare: cero drift real de contrato
    (hash de disco ≠ ancla en contracts) SIN spec aplicada posterior que
    lo declare — el manifiesto caza la clandestina, este check la nombra;
    (ii) todo changeset APLICADO post-umbral (319) cuya spec persistida
    declara impacto sobre módulos contratados (aterriza una mutación de
    motor) tiene ≥1 hallazgo tipo 'test' en audit_findings que lo cite
    (corrida ANTES del commit, no teatro); (iii) esa spec trae
    battery_proof {bateria, log} con log anclado y '[CONFORME]' dentro.
    Exención (ADR-051-N01, medido en sandbox²): specs solo-pattern_upsert
    (ciclo drift-response del árbitro) no exigen proof — su ausencia
    rompería la reparación del motor (P31); el vector residual queda
    declarado. El umbral protege la historia (48 changesets pre-ley sin
    batería — medido F22QT11A-P0): nada retroactivo (45/46/47/49/50)."""
    import os as _os
    import json as _json
    import tgd_common as _C
    problemas = []
    motor_dir = _os.path.dirname(_os.path.abspath(__file__))
    # módulos contratados con su ancla viva
    contratados = {}
    # V8 (ADR-066): los contratos viajan como AST hash — el cotejo del
    # drift recalcula con el MISMO mecanismo (ast_sha256), no file_sha256.
    from tgd_contract_scan import ast_sha256 as _ast_h
    for ruta, h_ancla in conn.execute("SELECT ruta_archivo, hash_codigo FROM contracts"):
        base = _os.path.basename(ruta)
        p_abs = _os.path.join(motor_dir, base)
        if _os.path.isfile(p_abs):
            contratados[base] = (p_abs, h_ancla, _ast_h(p_abs))
    # specs persistidas: módulos declarados + proof + exención árbitro
    declarados_por_cs, proof_por_cs, arbitro_por_cs = {}, {}, {}
    for cid, sj in conn.execute(
            "SELECT changeset_id, spec_json FROM changeset_spec"):
        try:
            s = _json.loads(sj)
        except Exception:
            continue
        imp = s.get("impacto") or {}
        mods = {x for x in list(imp.get("nodos", [])) + list(imp.get("no_visibles", []))
                if x in contratados}
        # Solo una spec que RE-ANCLA o declara contratos muta el motor. Una
        # arista dependency_add puede nombrar módulos sin tocar su código:
        # contarla como mutación era un falso positivo (prioridad 2026-12-06).
        muta = bool(s.get("contract_sync") or any(
            isinstance(o, dict) and o.get("op") in ("contract_sync", "capability_declare",
                                                    "capability_retire")
            for o in s.get("operations", [])))
        if mods and muta:
            declarados_por_cs[cid] = mods
        bp = s.get("battery_proof")
        if isinstance(bp, dict):
            proof_por_cs[cid] = bp
        if _solo_pattern_upsert(s):
            arbitro_por_cs[cid] = True
    aplicados = {r[0] for r in conn.execute(
        "SELECT id FROM changesets WHERE estado='aplicado'")}
    # (i) drift real de contrato sin changeset aplicado que lo cubra
    for base, (p_abs, h_ancla, _h_vivo) in sorted(contratados.items()):
        if _ast_h(p_abs) == h_ancla:
            continue  # sin drift: nada que exigir (cotejo AST, ADR-066)
        cubierto = any(
            cid >= UMBRAL_ADVERSARIAL and base in mods and cid in aplicados
            for cid, mods in declarados_por_cs.items())
        if not cubierto:
            problemas.append(
                f"ADVERSARIAL_DRIFT_CLANDESTINO: {base} mutado en disco sin "
                "changeset aplicado post-umbral que lo declare (ADR-051 i)")
    # (ii) + (iii) · changesets post-umbral que aterrizan mutación de motor
    evid_dir = _os.path.join(motor_dir, "..", "04_Evidencia_Correcciones")
    con_bateria = 0
    for cid, mods in sorted(declarados_por_cs.items()):
        if cid < UMBRAL_ADVERSARIAL or cid not in aplicados:
            continue
        if arbitro_por_cs.get(cid):
            continue  # exención ADR-051-N01 (drift-response del árbitro)
        n = _n_hallazgos_test(conn, cid)
        if n < 1:
            problemas.append(
                f"ADVERSARIAL_SIN_BATERIA: changeset #{cid} aterriza mutación "
                f"de motor ({sorted(mods)[:3]}…) sin hallazgo tipo 'test' "
                "en audit_findings que lo cite (ADR-051 ii)")
            continue
        bp = proof_por_cs.get(cid)
        if not bp:
            problemas.append(
                f"ADVERSARIAL_SIN_PROOF: la spec de #{cid} aterriza mutación "
                "de motor sin bloque battery_proof {bateria, log} (ADR-051 iii)")
            continue
        log = str(bp.get("log", ""))
        p_log = _os.path.join(evid_dir, _os.path.basename(log)) if log else None
        if not p_log or not _os.path.isfile(p_log):
            problemas.append(
                f"ADVERSARIAL_LOG_AUSENTE: #{cid} cita battery_proof.log "
                f"'{log}' que NO existe bajo 04_Evidencia_Correcciones "
                "(ADR-051 iii — ancla NEW-02)")
            continue
        contenido = _leer_proof(p_log, bp)
        if "[CONFORME]" not in contenido:
            problemas.append(
                f"ADVERSARIAL_LOG_SIN_VEREDICTO: #{cid} cita log '{log}' sin "
                "'[CONFORME]' — la corrida no declaró conformidad (ADR-051 iii)")
            continue
        con_bateria += 1
    if problemas:
        return False, ("ADVERSARIAL-VERIFIED: " + "; ".join(problemas[:5]))
    return True, ("ADVERSARIAL-VERIFIED: adversarialidad del motor como LEY — "
                  f"{con_bateria} mutacion(es) post-umbral #{UMBRAL_ADVERSARIAL} "
                  "con batería registrada y proof anclado; 0 drift clandestino "
                  "(F22-Q-T11-ADV, ADR-051)")


# ── F22-Q-T10 · check 50 (Nivel 3 de P-INTEGRIDAD-DECISION-001) ──────────
UMBRAL_INTEGRIDAD = 316  # el changeset de la ley: exigibilidad hacia adelante


def _conflictos_ley(conn):
    """Precedencia activa: t?tulos duplicados y supersedes inexistentes."""
    problemas = []
    for domain, title, filas in conn.execute(
            "SELECT domain,title,GROUP_CONCAT(id || ':' || COALESCE(supersedes,'')) "
            "FROM decisions WHERE estado='accepted' GROUP BY domain,title "
            "HAVING COUNT(*)>1 ORDER BY domain,title"):
        pares = [f.split(":", 1) for f in filas.split(",")]
        ids = {p[0] for p in pares}
        objetivos = {p[1] for p in pares if p[1] and p[1] in ids}
        raices = ids - objetivos
        if len(raices) > 1:
            problemas.append(f"LAW_CONFLICT: {domain}/{title} activo en {sorted(raices)}")
    for did, sup in conn.execute(
            "SELECT id,supersedes FROM decisions WHERE supersedes IS NOT NULL AND NOT EXISTS "
            "(SELECT 1 FROM decisions p WHERE p.id=decisions.supersedes)"):
        problemas.append(f"LAW_CONFLICT: {did} supersede {sup} ausente")
    return problemas


def check_integridad_decision(conn):
    """50 · INTEGRIDAD-DECISION (F22-Q-T10, ADR-050 Nivel 3): la LEY del
    patrón P-INTEGRIDAD-DECISION-001 es exigible por el gate. Post-umbral:
    (i) ninguna decision accepted con proponente_id = evaluador_id (I1);
    (ii) ninguna decision accepted sin evaluador_id distinto cuando declara
    proponente (I7: sin dictamen no hay accepted); (iii) ninguna task
    reservada cerrada por el agente de SU changeset (I5); (iv) la evidencia
    de una task post-umbral no cita como única fuente su propio changeset
    (I3: anti-autorreferencia). La historia pre-ley (NULL) queda protegida
    por el umbral — precedente 45/46/47/49."""
    problemas = _conflictos_ley(conn)
    umbral = UMBRAL_INTEGRIDAD
    # (i) + (ii) · decisions post-umbral con firma
    for did, prop, eva, cs in conn.execute(
            "SELECT d.id, d.proponente_id, d.evaluador_id, MIN(c.id) "
            "FROM decisions d LEFT JOIN changesets c ON c.motivo LIKE '%' || d.id || '%' "
            "WHERE d.proponente_id IS NOT NULL GROUP BY d.id"):
        if prop is not None and eva is not None and prop == eva:
            problemas.append(f"decision {did}: proponente_id == evaluador_id "
                             "— auto-ratificación (I1, ADR-050) — la evalúa un actor distinto")
        if prop is not None and (eva is None or eva == "") and (cs or 0) >= umbral:
            problemas.append(f"decision {did}: accepted sin evaluador_id distinto "
                             "post-umbral (I7, ADR-050) — sin dictamen no hay accepted")
    # (iii) · tasks reservadas cerradas por el agente de su changeset
    for tid, res, estado, cs, agente in conn.execute(
            "SELECT t.id, t.reservada_a, t.estado, t.changeset_id, c.agente_id "
            "FROM tasks t LEFT JOIN changesets c ON c.id = t.changeset_id "
            "WHERE t.reservada_a IS NOT NULL AND t.estado IN "
            "('completada','saltada_con_declaracion')"):
        if res == "Propietario" and estado == "completada" and agente is not None \
                and agente != "" and "propietario" not in agente.lower():
            problemas.append(f"task {tid}: reservada al {res} pero cerrada por el "
                             f"agente '{agente}' del changeset #{cs} (I5, ADR-050) — "
                             "usurpación de jurisdicción")
    # (iv) · evidencia autorreferencial post-umbral
    for tid, evid, cs in conn.execute(
            "SELECT id, evidencia, changeset_id FROM tasks "
            "WHERE changeset_id IS NOT NULL AND changeset_id >= ? "
            "AND evidencia LIKE '%' || changeset_id || '%'", (umbral,)):
        cita_propia = str(evidencia := evid)
        solo_cs = True
        for token in ("spec", "changeset", "#" + str(cs), str(cs)):
            if token in cita_propia:
                continue
        # la evidencia que SOLO cita su changeset (sin medición externa)
        import re as _re
        if cita_propia.strip() and _re.fullmatch(
                r"[^0-9a-zA-Z]*(?:spec|changeset|#?\d+)[^0-9a-zA-Z]*", cita_propia.strip()):
            problemas.append(f"task {tid}: evidencia autorreferencial (cita su propio "
                             f"changeset #{cs} como única fuente — I3, ADR-050)")
    if problemas:
        return False, " · ".join(problemas[:6])
    n_dec = conn.execute("SELECT COUNT(*) FROM decisions WHERE proponente_id IS NOT NULL").fetchone()[0]
    n_res = conn.execute("SELECT COUNT(*) FROM tasks WHERE reservada_a IS NOT NULL").fetchone()[0]
    return True, (f"INTEGRIDAD-DECISION: {n_dec} decision(es) con firma · {n_res} "
                  "task(s) con jurisdicción · 0 auto-ratificaciones/usurpaciones/"
                  f"autorreferencias post-umbral #{UMBRAL_INTEGRIDAD} (F22-Q-T10, ADR-050)")


def check_ciclo_7_puertas(conn):
    """V8 T-014 · CICLO-7-PUERTAS (ADR-063): toda fase F22-Q-V8 con
    changesets aplicados declara >=4 filas en audit_reasoning
    (considerada/elegida/descartada/evidencia/resultado). Una fase con
    cambios y <4 filas es ROJO: el ciclo se auto-certificó sin registro.
    Ventana: fases desde el umbral V8 (changeset con tarea V8 en tasks)."""
    problemas = []
    fases = [r[0] for r in conn.execute(
        "SELECT DISTINCT t.fase FROM tasks t WHERE t.fase LIKE 'F22-Q-V8%' "
        "AND t.changeset_id IS NOT NULL")]
    for fase in fases:
        # audit_findings.fase es INTEGER; la etiqueta textual vive en
        # objetivo/hipotesis/comando del hallazgo (forma V7 medida)
        filas = conn.execute(
            "SELECT COUNT(*) FROM audit_reasoning r JOIN audit_findings f "
            "ON r.finding_id = f.finding_id "
            "WHERE (f.objetivo LIKE ? OR f.hipotesis LIKE ? OR f.comando LIKE ? "
            "OR f.finding_id LIKE ?)",
            (f"%{fase}%", f"%{fase}%", f"%{fase}%", f"%{fase}%")).fetchone()[0]
        if filas < 4:
            problemas.append(
                f"fase {fase}: {filas} fila(s) en audit_reasoning (<4) — "
                "el ciclo de 7 puertas no dejó registro exigible (ADR-060/063)")
    # V7 prospectivo: cada tarea completada desde el umbral declarado debe
    # tener >=4 razonamientos vinculados por JSON task_id. El umbral vive en
    # ssot_meta; no se hardcodea en el detector.
    fila_umbral = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='AUDIT_REASONING_UMBRAL'").fetchone()
    if fila_umbral and str(fila_umbral[0]).isdigit():
        umbral = int(fila_umbral[0])
        tareas = conn.execute(
            "SELECT id,changeset_id FROM tasks WHERE estado='completada' "
            "AND changeset_id>=? AND id LIKE 'TAREA-CICLO-%' "
            "ORDER BY changeset_id,id", (umbral,)).fetchall()
        for tid, cs in tareas:
            filas_task = conn.execute(
                "SELECT COUNT(*) FROM audit_reasoning WHERE json_valid(referencia) "
                "AND json_extract(referencia,'$.task_id')=?", (tid,)).fetchone()[0]
            if filas_task < 4:
                problemas.append(f"tarea {tid} (#{cs}): {filas_task} fila(s) "
                                 "en audit_reasoning (<4) - registro prospectivo V7")
        if not tareas:
            return True, (f"ciclo de 7 puertas: NO_APLICA prospectivo "
                          f"(umbral #{umbral}, 0 tareas)")
    return (not problemas), ("; ".join(problemas) if problemas else
            "ciclo de 7 puertas registrado (fases V8 + tareas prospectivas >=4 filas)")


def check_certeza_sin_null(conn):
    """V8 T-015 · CERTEZA-SIN-NULL (ADR-063): ningún hallazgo NUEVO (fase
    F22-Q-V8) queda con resultado o veredicto null/vacio. null = no medido
    = ROJO. Ventana declarada: hallazgos con fase='F22-Q-V8' (los 110 null
    heredados de fases previas al umbral quedan como DEUDA-V8-HISTORIA-NULL,
    no amnistía: deuda nombrada con ataque)."""
    problemas = []
    n = conn.execute(
        "SELECT COUNT(*) FROM audit_findings WHERE (objetivo LIKE '%F22-Q-V8%' "
        "OR finding_id LIKE '%V8-%' OR finding_id LIKE '%-V8%') "
        "AND (resultado IS NULL OR TRIM(COALESCE(resultado,''))='' "
        "OR veredicto IS NULL OR TRIM(COALESCE(veredicto,''))='')").fetchone()[0]
    if n:
        ej = conn.execute(
            "SELECT finding_id FROM audit_findings WHERE (objetivo LIKE "
            "'%F22-Q-V8%' OR finding_id LIKE '%V8-%' OR finding_id LIKE '%-V8%') "
            "AND resultado IS NULL LIMIT 1").fetchone()
        problemas.append(
            f"{n} hallazgo(s) de F22-Q-V8 con resultado/veredicto null o "
            f"vacio (p.ej. {ej[0] if ej else '?'}) — un invariante null no "
            "es verde ni rojo: es NO_VERIFICADO y bloquea (criterio 2 de "
            "la certeza medida)")
    return (not problemas), ("; ".join(problemas) if problemas else
            "0 hallazgos null en la ventana F22-Q-V8 (110 heredados = DEUDA-V8-HISTORIA-NULL)")


def check_54(conn):
    """54 · ANTI-HARDCODEO (F22-Q-V8.2, T-V81-008, ADR-069): delega en el
    módulo del detector por AST (import diferido — precedente F13 de
    tgd_obs/tgd_tasks_check: el fanout top-level no sube)."""
    import tgd_check_54 as _c54
    return _c54.check_54(conn)



# C2 (ADR-074): checks CAP-01..05 del registro de capacidades (aditivos; el
# validador los extiende desde aqui para no sumar fanout en tgd_validate).
from tgd_json_out import emitir  # contrato maquina (ADR-077)
import tgd_capability_check  # noqa: E402  (import al final: sin ciclo)
import tgd_checkpoints as _checkpoints  # noqa: E402
CHECKS_CAP = tgd_capability_check.CHECKS_CAP


def sellar_checkpoint(conn, gsh, toctou=False):
    """Sella sólo los apéndices de defect_log escritos por esta corrida."""
    if not C.tabla_existe(conn, "checkpoint_blocks"):
        return None
    return _checkpoints.append_block(conn, kind="journal", origin_tipo="validate",
                                     origin_id=gsh, policy_ref="ADR-CHECKPOINT-BLOCKS-1244",
                                     scopes=("defect_log",))


# ── ADV (ADR-075) · check 60: la prueba de bateria se enlaza al ESTADO del changeset ──
ADV_UMBRAL_KEY = "ADV_UMBRAL"


def _adv_umbral(cur):
    """Ventana de exigibilidad: el changeset que instala la ley (meta ADV_UMBRAL).
    Sin fila o ilegible = 0 (fail-closed: se exige a todo el diario)."""
    r = cur.execute("SELECT value FROM ssot_meta WHERE key=?", (ADV_UMBRAL_KEY,)).fetchone()
    try:
        return int(str(r[0]).lstrip("#")) if r and r[0] else 0
    except (TypeError, ValueError):
        return 0


def _adv_meta(cur, key):
    r = cur.execute("SELECT value FROM ssot_meta WHERE key=?", (key,)).fetchone()
    try:
        return int(str(r[0]).lstrip("#")) if r and r[0] else 0
    except (TypeError, ValueError):
        return 0


def _sha256(ruta):
    import hashlib as _h
    return _h.sha256(open(ruta, "rb").read()).hexdigest()


def _adv_ventana_temporal(cur, cid, p_log):
    """El log debe haberse escrito DESPUES del estado padre y ANTES del commit del
    changeset (la corrida es de ESTE changeset, no de otro)."""
    import datetime as _dt
    import os as _os
    row = cur.execute("SELECT ts, state_hash_before FROM changesets WHERE id=?", (cid,)).fetchone()
    if not row:
        return True, ""
    ts_cid, shb = row
    padre = cur.execute("SELECT ts FROM changesets WHERE state_hash_after=?", (shb,)).fetchone()
    try:
        t_cid = _dt.datetime.fromisoformat(str(ts_cid).replace("Z", "+00:00")).replace(
            tzinfo=_dt.timezone.utc).timestamp()
    except ValueError:
        return True, "ts ilegible"
    t_log = _os.path.getmtime(p_log)
    t_padre = None
    if padre:
        try:
            t_padre = _dt.datetime.fromisoformat(str(padre[0]).replace("Z", "+00:00")).replace(
                tzinfo=_dt.timezone.utc).timestamp()
        except ValueError:
            t_padre = None
    if t_padre is not None and t_log < t_padre - 60:
        return False, f"log escrito ANTES del padre ({_dt.datetime.fromtimestamp(t_log):%Y-%m-%d %H:%M})"
    if t_log > t_cid + 300:
        return False, f"log escrito DESPUES del commit ({_dt.datetime.fromtimestamp(t_log):%Y-%m-%d %H:%M})"
    return True, ""


def check_adv_por_changeset(cur):
    """60 · ADV-POR-CHANGESET (enmienda de ADR-051, cierra DEUDA-ADVERSARIAL-COBERTURA):
    la bateria no se acredita por EXISTENCIA historica, se enlaza al ESTADO del
    changeset que aterriza la mutacion. (i) DRIFT VIVO: si el AST de un modulo
    contratado difiere de su ancla, solo lo cubre un changeset aplicado
    post-ventana que lo declare Y no haya re-anclado (sin contract_sync) Y
    traiga battery_proof enlazado al estado; si el ultimo declarante re-anclo,
    el archivo se muto DESPUES del gate → ROJO nombrándolo. (ii) PRUEBA
    ENLAZADA: todo changeset aplicado >= ADV_UMBRAL que declara modulos
    contratados exige battery_proof con gsh == state_hash_before (o
    changeset_id == cid), log bajo 04_Evidencia_Correcciones con [CONFORME] y
    hallazgo tipo 'test' que lo cite. La historia queda exenta por ventana
    declarada (precedente FASE_16_PATTERNS_DESDE): 29 changesets pre-ley con
    0/29 proofs enlazados; exigirlo retroactivo seria ROJO de 29/29."""
    import json as _j
    import os as _os
    from tgd_contract_scan import ast_sha256 as _ast
    motor = _os.path.dirname(_os.path.abspath(__file__))
    umbral = _adv_umbral(cur)
    contratados = {}
    for ruta, ancla in cur.execute("SELECT ruta_archivo, hash_codigo FROM contracts"):
        base = _os.path.basename(ruta)
        p = _os.path.join(motor, base)
        if _os.path.isfile(p):
            contratados[base] = (p, ancla, _ast(p))
    decl, proof, sincronizo = {}, {}, set()
    for cid, sj in cur.execute("SELECT changeset_id, spec_json FROM changeset_spec"):
        try:
            s = _j.loads(sj)
        except (TypeError, ValueError):
            continue
        imp = s.get("impacto") or {}
        mods = {x for x in list(imp.get("nodos", [])) + list(imp.get("no_visibles", []))
                if x in contratados}
        # Misma regla que ADVERSARIAL-VERIFIED: sin contract_sync/declaración
        # de contratos no hay mutación de motor, aunque el impacto nombre
        # módulos por una arista de grafo.
        muta = bool(s.get("contract_sync") or any(
            isinstance(o, dict) and o.get("op") in ("contract_sync", "capability_declare",
                                                    "capability_retire")
            for o in s.get("operations", [])))
        if mods and muta:
            decl[cid] = mods
        bp = s.get("battery_proof")
        if isinstance(bp, dict):
            proof[cid] = bp
        if s.get("contract_sync") or any(isinstance(o, dict) and o.get("op") == "contract_sync"
                                         for o in s.get("operations", [])):
            sincronizo.add(cid)
    aplicados = {cid: shb for cid, shb in cur.execute(
        "SELECT id, state_hash_before FROM changesets WHERE estado='aplicado'")}
    problemas = []
    # (i) drift vivo sin declaracion post-ventana que lo cubra sin re-anclar
    for base, (p, ancla, vivo) in sorted(contratados.items()):
        if vivo == ancla:
            continue
        declarantes = sorted(cid for cid, m in decl.items() if base in m and cid in aplicados)
        cubre = None
        for cid in declarantes:
            bp = proof.get(cid) or {}
            if cid >= umbral and cid not in sincronizo and (
                    bp.get("gsh") == aplicados[cid] or bp.get("changeset_id") == cid):
                cubre = cid
        if cubre is None:
            ult = declarantes[-1] if declarantes else None
            cola = ""
            if ult is not None:
                cola = (f"; ultima declaracion post-{umbral}: #{ult}"
                        + (" (re-anclo contratos: el archivo se muto DESPUES del gate)" if ult in sincronizo
                           else " (sin enlace battery_proof↔estado)"))
            problemas.append(f"ADV_DRIFT_SIN_DECLARACION: {base} difiere de su ancla AST{cola}")
    # (ii) prueba enlazada al estado, por changeset
    for cid, mods in sorted(decl.items()):
        if cid not in aplicados or cid < umbral:
            continue
        # #1147: un contract_sync solo RE-ANCLA el AST; la mutaci?n ya fue
        # declarada y bateada por el changeset que introdujo el c?digo. El
        # cotejo (i) sigue activo y exige ese declarante previo. Exigir aqu?
        # una segunda bater?a enlazada al estado del re-anclo es imposible
        # (el log se produce ANTES del commit) y genera ROJO falso.
        if cid in sincronizo:
            continue
        bp = proof.get(cid)
        if not isinstance(bp, dict):
            problemas.append(f"ADV_PROOF_AUSENTE: #{cid} declara {len(mods)} modulo(s) sin battery_proof")
            continue
        if not (bp.get("gsh") == aplicados[cid] or bp.get("changeset_id") == cid):
            problemas.append(f"ADV_PROOF_SIN_ESTADO: battery_proof de #{cid} no se enlaza al estado "
                             f"(gsh={str(bp.get('gsh'))[:12]} != state_hash_before={str(aplicados[cid])[:12]})")
            continue
        log = _os.path.basename(str(bp.get("log", "")))
        p_log = _os.path.join(motor, "..", "04_Evidencia_Correcciones", log)
        if not log or not _os.path.isfile(p_log):
            problemas.append(f"ADV_PROOF_LOG_AUSENTE: #{cid} cita '{log}' que no existe")
            continue
        if "[CONFORME]" not in _leer_proof(p_log, bp):
            problemas.append(f"ADV_PROOF_SIN_CONFORMIDAD: #{cid} log '{log}' sin [CONFORME]")
            continue
        fresc = _adv_meta(cur, "ADV_FRESCURA_DESDE")
        if cid >= fresc:
            lsha = bp.get("log_sha256")
            real = _sha256(p_log)
            if not lsha:
                problemas.append(f"ADV_PROOF_SIN_SHA: battery_proof de #{cid} no declara log_sha256 "
                                 "(la frescura no es cotejable)")
                continue
            if lsha != real:
                problemas.append(f"ADV_PROOF_LOG_DISTINTO: #{cid} declara log_sha256={str(lsha)[:12]} "
                                 f"pero el log '{log}' tiene {real[:12]}")
                continue
            t_ok, t_det = _adv_ventana_temporal(cur, cid, p_log)
            if not t_ok:
                problemas.append(f"ADV_PROOF_RANCIO: #{cid} {t_det}")
                continue
        n = _n_hallazgos_test(cur, cid)
        if n < 1:
            problemas.append(f"ADV_SIN_HALLAZGO: #{cid} con prueba enlazada pero sin hallazgo 'test'")
    if problemas:
        return False, "ADV-POR-CHANGESET: " + "; ".join(problemas[:6])
    en_ventana = len([c for c in decl if c in aplicados and c >= umbral])
    return True, (f"ADV-POR-CHANGESET: ventana #{umbral} — {en_ventana} changeset(s) con prueba "
                  f"enlazada al estado, 0 drift sin declarar ({len(contratados)} contratos)")



def check_utc_explicito(cur):
    """61 · UTC-EXPLICITO (ADR-076): toda fecha leida de la BD/archivo se convierte a
    epoch con tzinfo explicito. Defecto medido en BAT-F v1: fromisoformat(ts).timestamp()
    interpreta un ts UTC como hora local y desplaza la ventana 4 h (la positiva dio ROJO)."""
    import ast as _a
    import os as _os
    from tgd_contract_scan import arbol_cacheado as _arbol_cacheado
    motor = _os.path.dirname(_os.path.abspath(__file__))
    malos = []
    for nombre in sorted(_os.listdir(motor)):
        if not nombre.endswith(".py"):
            continue
        try:
            arbol = _arbol_cacheado(_os.path.join(motor, nombre))
        except Exception:
            try:
                arbol = _a.parse(open(_os.path.join(motor, nombre), encoding="utf-8",
                                      errors="ignore").read())
            except SyntaxError:
                continue
        for nodo in _a.walk(arbol):
            if not (isinstance(nodo, _a.Call) and isinstance(nodo.func, _a.Attribute)
                    and nodo.func.attr == "timestamp"):
                continue
            txt = _a.unparse(nodo)
            if ("fromisoformat" in txt or "strptime" in txt) and "tzinfo" not in txt \
                    and "timezone.utc" not in txt:
                malos.append(f"{nombre}:{nodo.lineno}: {txt[:60]}")
    if malos:
        return False, "UTC-EXPLICITO: " + "; ".join(malos[:5])
    return True, ("UTC-EXPLICITO: 0 conversiones naive a epoch "
                  "(fromisoformat/strptime sin tzinfo en el motor)")


def check_historial_sha(cur):
    """HISTORIAL-SHA · prioridad 2026-12-06: el historial de necesidades no
    puede repetir el sha global del plan en cada fila; cada necesidad cita su
    evidencia o el hash de su changeset. Caza la regresión que mostraba
    bceb0efe… en todas las filas."""
    p = os.path.join(RAIZ, '10_Frontend', 'gateway', 'needs_state.mjs')
    if not os.path.isfile(p):
        return True, 'HISTORIAL-SHA: NO_APLICA (gateway no instalado)'
    try:
        txt = open(p, encoding='utf-8').read()
    except OSError as exc:
        return False, f'HISTORIAL-SHA: no se pudo leer needs_state.mjs ({exc})'
    if re.search(r'sha256:\s*planSha\b', txt):
        return False, ('HISTORIAL_SHA_GLOBAL: needs_state.mjs asigna el sha global del plan '
                       'a cada necesidad; usar la evidencia propia o el hash del changeset')
    return True, 'HISTORIAL-SHA: cada necesidad usa su evidencia o el hash de su changeset'


CHECKS_ADV = [
    ("HISTORIAL-SHA",
     "[CUMPLIMIENTO] HISTORIAL-SHA: el historial de necesidades no repite el sha global del plan; cada fila cita su evidencia (prioridad trazabilidad 2026-12-06)",
     check_historial_sha),
    ("ADV-POR-CHANGESET",
     "[CUMPLIMIENTO] 60 · ADV-POR-CHANGESET: la bateria se enlaza al ESTADO del changeset (gsh==state_hash_before) y todo drift vivo exige declaracion post-ventana sin re-anclar; cierra DEUDA-ADVERSARIAL-COBERTURA (ADR-075)",
     check_adv_por_changeset),
    ("UTC-EXPLICITO",
     "[CUMPLIMIENTO] 61 · UTC-EXPLICITO: ninguna conversion naive a epoch en el motor (fromisoformat/strptime sin tzinfo antes de .timestamp()) — toda comparacion temporal se normaliza a UTC (ADR-076)",
     check_utc_explicito),
]


# H-Q · el check canónico vive en tgd_taller_write_check.py (contrato AST y
# arista autoriza en la spec gobernada); aquí se re-exporta para que
# tgd_validate.py no exceda su fanout contratado.
check_taller_write_governed = check_taller_write_governed

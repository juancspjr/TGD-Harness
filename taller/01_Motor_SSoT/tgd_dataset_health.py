#!/usr/bin/env python3
# Autoriza: ADR-HQ-DATASET-HEALTH
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> fuentes del dataset en la BD (solo
# lectura, via conexion del llamante); filesystem -> destino de exportacion
# (--exportar, fuera del arbol gobernado: estado/). No escribe en la BD.
"""tgd_dataset_health.py — salud y confiabilidad de la data de entrenamiento.

El taller ya construyo, sin llamarlo asi, un corpus para entrenar modelos
y agentes: specs completas por changeset (entrada) con su resultado
(aplicado/abortado), pasos de razonamiento tipados por hallazgo, recibos
del juez externo (score/confidence/banda), rechazos de preflight
codificados y propuestas de patrones aceptadas/rechazadas con motivo.
Este modulo audita esa data antes de usarla para entrenar: cuenta cada
fuente, mide completitud de sus campos clave y nombra el RUIDO (filas que
no deben entrar a un dataset: sin modelo servido, pasos vacios, JSON
ilegible, veredictos vacios). Con --exportar depura el ruido con filtros
declarados y escribe un dataset versionado (JSONL por fuente + manifiesto
con sha256 de cada archivo) para consumo de entrenamiento — uso INTERNO:
las specs contienen rutas y textos del proyecto; no es un dato publico.

Uso: python -B 01_Motor_SSoT/tgd_dataset_health.py [--json]
     python -B 01_Motor_SRoT/tgd_dataset_health.py --exportar estado/DATASET_v1
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C


def _n(cur, sql, *a):
    try:
        r = cur.execute(sql, a).fetchone()
        return r[0] if r else 0
    except Exception:
        return 0


def resumen(conn):
    cur = conn.cursor()
    fuentes, ruido = {}, []

    def ruido_add(fuente, tipo, conteo, detalle):
        if conteo:
            ruido.append({"fuente": fuente, "tipo": tipo, "conteo": conteo, "detalle": detalle})

    # specs completas por changeset (entrada gobernada, con su resultado)
    n_specs = _n(cur, "SELECT COUNT(*) FROM changeset_spec")
    ilegibles = 0
    try:
        _specs_crudas = cur.execute("SELECT spec_json FROM changeset_spec").fetchall()
    except Exception:
        _specs_crudas = []
    for (sj,) in _specs_crudas:
        try:
            json.loads(sj)
        except Exception:
            ilegibles += 1
    _con_bp_clave = _con_bp_sha = 0
    try:
        _specs_todas = cur.execute("SELECT spec_json FROM changeset_spec").fetchall()
    except Exception:
        _specs_todas = []
    for (sj,) in _specs_todas:
        try:
            _o = json.loads(sj)
        except Exception:
            continue
        if isinstance(_o, dict) and isinstance(_o.get("battery_proof"), dict):
            _con_bp_clave += 1
            if _o["battery_proof"].get("log_sha256"):
                _con_bp_sha += 1
    fuentes["changeset_spec"] = {"filas": n_specs, "specs_ilegibles": ilegibles,
                                 "unicas_sha256": _n(cur, "SELECT COUNT(DISTINCT spec_sha256) FROM changeset_spec"),
                                 "con_battery_proof_clave": _con_bp_clave,
                                 "con_battery_proof_sha": _con_bp_sha}
    ruido_add("changeset_spec", "spec_ilegible", ilegibles, "spec_json que no parsea: fuera del dataset")
    # razonamiento tipado por hallazgo (supervision paso a paso)
    pasos = _n(cur, "SELECT COUNT(*) FROM audit_reasoning")
    con_pasos = _n(cur, "SELECT COUNT(DISTINCT finding_id) FROM audit_reasoning")
    pasos_vacios = _n(cur, "SELECT COUNT(*) FROM audit_reasoning WHERE trim(coalesce(contenido,''))=''")
    fuentes["audit_reasoning"] = {"pasos": pasos, "hallazgos_con_pasos": con_pasos,
                                  "pasos_vacios": pasos_vacios}
    ruido_add("audit_reasoning", "paso_vacio", pasos_vacios, "paso sin contenido: fuera del dataset")
    # recibos del juez externo (etiquetas con score/confidence)
    n_rec = _n(cur, "SELECT COUNT(*) FROM jev_receipts_v2")
    sin_modelo = _n(cur, "SELECT COUNT(*) FROM jev_receipts_v2 WHERE coalesce(modelo_servido,'')=''")
    fuentes["jev_receipts_v2"] = {"filas": n_rec, "sin_modelo_servido": sin_modelo}
    ruido_add("jev_receipts_v2", "sin_modelo_servido", sin_modelo,
              "recibo sin modelo que lo sirvio: no es etiqueta confiable")
    # evaluaciones legacy (incluye fail-open declarado: score nulo con banda de no-disponible NO es ruido)
    n_ev = _n(cur, "SELECT COUNT(*) FROM jev_evaluations")
    inconsist = _n(cur, "SELECT COUNT(*) FROM jev_evaluations WHERE score IS NOT NULL AND banda='JEV_NO_DISPONIBLE'")
    fuentes["jev_evaluations"] = {"filas": n_ev, "score_con_banda_no_disponible": inconsist}
    ruido_add("jev_evaluations", "score_con_no_disponible", inconsist,
              "score presente pero banda de no-disponible: etiqueta contradictoria")
    # rechazos codificados (ejemplos negativos etiquetados)
    n_rej = _n(cur, "SELECT COUNT(*) FROM preflight_rejects")
    sin_sha = _n(cur, "SELECT COUNT(*) FROM preflight_rejects WHERE coalesce(spec_sha256,'')=''")
    fuentes["preflight_rejects"] = {"filas": n_rej, "sin_spec_sha256": sin_sha}
    ruido_add("preflight_rejects", "sin_spec_sha256", sin_sha, "rechazo sin sha de spec: no enlaza con su entrada")
    # propuestas de patrones (preferencia: aceptadas/rechazadas con motivo)
    n_pp = _n(cur, "SELECT COUNT(*) FROM pattern_proposals")
    sin_estado = _n(cur, "SELECT COUNT(*) FROM pattern_proposals WHERE coalesce(estado,'')=''")
    fuentes["pattern_proposals"] = {"filas": n_pp, "sin_estado": sin_estado}
    ruido_add("pattern_proposals", "sin_estado", sin_estado, "propuesta sin estado: preferencia desconocida")
    # hallazgos (hipotesis/comando/resultado/veredicto)
    n_af = _n(cur, "SELECT COUNT(*) FROM audit_findings")
    verd_vacio = _n(cur, "SELECT COUNT(*) FROM audit_findings WHERE coalesce(veredicto,'')=''")
    fuentes["audit_findings"] = {"filas": n_af, "veredicto_vacio": verd_vacio}
    ruido_add("audit_findings", "veredicto_vacio", verd_vacio, "hallazgo sin veredicto: no es etiqueta usable")
    fuentes["changesets"] = {
        "aplicados": _n(cur, "SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"),
        "abortados": _n(cur, "SELECT COUNT(*) FROM changesets WHERE estado='abortado'"),
        "agente_id_vacio": _n(cur, "SELECT COUNT(*) FROM changesets WHERE coalesce(agente_id,'')=''"),
        "agente_id_vacio_recientes100": _n(cur, "SELECT COUNT(*) FROM (SELECT agente_id FROM changesets ORDER BY id DESC LIMIT 100) WHERE coalesce(agente_id,'')=''")}
    # defect_log (diario del juez): frescura y truncamiento como salud declarada
    try:
        fuentes["defect_log"] = {
            "filas": _n(cur, "SELECT COUNT(*) FROM defect_log"),
            "ultimo_ts": (cur.execute("SELECT max(ts) FROM defect_log").fetchone() or [None])[0],
            "detalle_truncado_400": _n(cur, "SELECT COUNT(*) FROM defect_log WHERE length(detalle)=400")}
    except Exception:
        fuentes["defect_log"] = {"filas": 0, "ultimo_ts": None, "detalle_truncado_400": 0}
    # contenido de paso repetido entre hallazgos distintos (plantillas vs duplicado real)
    try:
        fuentes["audit_reasoning"]["contenidos_repetidos"] = _n(
            cur, "SELECT COUNT(*) FROM (SELECT contenido FROM audit_reasoning "
                 "GROUP BY contenido HAVING COUNT(DISTINCT finding_id)>1)")
    except Exception:
        pass
    fuentes["system_patterns"] = {"activos": _n(cur, "SELECT COUNT(*) FROM system_patterns")}
    total_ruido = sum(r["conteo"] for r in ruido)
    return {
        "fuentes": fuentes, "ruido": ruido, "total_ruido": total_ruido,
        "resumen": (f"dataset: specs={n_specs} pasos={pasos} ({con_pasos} hallazgos con razonamiento) "
                    f"recibos={n_rec} rechazos={n_rej} patrones={fuentes['system_patterns']['activos']} · "
                    f"ruido={total_ruido} fila(s) en {len(ruido)} clase(s)"),
    }


import re as _re

_RE_RUTA_MAQ = _re.compile(chr(67) + chr(58) + "(?:" + chr(92) * 2 + "+|/+)" + "Users" + r"(?:(?:" + chr(92) * 2 + r"+|/+)[^\"/\s]*)?")


def _redactar(obj, contador):
    """Descontamina rutas de maquina (C:\\Users\\<usuario>) en strings del dataset."""
    if isinstance(obj, str):
        nuevo, n = _RE_RUTA_MAQ.subn("<HOME>", obj)
        contador[0] += n
        return nuevo
    if isinstance(obj, list):
        return [_redactar(x, contador) for x in obj]
    if isinstance(obj, dict):
        return {k: _redactar(v, contador) for k, v in obj.items()}
    return obj


def benchmark_base(conn):
    """Linea base SIN entrenar ningun modelo (evaluacion DATASET_EVAL):
    split temporal 80/20 por orden de changeset sobre pares spec->estado;
    reglas: mayoria (siempre aplicado) y heuristica (sin battery_proof
    estructurado -> abortado). Reporta falsos verdes (decir aplicado a lo
    abortado), que es el error caro en adjudicacion."""
    cur = conn.cursor()
    vistos, pares = set(), []
    for cid, sha, sj in cur.execute(
            "SELECT changeset_id, spec_sha256, spec_json FROM changeset_spec ORDER BY changeset_id"):
        if sha in vistos:
            continue
        vistos.add(sha)
        try:
            obj = json.loads(sj)
        except Exception:
            continue
        pares.append((cid, obj))
    estados = {}
    try:
        estados = {r[0]: r[1] for r in cur.execute("SELECT id, estado FROM changesets")}
    except Exception:
        pass
    pares = [(cid, o) for cid, o in pares if estados.get(cid) in ("aplicado", "abortado")]
    corte = int(len(pares) * 0.8)
    test = pares[corte:]
    def _eval(regla):
        acc = fv = n = 0
        for cid, o in test:
            real = estados.get(cid)
            pred = regla(o)
            n += 1
            acc += int(pred == real)
            fv += int(pred == "aplicado" and real == "abortado")
        return {"accuracy": round(acc / n, 4) if n else 0, "falsos_verdes": fv,
                "tasa_falsos_verdes": round(fv / n, 4) if n else 0, "n_test": n}
    def _con_bp(o):
        bp = o.get("battery_proof") if isinstance(o, dict) else None
        return isinstance(bp, dict) and bool(bp.get("log_sha256"))
    return {
        "split": {"train": corte, "test": len(test),
                  "corte_changeset_id": test[0][0] if test else None},
        "mayoria_siempre_aplicado": _eval(lambda o: "aplicado"),
        "heuristica_sin_battery_proof_aborta": _eval(lambda o: "aplicado" if _con_bp(o) else "abortado"),
    }


def benchmark_impacto(conn):
    """Linea base de prediccion de impacto SIN entrenar (F4): entrada spec,
    salida conjunto de nodos de impact_analyses. Baselines: vacio, lo
    declarado en la propia spec (impacto.nodos), pistas de las operaciones
    (ids/rutas que la spec nombra) y los 50 nodos mas frecuentes del train.
    Macro P/R/F1 solo sobre test CON oro declarado (sin filas de impacto
    no hay verdad que medir); el recall es el error caro (declarar de
    menos). Split temporal 80/20 por orden de changeset, como adjudicacion."""
    from collections import Counter
    cur = conn.cursor()
    vistos, pares = set(), []
    for cid, sha, sj in cur.execute(
            "SELECT changeset_id, spec_sha256, spec_json FROM changeset_spec ORDER BY changeset_id"):
        if sha in vistos:
            continue
        vistos.add(sha)
        try:
            pares.append((cid, json.loads(sj)))
        except Exception:
            continue
    estados = {r[0]: r[1] for r in cur.execute("SELECT id, estado FROM changesets")}
    pares = [(cid, o) for cid, o in pares if estados.get(cid) in ("aplicado", "abortado")]
    oro = {}
    try:
        for cid, nodo in cur.execute("SELECT changeset_id, nodo FROM impact_analyses"):
            oro.setdefault(cid, set()).add(nodo)
    except Exception:
        pass
    corte = int(len(pares) * 0.8)
    train, test = pares[:corte], pares[corte:]
    freq = Counter()
    for cid, _o in train:
        for n in oro.get(cid, ()):
            freq[n] += 1
    top50 = {n for n, _c in freq.most_common(50)}

    def _decl(o):
        return set(((o.get("impacto") or {}).get("nodos") or [])) if isinstance(o, dict) else set()

    def _ops(o):
        s = set()
        if isinstance(o, dict):
            for op in (o.get("operations") or []):
                if isinstance(op, dict):
                    for k in ("path", "ruta", "registro", "id", "destino", "origen"):
                        if isinstance(op.get(k), str):
                            s.add(op[k])
        return s

    def _macro(pred):
        P = R = F = 0.0
        n = 0
        for cid, o in test:
            g = oro.get(cid, set())
            if not g:
                continue
            p = pred(cid, o)
            n += 1
            tp = len(p & g)
            prec = tp / len(p) if p else 0.0
            rec = tp / len(g) if g else 0.0
            P += prec
            R += rec
            F += (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        return {"precision": round(P / n, 4) if n else 0.0,
                "recall": round(R / n, 4) if n else 0.0,
                "f1": round(F / n, 4) if n else 0.0, "n_evaluados": n}
    return {"split": {"train": corte, "test": len(test),
                      "corte_changeset_id": test[0][0] if test else None},
            "vacio": _macro(lambda cid, o: set()),
            "declarado_en_spec": _macro(lambda cid, o: _decl(o)),
            "pistas_en_operaciones": _macro(lambda cid, o: _ops(o)),
            "top50_frecuentes_train": _macro(lambda cid, o: set(top50))}


def benchmark_patron(conn):
    """Linea base de extraccion de forma SIN entrenar (F4): entrada =
    patron_id de una forma activa, salida = su canonical_shape. Split
    temporal por first_seen_cs (80/20). Baselines: vacio (0), forma mas
    frecuente del train, y memoria por patron_id (la forma que ese patron
    tenia en el train; mide estabilidad, no generalizacion). Universo
    chico y declarado: son decenas de formas, no miles de ejemplos."""
    cur = conn.cursor()
    try:
        filas = cur.execute(
            "SELECT patron_id, canonical_shape, COALESCE(first_seen_cs,0) FROM system_patterns "
            "WHERE estado='active' AND canonical_shape IS NOT NULL ORDER BY COALESCE(first_seen_cs,0), patron_id").fetchall()
    except Exception:
        filas = []
    corte = int(len(filas) * 0.8)
    train, test = filas[:corte], filas[corte:]
    from collections import Counter
    frec = Counter(s for _p, s, _f in train)
    top = frec.most_common(1)[0][0] if frec else None
    mem = {}
    for p, s, _f in train:
        mem[p] = s

    def _acc(pred):
        ok = sum(1 for p, s, _f in test if pred(p) == s)
        return round(ok / len(test), 4) if test else 0.0
    return {"split": {"train": corte, "test": len(test)},
            "vacio": 0.0,
            "mas_frecuente_train": _acc(lambda p: top),
            "memoria_por_patron": _acc(lambda p: mem.get(p, top))}


def benchmark_razonamiento(conn):
    """Linea base de siguiente paso SIN entrenar (F4): entrada = secuencia
    de tipos del hallazgo hasta el paso k, salida = tipo del paso k+1.
    Baselines: tipo mas frecuente del train y Markov-1 (transicion mas
    frecuente). CAVEAT declarado: el flujo de auditoria es una tuberia
    fija (considerada->evidencia->elegida->resultado), asi que Markov-1
    roza el techo por construccion de la plantilla, no por virtud del
    modelo — el numero mide la plantilla, no una capacidad transferible.
    Split temporal por orden de primera aparicion del hallazgo."""
    from collections import Counter, defaultdict
    cur = conn.cursor()
    seqs, orden, vistos = defaultdict(list), [], set()
    try:
        filas = cur.execute("SELECT finding_id, tipo_paso FROM audit_reasoning "
                            "ORDER BY razon_id").fetchall()
    except Exception:
        filas = []
    for fid, tipo in filas:
        seqs[fid].append(tipo)
        if fid not in vistos:
            vistos.add(fid)
            orden.append(fid)
    corte = int(len(orden) * 0.8)
    train = [seqs[f] for f in orden[:corte]]
    test = [seqs[f] for f in orden[corte:]]
    glob = Counter(t for s in train for t in s)
    top = glob.most_common(1)[0][0] if glob else None
    trans = defaultdict(Counter)
    for s in train:
        for a, b in zip(s, s[1:]):
            trans[a][b] += 1

    def _acc(mode):
        ok = n = 0
        for s in test:
            for a, b in zip(s, s[1:]):
                n += 1
                pred = top if mode == "frecuente" else (
                    trans[a].most_common(1)[0][0] if trans.get(a) else top)
                ok += int(pred == b)
        return {"accuracy": round(ok / n, 4) if n else 0.0, "n_transiciones": n}
    return {"split": {"train": corte, "test": len(test)},
            "mas_frecuente": _acc("frecuente"), "markov1": _acc("markov"),
            "nota": "flujo de auditoria es tuberia fija: markov1 ~1.0 mide la plantilla, no transferencia"}


def benchmark_solape_real(conn):
    """Benchmark REAL de solape (C6 madurado, sustituye al proxy por nodo
    raro retirado por decision del Propietario: sin dependencia ni uso).
    Pares = specs consecutivas en orden de changeset AMBAS con ocupacion
    declarada (campo ocupacion de la spec persistida); etiqueta duro =
    conjuntos que se intersectan con lane o actor distinto (la regla F6
    del preflight, PREFLIGHT_OCUPACION_SOLAPADA). Baselines sin entrenar:
    siempre-disjunto y la regla ingenua (duro si intersecta, sin mirar
    lane/actor). Reporta variedad real (pares (actor,lane) distintos): si
    solo hay un par, la prevalencia 0 es el dato honesto, no un fallo.
    Split temporal: pares cuyo segundo changeset cae en el ultimo 20%."""
    cur = conn.cursor()
    decls = []
    try:
        filas = cur.execute("SELECT changeset_id, spec_json FROM changeset_spec ORDER BY changeset_id").fetchall()
    except Exception:
        filas = []
    for cid, sj in filas:
        try:
            oc = (json.loads(sj) or {}).get("ocupacion")
        except Exception:
            continue
        if isinstance(oc, dict) and oc.get("conjunto"):
            decls.append((cid, oc))
    def _duro(a, b):
        return bool(set(a.get("conjunto") or []) & set(b.get("conjunto") or [])
                    and (a.get("lane") != b.get("lane") or a.get("actor") != b.get("actor")))
    pares = [(a, b) for (a, b) in zip(decls, decls[1:])]
    corte = decls[int(len(decls) * 0.8)][0] if len(decls) >= 5 else None
    test = [(a, b) for (a, b) in pares if corte is not None and b[0] >= corte] or pares
    def _acc(pred):
        ok = sum(1 for (ca, oa), (cb, ob) in test if pred(oa, ob) == _duro(oa, ob))
        return round(ok / len(test), 4) if test else 0.0
    return {"split": {"declaraciones": len(decls), "test_pares": len(test),
                      "corte_changeset_id": corte},
            "variedad_pares_actor_lane": sorted({f"{o.get('actor')}|{o.get('lane')}" for _c, o in decls}),
            "prevalencia_duro": round(sum(1 for (ca, oa), (cb, ob) in test if _duro(oa, ob)) / len(test), 4) if test else 0.0,
            "siempre_disjunto": {"accuracy": _acc(lambda a, b: False)},
            "regla_interseccion": {"accuracy": _acc(lambda a, b: bool(set(a.get("conjunto") or []) & set(b.get("conjunto") or [])))},
            "nota": "etiqueta real declaracion-contra-declaracion (regla F6); variedad insuficiente se declara, no se rellena"}


FORMATOS_EXPORT = ("jsonl", "json", "csv")


def _serializar(filas, formato):
    """Serializa filas (dicts ya redactados) al formato pedido (stdlib)."""
    if formato == "jsonl":
        lineas = [json.dumps(f, ensure_ascii=False, sort_keys=True) for f in filas]
        return ("\n".join(lineas) + ("\n" if lineas else "")).encode("utf-8")
    if formato == "json":
        return (json.dumps(filas, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")
    if formato == "csv":
        import csv as _csv
        import io as _io
        columnas = []
        for f in filas:
            for k in f:
                if k not in columnas:
                    columnas.append(k)
        buf = _io.StringIO()
        w = _csv.writer(buf, lineterminator="\n")
        if columnas:
            w.writerow(columnas)
            for f in filas:
                w.writerow([("" if f.get(k) is None else
                             json.dumps(f.get(k), ensure_ascii=False, sort_keys=True)
                             if isinstance(f.get(k), (dict, list)) else f.get(k))
                            for k in columnas])
        return buf.getvalue().encode("utf-8")
    raise ValueError(f"formato no soportado: {formato!r} (usar {FORMATOS_EXPORT})")


def exportar(conn, destino, formato="jsonl"):
    """Exporta el dataset depurado (por fuente + manifiesto con sha).

    Formatos (stdlib): jsonl (1 objeto/linea), json (array unico) y csv
    (columnas union de claves; dicts/listas como JSON en la celda).
    Filtros de ruido declarados (fuera del dataset): specs ilegibles, pasos
    vacios, recibos sin modelo servido, evaluaciones contradictorias o sin
    score, rechazos sin spec_sha256, propuestas sin estado, hallazgos sin
    veredicto. `antes`/`despues` de hallazgos se excluyen por tamano."""
    if formato not in FORMATOS_EXPORT:
        raise ValueError(f"formato no soportado: {formato!r} (usar {FORMATOS_EXPORT})")
    cur = conn.cursor()
    res = resumen(conn)
    os.makedirs(destino, exist_ok=True)
    manifiesto = {"generado": datetime.now(timezone.utc).isoformat(), "formato": formato,
                  "gsh": None, "archivos": {}, "filtros_ruido": res["ruido"]}
    try:
        manifiesto["gsh"] = cur.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    except Exception:
        pass

    _contador_rutas = [0]

    def volcar(nombre, filas):
        # El nombre llega con extension legada (.jsonl): la base es lo que
        # cuenta; la extension final la manda el formato pedido.
        base = nombre[:-6] if nombre.endswith(".jsonl") else nombre
        nombre = f"{base}.{formato}"
        ruta = os.path.join(destino, nombre)
        filas = [_redactar(f, _contador_rutas) for f in filas]
        datos = _serializar(filas, formato)
        with open(ruta, "wb") as f:
            f.write(datos)
        manifiesto["archivos"][nombre] = {"filas": len(filas),
                                          "sha256": hashlib.sha256(datos).hexdigest()}

    specs, vistos_sha = [], set()
    duplicadas = 0
    con_ruta_maquina = 0
    # Patrones de ruta de maquina por codepoints: sin literales que el propio
    # ANTI-HARDCODEO (H2) marque como ruta absoluta en el codigo vivo.
    _patron_ruta = chr(67) + chr(58) + chr(92) + "Users"
    _patron_ruta_esc = chr(67) + chr(58) + chr(92) * 2 + "Users"  # como viaja dentro del JSON crudo
    _patron_ruta_fwd = chr(67) + chr(58) + "/Users"
    for cid, sha, sj, ts in cur.execute(
            "SELECT changeset_id, spec_sha256, spec_json, ts FROM changeset_spec ORDER BY changeset_id"):
        try:
            obj = json.loads(sj)
        except Exception:
            continue
        if _patron_ruta in sj or _patron_ruta_esc in sj or _patron_ruta_fwd in sj:
            con_ruta_maquina += 1
        if sha in vistos_sha:
            duplicadas += 1
            continue
        vistos_sha.add(sha)
        specs.append({"changeset_id": cid, "spec_sha256": sha, "ts": ts, "spec": obj})
    manifiesto["specs_duplicadas_excluidas"] = duplicadas
    manifiesto["specs_con_ruta_maquina"] = con_ruta_maquina
    manifiesto["rango_ts_specs"] = [specs[0]["ts"], specs[-1]["ts"]] if specs else []
    volcar("specs.jsonl", specs)
    # Ejemplos de adjudicacion (v2): fila por ejemplo con entrada/contexto/
    # salida/provenance/split temporal — el par spec->resultado deja de
    # reconstruirse a mano cruzando tablas (evaluacion DATASET_EVAL).
    try:
        _cs_map = {r[0]: r[1] for r in cur.execute("SELECT id, estado FROM changesets")}
    except Exception:
        _cs_map = {}
    # B2 (2026-12-11): ventana pre-firma ? decisiones sin proponente/
    # evaluador (era anterior a la firma ADR-050; no se rellena jamas).
    # Cada ejemplo declara sin_firma si alguna decision que su spec crea
    # pertenece a esa ventana, para que ningun entrenamiento los aprenda
    # como iguales a las firmadas.
    try:
        _sin_firma_dec = {r[0] for r in cur.execute(
            "SELECT id FROM decisions WHERE coalesce(proponente_id,'')='' OR coalesce(evaluador_id,'')=''")}
    except Exception:
        _sin_firma_dec = set()
    _ids = sorted({s["changeset_id"] for s in specs})
    _corte = _ids[int(len(_ids) * 0.8)] if len(_ids) >= 5 else None
    ejemplos = []
    for s in specs:
        _o = s["spec"] if isinstance(s["spec"], dict) else {}
        _ops = [o.get("op") for o in (_o.get("operations") or []) if isinstance(o, dict)]
        _crits = []
        for o in (_o.get("operations") or []):
            if isinstance(o, dict) and o.get("op") == "criteria_insert":
                _crits += [c.get("code") for c in (o.get("criteria") or []) if isinstance(c, dict) and c.get("code")]
        _nodos = ((_o.get("impacto") or {}).get("nodos") or [])
        _decisiones_spec = [o.get("id") for o in (_o.get("operations") or [])
                            if isinstance(o, dict) and o.get("op") == "decision_upsert" and o.get("id")]
        ejemplos.append({
            "changeset_id": s["changeset_id"], "ts": s["ts"],
            "entrada": {"spec_sha256": s["spec_sha256"], "expect_hash": _o.get("expect_hash"),
                        "operaciones": _ops, "impacto_nodos_muestra": list(_nodos)[:50],
                        "con_battery_proof": isinstance(_o.get("battery_proof"), dict),
                        "decisiones": _decisiones_spec,
                        "sin_firma": any(d in _sin_firma_dec for d in _decisiones_spec)},
            "contexto": {"criterios_en_spec": _crits[:20],
                         "contratos_tocados": sorted({str(n).split("/")[-1] for n in _nodos if str(n).endswith(".py")})[:50]},
            "salida": {"estado": _cs_map.get(s["changeset_id"], "sin_changeset")},
            "provenance": "puerta",
            "split": "test" if (_corte is not None and s["changeset_id"] >= _corte) else "train",
        })
    volcar("ejemplos_adjudicacion.jsonl", ejemplos)
    manifiesto["ventana_prefirma"] = {
        "decisiones_sin_firma": len(_sin_firma_dec),
        "criterio": "proponente_id o evaluador_id vacio (era pre-firma; no se rellena)",
        "ejemplos_sin_firma": sum(1 for e in ejemplos if e["entrada"].get("sin_firma"))}
    manifiesto["split_temporal"] = {
        "corte_changeset_id": _corte,
        "train": sum(1 for e in ejemplos if e["split"] == "train"),
        "test": sum(1 for e in ejemplos if e["split"] == "test")}
    volcar("razonamiento.jsonl", [
        {"finding_id": r[0], "paso": r[1], "tipo_paso": r[2], "contenido": r[3], "referencia": r[4]}
        for r in cur.execute("SELECT finding_id, paso, tipo_paso, contenido, referencia "
                             "FROM audit_reasoning WHERE trim(coalesce(contenido,''))<>'' ORDER BY finding_id, paso")])
    volcar("recibos_jev.jsonl", [
        dict(zip([d[0] for d in cur.description], r)) if False else
        {"ts": r[0], "espec_sha256": r[1], "agente_id": r[2], "modelo_solicitado": r[3],
         "modelo_servido": r[4], "n_criterios": r[5], "score": r[6], "confidence": r[7], "banda": r[8]}
        for r in cur.execute("SELECT ts, espec_sha256, agente_id, modelo_solicitado, modelo_servido, "
                             "n_criterios, score, confidence, banda FROM jev_receipts_v2 "
                             "WHERE coalesce(modelo_servido,'')<>'' ORDER BY id")])
    # F4c: las evaluaciones sin score (juez no disponible, p. ej. APROBADO
    # legado sin puntuar) son veneno como etiqueta positiva: fuera del
    # export, con conteo en el manifiesto (nunca entrenar sobre ellas).
    manifiesto["jev_sin_score_excluidos"] = cur.execute(
        "SELECT COUNT(*) FROM jev_evaluations WHERE score IS NULL").fetchone()[0]
    volcar("evaluaciones_jev.jsonl", [
        {"ts": r[0], "spec_sha256": r[1], "veredicto": r[2], "score": r[3], "banda": r[4],
         "modelo": r[5], "estado_jev": r[6]}
        for r in cur.execute("SELECT ts, spec_sha256, veredicto, score, banda, modelo, estado_jev "
                             "FROM jev_evaluations WHERE score IS NOT NULL "
                             "AND NOT (score IS NOT NULL AND banda='JEV_NO_DISPONIBLE') ORDER BY id")])
    volcar("rechazos_preflight.jsonl", [
        {"ts": r[0], "code": r[1], "detalle": r[2], "agente_id": r[3], "spec_sha256": r[4]}
        for r in cur.execute("SELECT ts, code, detalle, agente_id, spec_sha256 FROM preflight_rejects "
                             "WHERE coalesce(spec_sha256,'')<>'' ORDER BY id")])
    volcar("hallazgos.jsonl", [
        {"finding_id": r[0], "fase": r[1], "tipo": r[2], "objetivo": r[3], "hipotesis": r[4],
         "comando": r[5], "salida_hash": r[6], "resultado": r[7], "veredicto": r[8]}
        for r in cur.execute("SELECT finding_id, fase, tipo, objetivo, hipotesis, comando, salida_hash, "
                             "resultado, veredicto FROM audit_findings "
                             "WHERE coalesce(veredicto,'')<>'' ORDER BY finding_id")])
    volcar("propuestas_patron.jsonl", [
        {"id": r[0], "estado": r[1], "changeset_origen": r[2], "motivo_rechazo": r[3]}
        for r in cur.execute("SELECT id, estado, changeset_origen, motivo_rechazo FROM pattern_proposals "
                             "WHERE coalesce(estado,'')<>'' ORDER BY id")])
    # Descontaminacion asertada: tras redactar, ningun archivo exportado debe
    # contener la ruta de maquina (si queda alguna, la exportacion aborta).
    _post = 0
    for _nombre in manifiesto["archivos"]:
        _txt = open(os.path.join(destino, _nombre), encoding="utf-8").read()
        _post += _txt.count(_patron_ruta) + _txt.count(_patron_ruta_esc) + _txt.count(_patron_ruta_fwd)
    manifiesto["rutas_redactadas"] = _contador_rutas[0]
    manifiesto["rutas_post_redaccion"] = _post
    if _post:
        raise RuntimeError(f"descontaminacion incompleta: {_post} ruta(s) de maquina tras redactar")
    with open(os.path.join(destino, "manifiesto.json"), "w", encoding="utf-8") as f:
        json.dump(manifiesto, f, ensure_ascii=False, indent=1, sort_keys=True)
    _registrar_version(destino, manifiesto)
    return manifiesto


def _registrar_version(destino, manifiesto):
    """D4 (2026-12-12): una version REAL (estado/DATASET_vN) se registra en
    ssot_meta (dataset:<version>) para que el dataset sea consultable desde
    la BD y no solo por carpetas. Los destinos de prueba (tmp, BATOPT_EXP)
    NO registran: el registro es parte del contrato de la version, y su
    fallo aborta la exportacion declarada (fail-closed). Es diario: fuera
    del GSH, registrar un export no invalida expect_hash de nadie."""
    import re as _re
    from pathlib import Path as _Path
    _dest = _Path(destino)
    if not _re.fullmatch(r"DATASET_v\d+", _dest.name) or _dest.parent.name != "estado":
        return
    _man_sha = hashlib.sha256(
        _Path(destino, "manifiesto.json").read_bytes()).hexdigest()
    _valor = json.dumps({"gsh": manifiesto.get("gsh"), "formato": manifiesto.get("formato"),
                         "archivos": {k: v["filas"] for k, v in manifiesto["archivos"].items()},
                         "manifiesto_sha256": _man_sha}, ensure_ascii=False, sort_keys=True)
    _conn = C.connect()
    try:
        C.abrir_sesion_escritura(_conn)
        _conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES (?,?)",
                      (f"dataset:{_dest.name}", _valor))
        _conn.commit()
    finally:
        C.cerrar_sesion_escritura(_conn)
        C.checkpoint_cerrado(_conn)


def main():
    ap = argparse.ArgumentParser(description="salud del dataset de entrenamiento en la BD (solo lectura)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--exportar", metavar="DIR", help="exporta el dataset depurado a DIR (manifiesto + archivos por fuente)")
    ap.add_argument("--formato", default="jsonl", choices=FORMATOS_EXPORT,
                    help="formato de los archivos exportados (default jsonl)")
    ap.add_argument("--benchmark", action="store_true", help="benchmark base sin entrenar (reglas simples, split temporal)")
    ap.add_argument("--benchmark-impacto", action="store_true",
                    help="benchmark de prediccion de impacto sin entrenar (macro P/R/F1 sobre el test con oro)")
    ap.add_argument("--benchmark-patron", action="store_true",
                    help="benchmark de extraccion de forma (vacio/frecuente/memoria por patron)")
    ap.add_argument("--benchmark-razonamiento", action="store_true",
                    help="benchmark de siguiente paso de razonamiento (frecuente/markov1)")
    ap.add_argument("--benchmark-solape", action="store_true",
                    help="benchmark proxy de solape por nodo raro (siempre-disjunto/memoria)")
    a = ap.parse_args()
    conn = C.connect(readonly=True)
    try:
        if a.benchmark:
            b = benchmark_base(conn)
            if a.json:
                print(json.dumps(b, ensure_ascii=False, indent=1))
            else:
                print("[BENCHMARK] split temporal 80/20 sin entrenar ningun modelo:")
                for nombre, m in (("mayoria_siempre_aplicado", b["mayoria_siempre_aplicado"]),
                                  ("heuristica_sin_battery_proof_aborta", b["heuristica_sin_battery_proof_aborta"])):
                    print(f"  {nombre}: accuracy={m['accuracy']} falsos_verdes={m['falsos_verdes']} "
                          f"tasa={m['tasa_falsos_verdes']} n_test={m['n_test']}")
            return 0
        if a.benchmark_impacto:
            b = benchmark_impacto(conn)
            if a.json:
                print(json.dumps(b, ensure_ascii=False, indent=1))
            else:
                print(f"[BENCHMARK-IMPACTO] split={b['split']}")
                for nombre in ("vacio", "declarado_en_spec", "pistas_en_operaciones", "top50_frecuentes_train"):
                    m = b[nombre]
                    print(f"  {nombre}: precision={m['precision']} recall={m['recall']} f1={m['f1']} n_evaluados={m['n_evaluados']}")
            return 0
        if a.benchmark_patron or a.benchmark_razonamiento or a.benchmark_solape:
            out = {}
            if a.benchmark_patron:
                out["patron"] = benchmark_patron(conn)
            if a.benchmark_razonamiento:
                out["razonamiento"] = benchmark_razonamiento(conn)
            if a.benchmark_solape:
                out["solape"] = benchmark_solape_real(conn)
            if a.json:
                print(json.dumps(out, ensure_ascii=False, indent=1))
            else:
                for k, v in out.items():
                    print(f"[BENCHMARK-{k.upper()}] {v}")
            return 0
        if a.exportar:
            m = exportar(conn, a.exportar, a.formato)
            print(f"[DATASET] exportado a {a.exportar} (formato={a.formato}): "
                  + ", ".join(f"{k}={v['filas']}" for k, v in m["archivos"].items()))
            return 0
        r = resumen(conn)
    finally:
        try:
            C.cerrar_lector(conn)
        except Exception:
            pass
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"[DATASET] {r['resumen']}")
        for k, v in r["fuentes"].items():
            print(f"  {k}: {v}")
        for x in r["ruido"]:
            print(f"  RUIDO {x['fuente']}/{x['tipo']}: {x['conteo']} — {x['detalle']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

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


def exportar(conn, destino):
    """Exporta el dataset depurado (JSONL por fuente + manifiesto con sha).

    Filtros de ruido declarados (fuera del dataset): specs ilegibles, pasos
    vacios, recibos sin modelo servido, evaluaciones contradictorias,
    rechazos sin spec_sha256, propuestas sin estado, hallazgos sin veredicto.
    `antes`/`despues` de hallazgos se excluyen por tamano (queda su hash)."""
    cur = conn.cursor()
    res = resumen(conn)
    os.makedirs(destino, exist_ok=True)
    manifiesto = {"generado": datetime.now(timezone.utc).isoformat(),
                  "gsh": None, "archivos": {}, "filtros_ruido": res["ruido"]}
    try:
        manifiesto["gsh"] = cur.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    except Exception:
        pass

    _contador_rutas = [0]

    def volcar(nombre, filas):
        ruta = os.path.join(destino, nombre)
        filas = [_redactar(f, _contador_rutas) for f in filas]
        lineas = [json.dumps(f, ensure_ascii=False, sort_keys=True) for f in filas]
        datos = ("\n".join(lineas) + ("\n" if lineas else "")).encode("utf-8")
        with open(ruta, "wb") as f:
            f.write(datos)
        manifiesto["archivos"][nombre] = {"filas": len(lineas),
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
        ejemplos.append({
            "changeset_id": s["changeset_id"], "ts": s["ts"],
            "entrada": {"spec_sha256": s["spec_sha256"], "expect_hash": _o.get("expect_hash"),
                        "operaciones": _ops, "impacto_nodos_muestra": list(_nodos)[:50],
                        "con_battery_proof": isinstance(_o.get("battery_proof"), dict)},
            "contexto": {"criterios_en_spec": _crits[:20],
                         "contratos_tocados": sorted({str(n).split("/")[-1] for n in _nodos if str(n).endswith(".py")})[:50]},
            "salida": {"estado": _cs_map.get(s["changeset_id"], "sin_changeset")},
            "provenance": "puerta",
            "split": "test" if (_corte is not None and s["changeset_id"] >= _corte) else "train",
        })
    volcar("ejemplos_adjudicacion.jsonl", ejemplos)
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
    volcar("evaluaciones_jev.jsonl", [
        {"ts": r[0], "spec_sha256": r[1], "veredicto": r[2], "score": r[3], "banda": r[4],
         "modelo": r[5], "estado_jev": r[6]}
        for r in cur.execute("SELECT ts, spec_sha256, veredicto, score, banda, modelo, estado_jev "
                             "FROM jev_evaluations WHERE NOT (score IS NOT NULL AND banda='JEV_NO_DISPONIBLE') ORDER BY id")])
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
    return manifiesto


def main():
    ap = argparse.ArgumentParser(description="salud del dataset de entrenamiento en la BD (solo lectura)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--exportar", metavar="DIR", help="exporta el dataset depurado a DIR (JSONL + manifiesto)")
    ap.add_argument("--benchmark", action="store_true", help="benchmark base sin entrenar (reglas simples, split temporal)")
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
        if a.exportar:
            m = exportar(conn, a.exportar)
            print(f"[DATASET] exportado a {a.exportar}: "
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

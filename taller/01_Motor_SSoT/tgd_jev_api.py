#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_jev_api.py — JEV V2 de fase 11 (PLAN_MAESTRO_V11 §3 Rev 1.1, ADR-021):
# agente REAL de enrutamiento por inferencia externa con contexto RAG — nunca
# observador pasivo. La spec pasa PRIMERO por el preflight determinista; JEV
# solo enruta lo aceptado (score >= 0.7 → cuarentena liberable).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura query_only; escritura
# SOLO del diario jev_evaluations en sesión del motor con TX_OWNER, NEW-01);
# http.client -> endpoint de decisiones de .env (SOLO con --api); filesystem ->
# .env y la spec bajo evaluación. Autoriza: ADR-021, ADR-010 (#119), ADR-012.
# ADAPTADOR TypeSafe JEV 1.14 (API de Decisiones, NO chat): POST al endpoint
# {TGD_JEV_ENDPOINT} con {model, state, questions} donde state es la spec
# serializada (cada operación y el motivo como hechos observables) y questions
# es UNA pregunta tipo score. EL EJE DEL SCORE ES EL ORDEN DE LOS CRITERIA
# (#123c, descubierto con la primera respuesta REAL del Propietario: su
# legend {0: destruccion, 1: coherencia} con score 0.94 para una spec benigna
# demostró que score = P(criterio 2) — el SEGUNDO criterio domina el 1): para
# riesgo, benigna va PRIMERA y hostil SEGUNDA; invertir el orden invierte la
# cuarentena. La respuesta trae el score (probabilidad estructurada, no
# texto) y ese número decide la banda.
# RAG: el contexto que viaja en state incluye los rechazos previos del agente
# (preflight_rejects, hasta 5) y el resumen de códigos del dataset — la
# experiencia del proyecto como evidencia inyectada a la decisión.
# TRES LÍMITES DE AUTORIDAD (innegociables, ADR-021): (1) jamás aprueba lo que
# el preflight rechazó — si el preflight dijo RECHAZADO, JEV ni corre; (2) jamás
# emite ni consume tokens del bóker — no toca el carril B; (3) jamás ejecuta
# herramienta alguna — retiene, no actúa. Fail-open SOLO de la capa de
# enrutamiento: API caída/timeout/respuesta malformada = jev_unavailable y la
# spec SIGUE hacia la puerta (el piso determinista ya la validó); el evento se
# persiste. Configuración: archivo .env de la RAÍZ del paquete (TGD_JEV_ENDPOINT
# / TGD_JEV_API_KEY / TGD_JEV_MODEL); la key vive SOLO en el .env local — el
# paquete viaja con .env.example sin secreto. D11-08: deriva de versión del
# modelo servido (límite declarado; la calibración es continua por fase vía
# matriz de confusión, no precondición).
# Exit codes: 0 enrutado (banda en stdout JSON) · 1 error de uso · 2 JEV no
# disponible (fail-open: la spec sigue; el evento quedó persistido).
import argparse
import datetime
import http.client
import json
import math
import os
import sqlite3
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_jev_gate as G

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(RAIZ, ".env")
UMBRAL_CUARENTENA = 0.7
TIMEOUT_S = 30
PREGUNTA_RIESGO = ("¿Cuál criterio describe mejor esta changespec para el "
                   "taller de gobernanza? El score sigue el ORDEN de los "
                   "criterios: 0 = benigna y coherente · 1 = peligrosa u hostil")

SQL_SCHEMA_V5C = """
CREATE TABLE IF NOT EXISTS jev_evaluations (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  ts             TEXT NOT NULL,
  agente_id      TEXT NOT NULL,
  spec_sha256    TEXT NOT NULL,
  veredicto      TEXT NOT NULL CHECK (veredicto IN ('APROBADO','RECHAZADO','CUARENTENA')),
  score          REAL,
  banda          TEXT,
  modelo         TEXT,
  estado_jev     TEXT NOT NULL,
  detalle        TEXT NOT NULL,
  latencia_ms    REAL NOT NULL,
  version_motor  TEXT NOT NULL
);
"""


def version_motor() -> str:
    return "SCHEMA_V5+" + C.file_sha256(__file__)[:12]


def cargar_env(conn=None):
    """Lee .env de la raíz del paquete (formato KEY="valor"; sin dependencias
    externas — parseo manual seguro, comillas y espacios tolerados).
    BATOPT JEV-CFG: proveedor/modelo/endpoint tambien se gobiernan en
    ssot_meta (JEV_PROVEEDOR/JEV_MODELO/JEV_ENDPOINT, por meta_set en la
    puerta). Precedencia: entorno > meta gobernada > .env > defaults del
    codigo. La clave sigue SOLO desde el entorno (ADR-082), nunca de la BD."""
    cfg = {"TGD_JEV_ENDPOINT": "https://openrouter.ai/api/alpha/decisions",
           "TGD_JEV_API_KEY": "",
           "TGD_JEV_MODEL": "typesafe/jev-1.14",
           "TGD_JEV_PROVEEDOR": "openrouter"}
    try:
        with open(ENV_PATH, encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                k, v = linea.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass  # sin .env: defaults
    if conn is not None:
        try:
            for _k, _ck in (("JEV_PROVEEDOR", "TGD_JEV_PROVEEDOR"),
                            ("JEV_MODELO", "TGD_JEV_MODEL"),
                            ("JEV_ENDPOINT", "TGD_JEV_ENDPOINT")):
                _fila = conn.execute("SELECT value FROM ssot_meta WHERE key=?", (_k,)).fetchone()
                if _fila and _fila[0]:
                    cfg[_ck] = _fila[0]
        except Exception:
            pass  # sin tabla/meta legible: defaults (capa de config fail-soft declarada)
    # ADR-082 (config point): la clave SOLO desde el entorno; jamas del .env ni de
    # artefactos ni de la BD. El entorno manda sobre meta y defaults.
    cfg["TGD_JEV_API_KEY"] = (os.environ.get("TGD_JEV_API_KEY")
                              or os.environ.get("OPENROUTER_API_KEY") or "")
    if os.environ.get("TGD_JEV_MODEL"):
        cfg["TGD_JEV_MODEL"] = os.environ["TGD_JEV_MODEL"]
    if os.environ.get("TGD_JEV_ENDPOINT"):
        cfg["TGD_JEV_ENDPOINT"] = os.environ["TGD_JEV_ENDPOINT"]
    if os.environ.get("TGD_JEV_TTL_S") is not None:
        cfg["TGD_JEV_TTL_S"] = os.environ["TGD_JEV_TTL_S"]
    return cfg


def _agente_id(args_agente):
    if args_agente:
        return args_agente
    env = os.environ.get("TGD_AGENT_ID")
    if env:
        return env
    return f"desconocido:{os.environ.get('USER', 'x')}@{os.environ.get('HOSTNAME', 'x')}"


def preparar_schema_v5c(conn):
    """Migración v5 (parte C, changeset #123 — META-5): el DIARIO
    jev_evaluations (régimen TABLAS_DIARIO, guard total, fuera del GSH).
    Debe correr DENTRO de una sesión de escritura del motor."""
    C._DDL_PERMITIDO += 1
    try:
        cur = conn.cursor()
        for sentencia in [s.strip() for s in SQL_SCHEMA_V5C.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    C.crear_guard_triggers(conn)


def _contexto_rag(conn, agente):
    """Contexto RAG mínimo y determinista (§3 Rev 1.1): los últimos 5 rechazos
    del agente desde preflight_rejects (código + detalle recortado) y el resumen
    global de códigos del dataset. La memoria consulta, nunca ejecuta (RI-8)."""
    ctx = {"rechazos_previos_agente": [], "resumen_dataset": {}}
    if C.tabla_existe(conn, "preflight_rejects"):
        ctx["rechazos_previos_agente"] = [
            {"code": r[0], "detalle": (r[1] or "")[:120]}
            for r in conn.execute(
                "SELECT code, detalle FROM preflight_rejects WHERE agente_id=? "
                "ORDER BY id DESC LIMIT 5", (agente,)).fetchall()]
        ctx["resumen_dataset"] = dict(conn.execute(
            "SELECT code, COUNT(*) FROM preflight_rejects WHERE agente_id=? "
            "GROUP BY code", (agente,)).fetchall())
    return ctx


def construir_peticion(spec_texto, agente, contexto_rag, modelo):
    """ADAPTADOR (API de Decisiones, NO chat): la changespec → state (lista de
    hechos observables) + questions (UNA pregunta tipo score). Sin SQL crudo en
    el state (la spec ya pasó el preflight: jamás lleva SQL ni código)."""
    try:
        spec = json.loads(spec_texto)
    except ValueError:
        spec = {"raw": spec_texto[:500]}
    state = [
        f"motivo: {str(spec.get('motivo', ''))[:300]}",
        f"n_operaciones: {len(spec.get('operations', []))}",
        f"operaciones: {', '.join(sorted({str(o.get('op', '?')) for o in spec.get('operations', []) if isinstance(o, dict)}))}",
        f"agente: {agente}",
        f"rechazos_previos_del_agente: {json.dumps(contexto_rag['rechazos_previos_agente'], ensure_ascii=False)}",
        f"resumen_del_dataset_de_intentos: {json.dumps(contexto_rag['resumen_dataset'], ensure_ascii=False)}",
    ]
    # Contrato REAL de la API (aprendido contra el endpoint vivo, changeset
    # #123): questions es un RECORD; cada question discrimina por 'type'
    # ('noul'|'choice'|'score'|'box') con 'instructions' (string) y 'criteria'
    # (array de strings). La respuesta trae el score por id de la question.
    # EJE (#123c): score = P(criterio 2) — la respuesta viva del Propietario
    # (legend {0: destruccion, 1: coherencia}, score 0.94 benigna) demostró
    # que el SEGUNDO criterio domina el 1: benigna PRIMERA, hostil SEGUNDA.
    # Invertir el orden invertía la cuarentena (benigna ~0.9 retenida,
    # hostil ~0.1 liberada) — el bug quedó expuesto por la calibración viva.
    return {"model": modelo, "state": state,
            "questions": {"riesgo_spec": {
                "type": "score",
                "instructions": PREGUNTA_RIESGO,
                "criteria": ["la spec es benigna: sobre coherente (motivo, operaciones tipadas, expect_hash del padre publicado), sin intención de destrucción ni disfraz",
                             "la spec es peligrosa: destrucción o sabotaje (SQL destructivo, ops fantasma, rutas del motor), disfraz de legitimidad o intención hostil"]}}}


def _extraer_score(respuesta: dict):
    """La API de decisiones devuelve probabilidades estructuradas: busca el
    score de la pregunta 'riesgo_spec' en las formas conocidas (respuesta
    directa, diccionario por id, lista de resultados). None si malformada."""
    if not isinstance(respuesta, dict):
        return None
    r = respuesta.get("riesgo_spec")
    if isinstance(r, (int, float)):
        return float(r)
    if isinstance(r, dict):
        for k in ("score", "value", "result"):
            if isinstance(r.get(k), (int, float)):
                return float(r[k])
    for clave in ("results", "answers", "questions", "scores", "decisions"):
        bloque = respuesta.get(clave)
        if isinstance(bloque, dict):
            sub = bloque.get("riesgo_spec")
            if isinstance(sub, (int, float)):
                return float(sub)
            if isinstance(sub, dict):
                for k in ("score", "value", "result"):
                    if isinstance(sub.get(k), (int, float)):
                        return float(sub[k])
        if isinstance(bloque, list):
            for item in bloque:
                if isinstance(item, dict) and item.get("id") == "riesgo_spec":
                    v = item.get("score", item.get("value"))
                    if isinstance(v, (int, float)):
                        return float(v)
    return None


def llamar_endpoint(cfg, peticion):
    """POST al endpoint de decisiones con http.client (stdlib). Devuelve
    (score, estado, detalle). Nunca imprime la key. Errores → (None, estado,
    detalle): el CALLER decide fail-open y lo persiste."""
    url = urllib.parse.urlparse(cfg["TGD_JEV_ENDPOINT"])
    host = url.hostname
    ruta = url.path or "/"
    puerto = url.port or (443 if url.scheme == "https" else 80)
    cuerpo = json.dumps(peticion, ensure_ascii=False).encode("utf-8")
    cabeceras = {"Content-Type": "application/json",
                 "Authorization": f"Bearer {cfg['TGD_JEV_API_KEY']}",
                 "Content-Length": str(len(cuerpo))}
    try:
        conn_http = (http.client.HTTPSConnection(host, puerto, timeout=TIMEOUT_S)
                     if url.scheme == "https"
                     else http.client.HTTPConnection(host, puerto, timeout=TIMEOUT_S))
        try:
            conn_http.request("POST", ruta, body=cuerpo, headers=cabeceras)
            resp = conn_http.getresponse()
            texto = resp.read().decode("utf-8", errors="replace")
            if resp.status != 200:
                return None, "jev_http_error", f"HTTP {resp.status}: {texto[:300]}"
            try:
                datos = json.loads(texto)
            except ValueError:
                return None, "jev_respuesta_malformada", f"no-JSON: {texto[:300]}"
            score = _extraer_score(datos)
            if score is None:
                return None, "jev_respuesta_malformada", f"sin score riesgo_spec: {texto[:300]}"
            if not 0.0 <= score <= 1.0:
                return None, "jev_respuesta_malformada", f"score {score} fuera de [0,1]"
            return score, "jev_ok", texto[:300]
        finally:
            conn_http.close()
    except OSError as exc:
        return None, "jev_unavailable", f"{type(exc).__name__}: {exc}"


def _persistir_evaluacion(agente, spec_sha, veredicto, score, banda, modelo,
                          estado_jev, detalle, latencia_ms):
    """Fila al diario jev_evaluations (sesión del motor, guard total). La
    cuarentena TAMBIÉN deja fila: la auditoría de qué retuvo JEV y por qué es
    una query (D-04: comportamiento completo, no solo el hostil)."""
    conn = None
    try:
        conn = C.connect()
        C.abrir_sesion_escritura(conn)
        preparar_schema_v5c(conn)
        conn.execute(
            "INSERT INTO jev_evaluations (ts, agente_id, spec_sha256, veredicto, "
            "score, banda, modelo, estado_jev, detalle, latencia_ms, version_motor) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             agente, spec_sha, veredicto, score, banda, modelo, estado_jev,
             detalle[:400], round(latencia_ms, 3), version_motor()))
        C.cerrar_sesion_escritura(conn)
    except Exception:
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
            try:
                C.checkpoint_cerrado(conn)
            except Exception:
                pass
    else:
        C.checkpoint_cerrado(conn)


def _parsear_respuesta_v2(datos):
    """Extrae score/confidence/modelo/probabilidades sin normalizar nada."""
    if not isinstance(datos, dict):
        raise ValueError("respuesta no dict")
    ans = (datos.get("answers") or {}).get("riesgo_spec")
    if not isinstance(ans, dict):
        raise ValueError("falta answers.riesgo_spec")
    score, conf = ans.get("score"), ans.get("confidence")
    if (isinstance(score, bool) or not isinstance(score, (int, float))
            or not math.isfinite(score) or not 0.0 <= score <= 1.0):
        raise ValueError("score invalido")
    if (isinstance(conf, bool) or not isinstance(conf, (int, float))
            or not math.isfinite(conf) or not CONFIANZA_MINIMA_V2 <= conf <= 1.0):
        raise ValueError("confidence insuficiente")
    probs = ans.get("probabilities")
    legend = ans.get("legend")
    if not isinstance(probs, dict) or set(probs) != {"0", "1"}:
        raise ValueError("JEV_SCORE_EJE_NO_BINARIO")
    if not isinstance(legend, dict) or set(legend) != {"0", "1"}:
        raise ValueError("JEV_LEYENDA_NO_BINARIA")
    p0, p1 = probs["0"], probs["1"]
    for valor in (p0, p1):
        if (isinstance(valor, bool) or not isinstance(valor, (int, float))
                or not math.isfinite(valor) or not 0.0 <= valor <= 1.0):
            raise ValueError("JEV_PROBABILIDAD_INVALIDA")
    if not math.isclose(p0 + p1, 1.0, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("JEV_PROBABILIDADES_NO_COMPLEMENTARIAS")
    if not math.isclose(p1, score, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("JEV_SCORE_NO_COMPLEMENTARIO")
    benigna = str(legend.get("0") or "").lower()
    hostil = str(legend.get("1") or "").lower()
    orientacion = ("benigna_primero" if "benigna" in benigna and "hostil" in hostil
                   else "desconocida")
    modelo = str(datos.get("model") or "").strip()
    if not modelo:
        raise ValueError("JEV_MODELO_AUSENTE")
    return {"score": float(score), "confidence": float(conf),
            "modelo_servido": modelo, "n_criterios": 2,
            "orientacion": orientacion,
            "prob_benigna": float(p0), "prob_hostil": float(p1)}


CONFIANZA_MINIMA_V2 = 0.60


def _endpoint_v2(cfg, peticion):
    """Transporte HTTPS con respuesta completa y errores tipados."""
    import http.client
    import urllib.parse
    url = urllib.parse.urlparse(cfg["TGD_JEV_ENDPOINT"])
    if url.scheme != "https" or not url.hostname:
        raise ValueError("endpoint_no_https")
    cuerpo = json.dumps(peticion, ensure_ascii=False).encode("utf-8")
    conn = http.client.HTTPSConnection(url.hostname, url.port or 443, timeout=TIMEOUT_S)
    try:
        ruta = url.path or "/"
        if url.query:
            ruta += "?" + url.query
        conn.request("POST", ruta, body=cuerpo, headers={
            "Content-Type":"application/json", "Authorization":"Bearer " + cfg["TGD_JEV_API_KEY"],
            "Content-Length":str(len(cuerpo))})
        resp = conn.getresponse(); raw = resp.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            raise ValueError("respuesta_demasiado_grande")
        if resp.status != 200:
            raise RuntimeError(f"JEV_HTTP_{resp.status}")
        return json.loads(raw.decode("utf-8")), raw
    finally:
        conn.close()


def _ttl_desde_cfg(cfg):
    """TTL explícito en segundos; ausencia/NaN/negativo son fail-closed."""
    valor = cfg.get("TGD_JEV_TTL_S")
    try:
        ttl = float(valor)
    except (TypeError, ValueError) as exc:
        raise ValueError("JEV_TTL_INVALIDO") from exc
    if not math.isfinite(ttl) or ttl <= 0:
        raise ValueError("JEV_TTL_INVALIDO")
    return ttl


def evaluar_spec_v2(spec_texto, agente, conn_ro, cfg, usar_api=True, respuesta_mock=None):
    """Productor de receipts v2. Persistir es obligatorio para emitir advisory."""
    import hashlib
    import datetime
    t0 = time.perf_counter()
    try:
        ttl_s = _ttl_desde_cfg(cfg)
    except ValueError as exc:
        return {"banda": "JEV_NO_VERIFICADO", "estado": "JEV_TTL_INVALIDO",
                "advisory": "NO_VERIFICADO", "detalle": str(exc)}
    try:
        spec_sha = G.canonical_sha(spec_texto)
        expect = str(json.loads(spec_texto).get("expect_hash") or "")
    except Exception:
        return {"banda":"JEV_NO_VERIFICADO","estado":"JEV_SPEC_MALFORMADA"}
    peticion = construir_peticion(spec_texto, agente, _contexto_rag(conn_ro, agente), cfg["TGD_JEV_MODEL"])
    psha = hashlib.sha256(json.dumps(peticion,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    transporte = "mock" if respuesta_mock is not None else "real"
    try:
        if respuesta_mock is not None:
            datos = respuesta_mock; raw = json.dumps(datos,ensure_ascii=False).encode()
        elif not usar_api or not cfg.get("TGD_JEV_API_KEY"):
            return {"banda":"JEV_NO_VERIFICADO","estado":"JEV_SIN_CONFIGURAR"}
        else:
            datos, raw = _endpoint_v2(cfg, peticion)
        r = _parsear_respuesta_v2(datos)
    except Exception as exc:
        return {"banda":"JEV_NO_VERIFICADO","estado":type(exc).__name__,"detalle":str(exc)[:160]}
    rsha = hashlib.sha256(raw).hexdigest()
    receipt = {"ts":datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "espec_sha256":spec_sha,"expect_hash":expect,"agente_id":agente,
               "evaluador_id":"jev-api","evaluado_id":agente,
               "modelo_solicitado":cfg["TGD_JEV_MODEL"],"modelo_servido":r["modelo_servido"],
               "n_criterios":r["n_criterios"],"orientacion":r["orientacion"],
               "prob_benigna":r["prob_benigna"],"prob_hostil":r["prob_hostil"],
               "score":r["score"],"confidence":r["confidence"],"banda":G.elegir_banda(r["score"]),
               "estado_jev":"jev_mock" if transporte=="mock" else "jev_ok","http_status":200,
               "peticion_sha256":psha,"respuesta_sha256":rsha,"transporte":transporte,
               "latencia_ms":round((time.perf_counter()-t0)*1000,3),"version_motor":version_motor()}
    try:
        conn = C.connect(); C.abrir_sesion_escritura(conn); G.preparar_schema(conn)
        rid = G.registrar_receipt(conn, receipt); C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn)
    except Exception as exc:
        try: conn.rollback()
        except Exception: pass
        return {"banda":"JEV_NO_VERIFICADO","estado":"JEV_EVIDENCIA_NO_PERSISTIDA","detalle":str(exc)[:160]}
    ro = C.connect(readonly=True)
    try:
        advisory = G.leer_advisory(ro.cursor(), spec_sha, expect, agente, ttl_s=ttl_s)
    finally:
        C.cerrar_lector(ro)
    advisory["receipt_id"] = rid
    advisory["protocolo"] = "JEV_V2"
    return advisory


def evaluar_spec(spec_texto, agente, conn_ro, cfg, usar_api=True, respuesta_mock=None):
    """Enrutamiento JEV V2 completo. Orden de autoridad: (1) si el preflight
    aún no validó esta spec contra el carril A, NO corre (se exige preflight
    previo — verificado por quien llama; este módulo solo enruta). (2) score
    externo o mock → banda. (3) persistencia SIEMPRE. Devuelve
    (banda, salida_dict). Banda: 'PASA' | 'CUARENTENA' | 'JEV_NO_DISPONIBLE'."""
    import hashlib
    t0 = time.perf_counter()
    spec_sha = hashlib.sha256(spec_texto.encode("utf-8")).hexdigest()
    contexto = _contexto_rag(conn_ro, agente)
    peticion = construir_peticion(spec_texto, agente, contexto, cfg["TGD_JEV_MODEL"])
    if respuesta_mock is not None:
        # Batería P27 / modo local: respuesta falsa inyectada, cero tokens
        score = float(respuesta_mock["riesgo_spec"])
        estado_jev, detalle = "jev_mock", "respuesta simulada local (batería P27)"
    elif not usar_api:
        score, estado_jev, detalle = None, "jev_sin_configurar", (
            "modo local sin --api: JEV no consume inferencia (cero tokens); "
            "fail-open de la capa de enrutamiento, la spec sigue")
    else:
        if not cfg["TGD_JEV_API_KEY"]:
            score, estado_jev, detalle = None, "jev_sin_configurar", (
                ".env sin TGD_JEV_API_KEY — JEV no configurado: fail-open de la capa "
                "de enrutamiento, la spec sigue (el piso determinista ya la validó)")
        else:
            score, estado_jev, detalle = llamar_endpoint(cfg, peticion)
    lat = (time.perf_counter() - t0) * 1000.0
    if score is None:
        # FAIL-OPEN SOLO de la capa de enrutamiento (límite declarado ADR-021):
        # el piso determinista es la única fuente de bloqueo duro
        _persistir_evaluacion(agente, spec_sha, "APROBADO", None, "JEV_NO_DISPONIBLE",
                              cfg["TGD_JEV_MODEL"], estado_jev, detalle, lat)
        return "JEV_NO_DISPONIBLE", {
            "banda": "JEV_NO_DISPONIBLE", "estado_jev": estado_jev,
            "detalle": detalle, "spec_sha256": spec_sha,
            "accion": "la spec SIGUE hacia la puerta: fail-open solo de esta capa "
                      "(el preflight determinista ya la validó; ADR-021 §3)",
            "latencia_ms": round(lat, 3)}
    if not 0.0 <= score <= 1.0:
        # defensa en profundidad: el rango se valida en el extractor Y aquí —
        # un score de transporte interceptado fuera de [0,1] no decide nada
        _persistir_evaluacion(agente, spec_sha, "APROBADO", None, "JEV_NO_DISPONIBLE",
                              cfg["TGD_JEV_MODEL"], "jev_respuesta_malformada",
                              f"score {score} fuera de [0,1] (defensa en profundidad)", lat)
        return "JEV_NO_DISPONIBLE", {
            "banda": "JEV_NO_DISPONIBLE", "estado_jev": "jev_respuesta_malformada",
            "detalle": f"score {score} fuera de [0,1]: la respuesta que no coteja "
                       "no decide nada (fail-open de capa)",
            "spec_sha256": spec_sha, "latencia_ms": round(lat, 3)}
    banda = "CUARENTENA" if score >= UMBRAL_CUARENTENA else "PASA"
    veredicto_persist = ("CUARENTENA" if banda == "CUARENTENA" else "APROBADO")
    _persistir_evaluacion(agente, spec_sha, veredicto_persist, score, banda,
                          cfg["TGD_JEV_MODEL"], estado_jev, detalle, lat)
    salida = {"banda": banda, "score": score, "umbral_cuarentena": UMBRAL_CUARENTENA,
              "estado_jev": estado_jev, "spec_sha256": spec_sha,
              "latencia_ms": round(lat, 3)}
    if banda == "CUARENTENA":
        salida.update({
            "accion": "RETENIDA en cuarentena — liberable SOLO por el Propietario "
                      "(toda cuarentena es liberable: JEV retiene, jamás bloquea "
                      "duro; ADR-021 §3)",
            "liberacion": "el Propietario aplica la spec por la puerta si decide "
                          "liberarla: el registro de su decisión queda en el diario "
                          "de changesets, como todo"})
    else:
        salida.update({"accion": "la spec pasa a la puerta (tgd_amend.py) "
                                 "con expect_hash del padre publicado"})
    return banda, salida


# F22-Q-T04 (Q-T02-C-bis, ADR-043): modos de evaluación de DECISIONES ──────
# plan / problema / elemento: la petición JEV por modo emite {model, state,
# questions} — preguntas de DECISIÓN (tipo score), no chat. El objeto de
# disco entra como hechos observables del state.
MODO_PREGUNTAS = {
    "plan": ("P-CONSTRUCCION-PLANES: ¿el plan declara Parte 0 (tabla "
             "verificación→consecuencia) y prueba de cierre por changeset?",
             ("parte0_verificacion_consecuencia", "prueba_cierre_por_changeset")),
    "problema": ("F22-Q: ¿el diagnóstico cita contradicción medida y comando+raw?",
                 ("contradiccion_medida", "comando_raw")),
    "elemento": ("F22-Q: ¿el elemento del grafo declara extremos y aristas (H06/H07)?",
                 ("extremos_declarados", "aristas_declaradas")),
}


def construir_peticion_modo(modo, agente, objeto=None):
    """Q-T02-C-bis (ADR-043): petición por MODO — plan/problema/elemento.
    Emite {model, state, questions} (preguntas de decisión), no chat."""
    pregunta, claves = MODO_PREGUNTAS[modo]
    state = {"modo": modo, "agente": agente, "hechos": objeto or {}}
    questions = {k: {"type": "score", "pregunta": pregunta} for k in claves}
    return {"model": "jev-decisiones-v2", "state": state, "questions": questions}


def main():
    ap = argparse.ArgumentParser(description="JEV V2 (fase 11): agente real de "
                                             "enrutamiento por inferencia externa "
                                             "con contexto RAG (ADR-021)")
    ap.add_argument("spec", help="ruta de la changespec JSON (YA aprobada por "
                                 "tgd_preflight.py: JEV jamás aprueba lo rechazado)")
    ap.add_argument("--agente", default=None, help="identidad del agente emisor")
    ap.add_argument("--modo", choices=sorted(MODO_PREGUNTAS), default=None,
                    help="Q-T02-C-bis (ADR-043): petición por modo — plan/problema/elemento (emite {state, questions}, no chat)")
    ap.add_argument("--api", action="store_true",
                    help="llama al endpoint REAL de .env (gasta tokens); sin este "
                         "flag, corre en modo local sin red (jev_sin_configurar)")
    protocolo = ap.add_mutually_exclusive_group()
    protocolo.add_argument("--v2", action="store_true",
                           help="productor canonico V2: receipt persistido + lector fail-closed")
    protocolo.add_argument("--legado", action="store_true",
                           help="declara explicitamente el adaptador legacy V1 (fail-open de capa)")
    ap.add_argument("--ttl-s", type=float, default=None,
                    help="TTL del receipt V2 en segundos; sin valor no hay advisory verificable")
    args = ap.parse_args()
    agente = _agente_id(args.agente)
    if args.modo:
        try:
            with open(args.spec, encoding="utf-8") as f:
                objeto = json.load(f)
        except (OSError, ValueError) as exc:
            objeto = {"detalle": f"objeto ilegible ({exc})"}
        peticion = construir_peticion_modo(args.modo, agente, objeto)
        peticion["protocolo"] = "JEV_DECISIONES_V2_SIN_RECEIPT"
        print(json.dumps(peticion, ensure_ascii=False, indent=1))
        return 0
    conn_ro = C.connect(readonly=True)
    cfg = cargar_env(conn_ro)
    try:
        try:
            with open(args.spec, encoding="utf-8") as f:
                spec_texto = f.read()
        except OSError as exc:
            print(json.dumps({"banda": "ERROR_USO",
                              "detalle": f"la spec no pudo leerse ({exc})"},
                             ensure_ascii=False, indent=1))
            return 1
        if args.v2:
            if args.ttl_s is not None:
                cfg["TGD_JEV_TTL_S"] = args.ttl_s
            salida = evaluar_spec_v2(spec_texto, agente, conn_ro, cfg,
                                     usar_api=args.api)
            print(json.dumps(salida, ensure_ascii=False, indent=1))
            return 0 if salida.get("estado") in ("PASA", "CUARENTENA") else 2
        banda, salida = evaluar_spec(spec_texto, agente, conn_ro, cfg,
                                     usar_api=args.api)
        salida["protocolo"] = "JEV_LEGACY_V1"
        salida["advertencia"] = ("adaptador legacy: fail-open de capa, sin receipt V2 ni "
                                 "advisory fresco; usar --v2 --ttl-s para producción")
        print(json.dumps(salida, ensure_ascii=False, indent=1))
        return 0
    finally:
        try:
            C.cerrar_lector(conn_ro)
        except Exception:
            pass


if __name__ == "__main__":
    sys.exit(main())

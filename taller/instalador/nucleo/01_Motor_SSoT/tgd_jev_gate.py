#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura/escritura dentro de sesión motor).
"""JEV gate advisory: receipt canónico, lector puro y política sin red.

Fase 1: advisory. Nunca resucita una spec rechazada por preflight y nunca
llama al endpoint. Un receipt elegible debe ser real, fresco, canónico y estar
persistido; mock/análogo/no-disponible no autorizan producción.
"""
import datetime
import hashlib
import json
import math
import re

import tgd_common as C

HEX64 = re.compile(r"^[0-9a-f]{64}$")
UMBRAL_CUARENTENA = 0.70
CONFIANZA_MINIMA = 0.60

DDL = """
CREATE TABLE IF NOT EXISTS jev_receipts_v2 (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL,
  espec_sha256 TEXT NOT NULL,
  expect_hash TEXT NOT NULL,
  agente_id TEXT NOT NULL,
  evaluador_id TEXT NOT NULL,
  evaluado_id TEXT NOT NULL,
  modelo_solicitado TEXT NOT NULL,
  modelo_servido TEXT NOT NULL,
  n_criterios INTEGER NOT NULL,
  orientacion TEXT NOT NULL,
  prob_benigna REAL,
  prob_hostil REAL,
  score REAL NOT NULL,
  confidence REAL NOT NULL,
  banda TEXT NOT NULL,
  estado_jev TEXT NOT NULL,
  http_status INTEGER,
  peticion_sha256 TEXT NOT NULL,
  respuesta_sha256 TEXT NOT NULL,
  transporte TEXT NOT NULL,
  latencia_ms REAL NOT NULL,
  version_motor TEXT NOT NULL
);
"""


def canonical_sha(spec_texto):
    """SHA del JSON canónico compartido por preflight/amend/JEV."""
    obj = json.loads(spec_texto) if isinstance(spec_texto, str) else spec_texto
    canon = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def preparar_schema(conn):
    C._DDL_PERMITIDO += 1
    try:
        conn.execute(DDL)
        columnas = {r[1] for r in conn.execute("PRAGMA table_info(jev_receipts_v2)")}
        # Migración aditiva: receipts históricos sin probabilidades quedan NULL
        # y el lector los rechaza; no se inventa complementariedad retrospectiva.
        for nombre in ("prob_benigna", "prob_hostil"):
            if nombre not in columnas:
                conn.execute(f"ALTER TABLE jev_receipts_v2 ADD COLUMN {nombre} REAL")
    finally:
        C._DDL_PERMITIDO -= 1


def registrar_receipt(conn, receipt):
    """Persiste un receipt completo; devuelve su id o propaga el error."""
    preparar_schema(conn)
    cur = conn.execute(
        "INSERT INTO jev_receipts_v2 (ts,espec_sha256,expect_hash,agente_id,evaluador_id,"
        "evaluado_id,modelo_solicitado,modelo_servido,n_criterios,orientacion,"
        "prob_benigna,prob_hostil,score,confidence,banda,estado_jev,http_status,"
        "peticion_sha256,respuesta_sha256,transporte,latencia_ms,version_motor) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (receipt["ts"], receipt["espec_sha256"], receipt["expect_hash"],
         receipt["agente_id"], receipt["evaluador_id"], receipt["evaluado_id"],
         receipt["modelo_solicitado"], receipt["modelo_servido"],
         receipt["n_criterios"], receipt["orientacion"],
         receipt.get("prob_benigna"), receipt.get("prob_hostil"), receipt["score"],
         receipt["confidence"], receipt["banda"], receipt["estado_jev"],
         receipt.get("http_status"), receipt["peticion_sha256"],
         receipt["respuesta_sha256"], receipt["transporte"],
         receipt["latencia_ms"], receipt["version_motor"]))
    return cur.lastrowid


def _numero(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _ttl_valido(v):
    return _numero(v) and v > 0


def _modelo_compatible(solicitado, servido):
    solicitado = str(solicitado or "").strip()
    servido = str(servido or "").strip()
    return bool(solicitado and servido) and (
        servido == solicitado or servido.startswith(solicitado + "-"))


def _momento_utc(v):
    if isinstance(v, datetime.datetime):
        d = v
    elif isinstance(v, str):
        d = datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))
    else:
        raise ValueError("momento invalido")
    if d.tzinfo is None:
        raise ValueError("momento sin zona horaria")
    return d.astimezone(datetime.timezone.utc)


def _complementario(r):
    p0, p1, score = r.get("prob_benigna"), r.get("prob_hostil"), r.get("score")
    return (_numero(p0) and _numero(p1) and _numero(score)
            and 0.0 <= p0 <= 1.0 and 0.0 <= p1 <= 1.0
            and math.isclose(p0 + p1, 1.0, rel_tol=1e-9, abs_tol=1e-9)
            and math.isclose(p1, score, rel_tol=1e-9, abs_tol=1e-9))


def elegir_banda(score):
    if not _numero(score) or not 0.0 <= score <= 1.0:
        raise ValueError("score invalido")
    return "CUARENTENA" if score >= UMBRAL_CUARENTENA else "PASA"


def leer_advisory(cur, espec_sha256, expect_hash, agente_id, ttl_s=None, ahora=None):
    """Lee el ?ltimo receipt compatible; no hace red ni escribe.

    TTL es obligatorio y debe venir de la configuraci?n/caller. Un receipt sin
    frescura, HTTP 200, modelo compatible o probabilidades complementarias no
    autoriza producci?n. La ausencia tampoco se convierte en PASA.
    """
    fila = cur.execute(
        "SELECT * FROM jev_receipts_v2 WHERE espec_sha256=? AND expect_hash=? "
        "AND agente_id=? ORDER BY id DESC LIMIT 1", (espec_sha256, expect_hash, agente_id)).fetchone()
    if fila is None:
        return {"estado": "JEV_AUSENTE", "advisory": "NO_VERIFICADO"}
    nombres = [d[0] for d in cur.description]
    r = dict(zip(nombres, fila))
    checks = {
        "transporte_real": r.get("transporte") == "real",
        "estado_ok": r.get("estado_jev") == "jev_ok",
        "score": _numero(r.get("score")) and 0.0 <= r["score"] <= 1.0,
        "confidence": _numero(r.get("confidence")) and CONFIANZA_MINIMA <= r["confidence"] <= 1.0,
        "dos_criterios": r.get("n_criterios") == 2,
        "benigna_primero": r.get("orientacion") == "benigna_primero",
        "evaluador_distinto": bool(r.get("evaluador_id")) and bool(r.get("evaluado_id"))
                              and r["evaluador_id"] != r["evaluado_id"],
        "hashes": bool(HEX64.fullmatch(r.get("peticion_sha256") or ""))
                  and bool(HEX64.fullmatch(r.get("respuesta_sha256") or "")),
        "modelo": _modelo_compatible(r.get("modelo_solicitado"), r.get("modelo_servido")),
        "http_status": isinstance(r.get("http_status"), int)
                       and not isinstance(r.get("http_status"), bool)
                       and r["http_status"] == 200,
        "ttl": _ttl_valido(ttl_s),
        "complementariedad": _complementario(r),
        "latencia": _numero(r.get("latencia_ms")) and r["latencia_ms"] >= 0,
    }
    edad_s = None
    try:
        ts = _momento_utc(r.get("ts"))
        ahora_utc = _momento_utc(ahora) if ahora is not None else datetime.datetime.now(datetime.timezone.utc)
        edad_s = (ahora_utc - ts).total_seconds()
        checks["frescura"] = _ttl_valido(ttl_s) and 0 <= edad_s <= ttl_s
    except (TypeError, ValueError):
        checks["frescura"] = False
    if not all(checks.values()):
        return {"estado": "JEV_RECEIPT_INVALIDO", "advisory": "NO_VERIFICADO",
                "checks": checks, "receipt_id": r.get("id"), "edad_s": edad_s}
    banda = elegir_banda(r["score"])
    if r.get("banda") != banda:
        return {"estado": "JEV_RECEIPT_INVALIDO", "advisory": "NO_VERIFICADO",
                "checks": {**checks, "banda_coherente": False}, "receipt_id": r.get("id")}
    return {"estado": banda, "advisory": banda, "score": r["score"],
            "confidence": r["confidence"], "modelo_servido": r["modelo_servido"],
            "receipt_id": r.get("id"), "edad_s": edad_s, "ttl_s": ttl_s}

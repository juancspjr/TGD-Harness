#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (ro; lo abre el llamador) y
# tgd_jev_api -> endpoint externo (solo si TGD_JEV_AUTO y hay clave).
"""JEV automático en la puerta (H-JEV-AUTO).

El amend no debe depender de que el agente recuerde ejecutar tgd_jev_api:
si no hay advisory fresco y el proceso tiene clave, evalúa la spec antes de
aplicar. Fail-open de capa: sin clave o con el endpoint caído devuelve
JEV_AUSENTE/NO_VERIFICADO y la spec sigue (P27.6). La puerta ya rechazó lo
que el preflight rechazó: JEV jamás resucita un rechazo.
"""
import json
import os

import tgd_jev_gate as _jg


def advisory_jev(conn, espec_sha256, expect_hash, agente_id, ttl_s=None):
    """Lector puro del advisory (sin red, sin fan-out en el amend)."""
    if ttl_s is None:
        ttl_s = os.environ.get("TGD_JEV_TTL_S")
    if isinstance(ttl_s, str):
        try:
            ttl_s = float(ttl_s)
        except ValueError:
            ttl_s = None
    try:
        return _jg.leer_advisory(conn.cursor(), espec_sha256, expect_hash, agente_id,
                                 ttl_s=ttl_s)
    except Exception as exc:
        return {"estado": "JEV_NO_VERIFICADO", "advisory": "NO_VERIFICADO",
                "error": str(exc)[:160]}


def auto_advisory(conn, spec_texto, espec_sha256, expect_hash, agente_id, ttl_s=None):
    """Advisory automático: lee; si no hay, evalúa con la clave del proceso.

    TGD_JEV_AUTO=0 lo desactiva (batería). TGD_JEV_MOCK=<json> permite la
    prueba determinista sin red; el mock se marca transporte='mock' y no
    sustituye la política de bandas.
    """
    actual = advisory_jev(conn, espec_sha256, expect_hash, agente_id, ttl_s)
    if actual.get("estado") not in ("JEV_AUSENTE", "JEV_NO_VERIFICADO"):
        return actual
    if os.environ.get("TGD_JEV_AUTO", "1") == "0" or not spec_texto:
        return actual
    if not os.environ.get("OPENROUTER_API_KEY"):
        return {**actual, "auto": "sin_clave"}
    try:
        import tgd_jev_api as _api
        cfg = _api.cargar_env(conn)
        if ttl_s is None:
            ttl_s = os.environ.get("TGD_JEV_TTL_S")
        if ttl_s is not None:
            try:
                cfg["TGD_JEV_TTL_S"] = float(ttl_s)
            except (TypeError, ValueError):
                pass
        mock = os.environ.get("TGD_JEV_MOCK")
        respuesta = json.loads(mock) if mock else None
        salida = _api.evaluar_spec_v2(spec_texto, agente_id, conn, cfg,
                                      usar_api=True, respuesta_mock=respuesta)
        salida["auto"] = "si"
        return salida
    except Exception as exc:
        return {**actual, "auto": "fallo", "detalle": str(exc)[:160]}

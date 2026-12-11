#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Autoriza: PDR-011 (impacto), ADR-007 (contexto), ADR-023 (cobertura)
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO lectura); no escribe.
"""tgd_instrument_check.py — checks forward de la instrumentación 125.

Verifican, desde un changeset umbral, que:
  CONTEXT: todo changeset aplicado tiene sesión AMEND-<id>;
  IMPACT: toda spec APLICADA con impacto declarado tiene filas en impact_analyses;
  COBERTURA: todo changeset tiene spec persistida y todo contract_sync trae battery_proof.
No son checks del gate (no cambian el denominador 62); son instrumentos para
ejecutar los criterios en los ciclos 129-132 con prueba real.
"""
import json

_ILEGIBLE = object()


def _precargar(conn, desde):
    """F22-Q-V62 (1.2): una pasada — ids aplicados, sets de sesiones/impactos y
    specs parseadas una sola vez, compartidos por los tres checks. Antes eran
    ~3.000 queries puntuales y doble json.loads por spec (medido: 2.278
    executes en IMPACT-EVIDENCE). Las ramas de error se preservan exactas:
    ilegible se marca con centinela (impacto la salta, cobertura la cuenta)."""
    cids = [r[0] for r in conn.execute(
        "SELECT id FROM changesets WHERE estado='aplicado' AND id>=? ORDER BY id",
        (desde,))]
    sesiones = {r[0] for r in conn.execute("SELECT session_id FROM audit_sessions")}
    impactos = {r[0] for r in conn.execute("SELECT changeset_id FROM impact_analyses")}
    specs = {}
    for cid, sj in conn.execute(
            "SELECT changeset_id, spec_json FROM changeset_spec "
            "WHERE changeset_id>=?", (desde,)):
        try:
            specs[cid] = (True, json.loads(sj))
        except (TypeError, ValueError):
            specs[cid] = (True, _ILEGIBLE)
    return cids, sesiones, impactos, specs


def check_contexto(conn, desde=1053, _shared=None):
    faltan = []
    if _shared is None:
        _shared = _precargar(conn, desde)
    cids, sesiones, _imp, _specs = _shared
    for cid in cids:
        if f"AMEND-{cid}" not in sesiones:
            faltan.append(cid)
    return faltan


def check_impacto(conn, desde=1053, _shared=None):
    faltan = []
    if _shared is None:
        _shared = _precargar(conn, desde)
    cids, _ses, impactos, specs = _shared
    for cid in cids:
        entrada = specs.get(cid)
        if entrada is None or entrada[1] is _ILEGIBLE:
            continue
        imp = (entrada[1].get("impacto") or {})
        nodos = (len(imp.get("nodos") or []) + len(imp.get("no_visibles") or [])
                 + len(imp.get("nodos_transitivos") or []))
        if nodos and cid not in impactos:
            faltan.append(cid)
    return faltan


def check_cobertura(conn, desde=1053, _shared=None):
    faltan = []
    if _shared is None:
        _shared = _precargar(conn, desde)
    cids, _ses, _imp, specs = _shared
    for cid in cids:
        entrada = specs.get(cid)
        if entrada is None:
            faltan.append((cid, "sin_spec"))
            continue
        if entrada[1] is _ILEGIBLE:
            faltan.append((cid, "spec_ilegible"))
            continue
        d = entrada[1]
        if d.get("contract_sync") and not d.get("battery_proof"):
            faltan.append((cid, "sin_battery"))
    return faltan


def check_impact_evidence(cur):
    """IMPACT-EVIDENCE: contexto, impacto y cobertura sin gaps (gate)."""
    conn = getattr(cur, "connection", cur)
    shared = _precargar(conn, 1053)
    problemas = []
    for nombre, fn in (("contexto", check_contexto), ("impacto", check_impacto),
                       ("cobertura", check_cobertura)):
        faltan = fn(conn, _shared=shared)
        if faltan:
            problemas.append(f"{nombre}: {len(faltan)} gap(s) ({faltan[:3]})")
    if problemas:
        return False, "; ".join(problemas[:2])
    return True, "IMPACT-EVIDENCE: contexto, impacto y cobertura sin gaps"

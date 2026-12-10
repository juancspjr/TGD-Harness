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


def check_contexto(conn, desde=1053):
    faltan = []
    for (cid,) in conn.execute(
            "SELECT id FROM changesets WHERE estado='aplicado' AND id>=?", (desde,)):
        if not conn.execute("SELECT 1 FROM audit_sessions WHERE session_id=?",
                            (f"AMEND-{cid}",)).fetchone():
            faltan.append(cid)
    return faltan


def check_impacto(conn, desde=1053):
    faltan = []
    for cid, sj in conn.execute(
            "SELECT s.changeset_id, s.spec_json FROM changeset_spec s "
            "JOIN changesets c ON c.id=s.changeset_id "
            "WHERE c.estado='aplicado' AND s.changeset_id>=? ORDER BY s.changeset_id",
            (desde,)):
        try:
            imp = (json.loads(sj).get("impacto") or {})
        except (TypeError, ValueError):
            continue
        nodos = (len(imp.get("nodos") or []) + len(imp.get("no_visibles") or [])
                 + len(imp.get("nodos_transitivos") or []))
        if nodos and not conn.execute(
                "SELECT 1 FROM impact_analyses WHERE changeset_id=?", (cid,)).fetchone():
            faltan.append(cid)
    return faltan


def check_cobertura(conn, desde=1053):
    faltan = []
    for (cid,) in conn.execute(
            "SELECT id FROM changesets WHERE estado='aplicado' AND id>=?", (desde,)):
        r = conn.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=?",
                         (cid,)).fetchone()
        if not r:
            faltan.append((cid, "sin_spec"))
            continue
        try:
            d = json.loads(r[0])
        except (TypeError, ValueError):
            faltan.append((cid, "spec_ilegible"))
            continue
        if d.get("contract_sync") and not d.get("battery_proof"):
            faltan.append((cid, "sin_battery"))
    return faltan

def check_impact_evidence(cur):
    """IMPACT-EVIDENCE: contexto, impacto y cobertura sin gaps (gate)."""
    conn = getattr(cur, "connection", cur)
    problemas = []
    for nombre, fn in (("contexto", check_contexto), ("impacto", check_impacto),
                       ("cobertura", check_cobertura)):
        faltan = fn(conn)
        if faltan:
            problemas.append(f"{nombre}: {len(faltan)} gap(s) ({faltan[:3]})")
    if problemas:
        return False, "; ".join(problemas[:2])
    return True, "IMPACT-EVIDENCE: contexto, impacto y cobertura sin gaps"

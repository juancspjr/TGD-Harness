#!/usr/bin/env python3
# Autoriza: ADR-133, ADR-134
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> cursor del validador (solo SELECT);
# filesystem -> estado/MAPA_AB_<n>.json (lectura del panel vigente).
"""tgd_panel_check.py — 62 · PANEL-SSOT: el panel vigente se coteja con la DB.

El panel deja de ser una herramienta externa: el validador lee el último
MAPA_AB_<n>.json del workspace y exige que su GSH sea el vivo y que sus cifras
(criterios, capacidades, deudas, contratos) coincidan con la DB. Una copia sin
estado/ declara NO_APLICA (no es un ROJO falso); un mapa con GSH anterior es
PANEL_STALE; una cifra alterada es PANEL_DESVIADO. No escribe nada.
"""
import json
import re
from pathlib import Path

import tgd_capability_registry as REG


def _ultimo(estado):
    maps = []
    for p in estado.glob("MAPA_AB_*.json"):
        m = re.search(r"MAPA_AB_(\d+)\.json$", p.name)
        if m:
            maps.append((int(m.group(1)), p))
    return max(maps)[1] if maps else None


def check_62(cur):
    """62 · PANEL-SSOT: mapa vigente == SSoT vivo (o NO_APLICA en copia)."""
    taller = Path(__file__).resolve().parents[1]
    estado = taller.parent / "estado"
    if not estado.is_dir():
        return True, "62 · PANEL-SSOT: NO_APLICA (sin estado/; copia desechable)"
    p = _ultimo(estado)
    if p is None:
        return True, "62 · PANEL-SSOT: NO_APLICA (sin MAPA_AB_*.json)"
    try:
        m = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return False, f"62 · PANEL-SSOT: mapa ilegible {p.name}: {exc}"
    gsh = cur.execute(
        "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    if m.get("gsh") != gsh:
        return False, (f"62 · PANEL-SSOT: PANEL_STALE {p.name}: "
                       f"{str(m.get('gsh'))[:12]} != {gsh[:12]}")
    panel = m.get("panel")
    if not isinstance(panel, dict):
        return False, f"62 · PANEL-SSOT: PANEL_MALFORMADO {p.name} sin panel"
    eje = cur.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL AND contraejemplo_estado='EJECUTADO'").fetchone()[0]
    tot = cur.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL").fetchone()[0]
    caps, comp = cur.execute("SELECT COUNT(*), SUM(estado='COMPLETA') FROM capabilities").fetchone()
    nn = cur.execute(
        "SELECT COUNT(*) FROM capabilities c WHERE EXISTS ("
        "  SELECT 1 FROM capability_criteria cc WHERE cc.capability_id=c.id) AND NOT EXISTS ("
        "  SELECT 1 FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code "
        "  WHERE cc.capability_id=c.id AND NOT " + REG.COBERTURA + ")"
    ).fetchone()[0]
    debt = cur.execute("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'").fetchone()[0]
    contr = cur.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
    fallas = []
    if panel.get("criterios") != f"{eje}/{tot} EJECUTADO":
        fallas.append(f"criterios={panel.get('criterios')!r} != {eje}/{tot}")
    # #648: la capacidad se acredita por N/N, no por la declaración de estado.
    if not str(panel.get("capacidades", "")).startswith(f"piso {nn}/{caps}"):
        fallas.append(f"capacidades={str(panel.get('capacidades'))[:24]!r} != piso {nn}/{caps} (N/N)")
    if not str(panel.get("deudas", "")).startswith(f"{debt} abiertas"):
        fallas.append(f"deudas={str(panel.get('deudas'))[:20]!r} != {debt} abiertas")
    if panel.get("contratos") != contr:
        fallas.append(f"contratos={panel.get('contratos')!r} != {contr}")
    if fallas:
        return False, "62 · PANEL-SSOT: PANEL_DESVIADO " + "; ".join(fallas)
    return True, (f"62 · PANEL-SSOT: {p.name} coincide con el SSoT "
                  f"({eje}/{tot}, {nn}/{caps} N/N, {debt} deudas, {contr} contratos)")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Autoriza: PDR-002 (roles y actas), ADR-051 (adversarial), PDR-009 (tests del gate)
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO lectura); no escribe.
"""tgd_context_judge.py — C23-FUNC: juez de contexto acumulativo.

Evalúa si una fase tiene contexto suficiente para un veredicto:
  (a) >=1 sesión de la fase con agente_id y veredicto;
  (b) >=1 paso de reasoning ligado a un finding de la fase;
  (c) >=1 finding con salida_hash hex64 y veredicto, y su evidencia (si el
      finding declara 'log' en 'antes') existe bajo 04_Evidencia_Correcciones;
  (d) el acta de roles pasa las 5 guardas de tgd_roles.
Devuelve CONTEXTO_COMPLETO o CONTEXTO_INCOMPLETO con la lista de faltantes.
No escribe, no firma y no sustituye al juez independiente.
"""
import argparse
import json
import re
import sqlite3
from pathlib import Path

import tgd_roles

HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _faltantes(fase, conn, acta=None, raiz=None):
    faltan = []
    sesiones = conn.execute(
        "SELECT session_id, agente_id, veredicto FROM audit_sessions WHERE fase=?",
        (fase,)).fetchall()
    if not sesiones:
        faltan.append("sesion")
    elif not any(s[1] and s[2] for s in sesiones):
        faltan.append("sesion_sin_agente_o_veredicto")

    findings = conn.execute(
        "SELECT finding_id, salida_hash, veredicto, antes FROM audit_findings WHERE fase=?",
        (fase,)).fetchall()
    if not findings:
        faltan.append("finding")
    for fid, sha, ver, antes in findings:
        if not sha or not HEX64.match(str(sha).lower()) or not ver:
            faltan.append(f"finding_sin_proof:{fid}")
        if antes and raiz:
            try:
                d = json.loads(antes)
            except (TypeError, ValueError):
                d = {}
            log = d.get("log") if isinstance(d, dict) else None
            if log:
                base = Path(raiz) / "04_Evidencia_Correcciones"
                if not (base / str(log)).is_file():
                    faltan.append(f"finding_sin_evidencia:{fid}")

    n_raz = conn.execute(
        "SELECT COUNT(*) FROM audit_reasoning r JOIN audit_findings f "
        "ON f.finding_id=r.finding_id WHERE f.fase=?", (fase,)).fetchone()[0]
    if n_raz < 1:
        faltan.append("reasoning")

    if acta is None:
        faltan.append("acta_ausente")
    else:
        try:
            tgd_roles.validar_acta(acta)
        except tgd_roles.RolesError as exc:
            faltan.append(f"acta:{exc}")
    return faltan


def evaluar(fase, conn, acta=None, raiz=None):
    """Devuelve el veredicto de contexto para una fase; no escribe."""
    faltan = _faltantes(fase, conn, acta, raiz)
    return {"fase": fase,
            "estado": "CONTEXTO_COMPLETO" if not faltan else "CONTEXTO_INCOMPLETO",
            "faltantes": faltan}


def main():
    ap = argparse.ArgumentParser(description="C23-FUNC · juez de contexto acumulativo")
    ap.add_argument("--fase", required=True)
    ap.add_argument("--db", default=str(Path(__file__).resolve().parent.parent /
                                        "02_Base_Datos" / "tgd_core.db"))
    ap.add_argument("--acta", default=None, help="JSON del acta de roles")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    fase = int(a.fase) if str(a.fase).isdigit() else a.fase
    acta = json.loads(Path(a.acta).read_text(encoding="utf-8")) if a.acta else None
    conn = sqlite3.connect("file:" + str(Path(a.db).resolve()).replace("\\", "/") +
                           "?mode=ro", uri=True)
    try:
        r = evaluar(fase, conn, acta, Path(a.db).resolve().parent.parent)
    finally:
        conn.close()
    print(json.dumps(r, ensure_ascii=False) if a.json else
          f"{r['estado']} · fase {fase} · faltantes={r['faltantes']}")
    return 0 if r["estado"] == "CONTEXTO_COMPLETO" else 2


if __name__ == "__main__":
    raise SystemExit(main())

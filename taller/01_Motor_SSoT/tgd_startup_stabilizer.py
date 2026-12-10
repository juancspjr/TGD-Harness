#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H-I8 · estabilizador de arranque (handoff + presupuesto de contexto).

Qué es: una comprobación read-only de los estabilizadores que evitan que una
sesión arranque sin punto de retorno o con el contexto por encima del
presupuesto declarado. No escribe en la BD ni instala nada.

Autoriza: ADR-HI-1 (Nivel 1, capability_declare).
"""
from __future__ import annotations

# Cabecera de conexiones: filesystem -> AGENTS.md, estado/HANDOFF_*.json,
# estado/CIERRE_*.md y 10_Frontend/harness.config.json (solo lectura);
# sqlite3 -> ninguna; red -> ninguna; escribe -> ninguna.
import json
import os
import sys
from pathlib import Path


def assess(agents_present: bool, handoff_present: bool, budget_tokens, context_tokens=0):
    """Devuelve alertas ordenadas por severidad; lista vacía = estable."""
    alerts = []
    if not agents_present:
        alerts.append({"code": "AGENTS_AUSENTE", "severity": "alta",
                       "detail": "no hay AGENTS.md en el workspace; la sesión arranca sin ley de proyecto"})
    if not handoff_present:
        alerts.append({"code": "HANDOFF_AUSENTE", "severity": "alta",
                       "detail": "no hay handoff de la fase actual; la sesión pierde el punto de retorno"})
    if not budget_tokens:
        alerts.append({"code": "PRESUPUESTO_NO_DECLARADO", "severity": "media",
                       "detail": "no hay presupuesto de contexto en harness.config.json"})
    elif context_tokens > int(budget_tokens):
        alerts.append({"code": "PRESUPUESTO_EXCEDIDO", "severity": "alta",
                       "detail": f"contexto {context_tokens} > presupuesto {budget_tokens} tokens"})
    return alerts


def _latest(root: Path, pattern: str):
    files = sorted(root.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True) if root.is_dir() else []
    return files[0] if files else None


def read_state(root: Path):
    """Lee el estado vivo sin escribirlo; fail-open a 'ausente', nunca a verde."""
    agents = (root / "AGENTS.md").is_file()
    handoff = _latest(root / "estado", "HANDOFF_*.json")
    cierre = _latest(root / "estado", "CIERRE_*.md")
    budget = None
    cfg = root / "taller" / "10_Frontend" / "harness.config.json"
    if cfg.is_file():
        try:
            budget = int(json.loads(cfg.read_text(encoding="utf-8-sig")).get("context_budget_tokens") or 0)
        except (OSError, ValueError, TypeError):
            budget = None
    bytes_ctx = 0
    if agents:
        bytes_ctx += (root / "AGENTS.md").stat().st_size
    if handoff:
        bytes_ctx += handoff.stat().st_size
    context_tokens = int(bytes_ctx / 4)
    return {
        "agents_present": agents,
        "handoff_present": bool(handoff),
        "handoff": handoff.name if handoff else None,
        "cierre": cierre.name if cierre else None,
        "budget_tokens": budget,
        "context_tokens": context_tokens,
        "alerts": assess(agents, bool(handoff), budget, context_tokens),
    }


def main():
    root = Path(os.environ.get("TGD_RAIZ") or Path(__file__).resolve().parents[2])
    state = read_state(root)
    print(json.dumps({"schema": "TGD_STARTUP_STABILIZER_V1", "root": str(root),
                      **state, "ok": not state["alerts"]}, ensure_ascii=False))
    return 0 if not state["alerts"] else 1


if __name__ == "__main__":
    sys.exit(main())

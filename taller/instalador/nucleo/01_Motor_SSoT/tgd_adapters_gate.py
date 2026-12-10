#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H-A3 · puerta de los adaptadores de reloj de proceso.

Declara la absorción del registro 10_Frontend/adapters.json como capacidad
gobernada: contrato por AST, negativa de firma hardcodeada fuera del registro y
negativa de zombie presentado como trabajo. Solo lee; nunca instrumenta el
harness ni escribe en la BD. Autoriza: decisión ADR-HA-1 (Nivel 1).
"""
from __future__ import annotations

# Cabecera de conexiones: filesystem -> 10_Frontend/adapters.json y
# 10_Frontend/gateway/session.mjs (solo lectura); sqlite3 -> ninguna;
# red -> ninguna; escribe -> ninguna (la puerta decide).
import json
import sys
from pathlib import Path

MOTOR = Path(__file__).resolve().parent
REGISTRO = MOTOR.parent / "10_Frontend" / "adapters.json"
GATEWAY_SESSION = MOTOR.parent / "10_Frontend" / "gateway" / "session.mjs"
FORBIDDEN = ("tgd_battery_f15", "tgd_logs_v7_5", "11_pruebas_activas_v7_5.log", "PROC_PATTERN")
REQUIRED = ("id", "name", "confidence", "harness_signals", "work_signals", "log_globs", "interpreters", "runners", "excluded_processes", "liveness", "simple", "why", "bad")


def load_registry():
    """Lee y valida la forma del registro gobernado fail-closed."""
    data = json.loads(REGISTRO.read_text(encoding="utf-8-sig"))
    if data.get("schema") != "TGD_ADAPTERS_V1":
        raise RuntimeError("ADAPTERS_REGISTRO_INVALIDO: schema")
    if not isinstance(data.get("adapters"), list) or not data["adapters"]:
        raise RuntimeError("ADAPTERS_REGISTRO_INVALIDO: adapters vacío")
    ids = [a.get("id") for a in data["adapters"]]
    if len(set(ids)) != len(ids) or data.get("default") not in ids:
        raise RuntimeError("ADAPTERS_REGISTRO_INVALIDO: ids/default")
    return data


def validate():
    """Coteja registro completo, negativas y selected-adapter por harness."""
    issues = []
    data = load_registry()
    known = {a["id"] for a in data["adapters"]}
    for a in data["adapters"]:
        for field in REQUIRED:
            if field not in a or (isinstance(a[field], (list, str)) and not a[field]):
                issues.append(f"ADAPTADOR_INCOMPLETO:{a.get('id')}:{field}")
    src = GATEWAY_SESSION.read_text(encoding="utf-8")
    for literal in FORBIDDEN:
        if literal in src:
            issues.append(f"FIRMA_FUERA_DE_REGISTRO:{literal}")
    if "classifyProcesses" not in src or "adapters.mjs" not in src:
        issues.append("CLASIFICADOR_NO_DELEGADO")
    selectable = {a["id"]: a for a in data["adapters"]}
    for aid, a in selectable.items():
        if not any(s in a["work_signals"] for s in ("test", "check", "validate", "build")):
            issues.append(f"SIN_SENAL_TRABAJO:{aid}")
    generic = selectable.get("generic")
    if not generic or generic.get("confidence") != "baja":
        issues.append("GENERIC_SIN_CONFIANZA_BAJA")
    return (not issues), issues


def classify(adapter_id, processes, prev=None, own=None):
    """Espejo determinista del clasificador: vivo/stale/muerto sin nombres fijos."""
    data = load_registry()
    by_id = {a["id"]: a for a in data["adapters"]}
    a = by_id.get(adapter_id) or by_id[data["default"]]
    prev = prev or {}
    own = {str(x) for x in (own or [])}

    def has(text, needles):
        low = str(text or "").lower()
        return any(str(n).lower() in low for n in needles)

    out = []
    for p in processes:
        pid = str(p.get("pid") or p.get("ProcessId") or "")
        cmd = str(p.get("command") or p.get("CommandLine") or p.get("name") or "")
        if not pid or pid in own or has(cmd, a["excluded_processes"]):
            continue
        if not has(cmd, a["work_signals"]):
            continue
        if not (has(cmd, a["interpreters"]) or any(str(r).lower() in cmd.lower().lstrip()[:12] for r in a["runners"])):
            continue
        cpu = float(p.get("cpu") or 0)
        old = prev.get(pid)
        delta = None if old is None else cpu - float(old)
        out.append({"pid": pid, "cpu_delta": delta,
                    "state": "stale" if delta == 0 else "working",
                    "working": delta != 0})
    running = [x for x in out if x["working"]]
    return {"adapter": a["id"], "confidence": a["confidence"],
            "matched": out, "running": running,
            "stale": [x for x in out if not x["working"]],
            "working": bool(running)}


def main():
    ok, issues = validate()
    payload = {"schema": "TGD_ADAPTERS_GATE_V1", "ok": ok,
               "adapters": len(load_registry()["adapters"]), "issues": issues}
    print(json.dumps(payload, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H-A3 / Diagram Design · puerta de absorción supply-chain.

Absorbe un subconjunto verificado del skill cathrynlavery/diagram-design como
capacidad de autoría de diagramas: commit fijado, sha256 por archivo, negativa
de red y de sombras. No descarga nada, no ejecuta el skill y no escribe en la
BD. El flujo EN VIVO sigue dibujándose con ui/diagram.mjs. Autoriza: ADR-HA-2.
"""
from __future__ import annotations

# Cabecera de conexiones: filesystem -> 01_Motor_SSoT/diagram_design/manifest.json
# y archivos absorbidos (solo lectura); sqlite3 -> ninguna; red -> ninguna;
# escribe -> ninguna (la puerta decide).
import hashlib
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent / "diagram_design"
MANIFEST = BASE / "manifest.json"
FORBIDDEN_TEXT = (
    "fonts.googleapis.com", "fonts.gstatic.com", "box-shadow", "drop-shadow(",
    "<script", "onclick=", "onload=", "urlopen(", "requests.get(",
)
ALLOWED_NS = "http://www.w3.org/2000/svg"


def load_manifest():
    """Lee el manifiesto de absorción (fuente, commit, sha por archivo)."""
    data = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    if data.get("schema") != "TGD_DIAGRAM_DESIGN_ABSORPTION_V1":
        raise RuntimeError("SUPPLY_CHAIN_MANIFEST_INVALIDO: schema")
    if not data.get("archivos"):
        raise RuntimeError("SUPPLY_CHAIN_MANIFEST_INVALIDO: archivos vacío")
    return data


def verify_hashes():
    """Recalcula cada sha; un solo cambio dispara SUPPLY_CHAIN_SHA."""
    m = load_manifest()
    issues = []
    for rel, expected in m["archivos"].items():
        p = BASE / rel
        if not p.is_file():
            issues.append(f"SUPPLY_CHAIN_ARCHIVO_AUSENTE:{rel}")
            continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected:
            issues.append(f"SUPPLY_CHAIN_SHA:{rel}:{expected[:12]}!={actual[:12]}")
    return (not issues), issues


def verify_offline():
    """Sin descargas ni sombras en CÓDIGO; la prosa documental puede citarlas."""
    issues = []
    m = load_manifest()
    for rel in m["archivos"]:
        p = BASE / rel
        if not p.is_file() or p.suffix not in (".py", ".html"):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for bad in ("urlopen(", "requests.get(", "<script", "onclick=", "onload="):
            if bad.lower() in text.lower():
                issues.append(f"SUPPLY_CHAIN_CONTENIDO:{rel}:{bad}")
        if p.suffix == ".html":
            for bad in ("fonts.googleapis.com", "fonts.gstatic.com", "box-shadow", "drop-shadow("):
                if bad.lower() in text.lower() and ALLOWED_NS not in text:
                    issues.append(f"SUPPLY_CHAIN_CONTENIDO:{rel}:{bad}")
    return (not issues), issues


def validate():
    """Veredicto completo: hashes + offline + fuente nombrada."""
    issues = []
    src = load_manifest().get("fuente", {})
    for key in ("nombre", "url", "commit", "licencia"):
        if not src.get(key):
            issues.append(f"SUPPLY_CHAIN_FUENTE_INCOMPLETA:{key}")
    if not re.fullmatch(r"[0-9a-f]{40}", str(src.get("commit", ""))):
        issues.append("SUPPLY_CHAIN_COMMIT_INVALIDO")
    for ok, found in (verify_hashes(), verify_offline()):
        if not ok:
            issues.extend(found)
    return (not issues), issues


def main():
    ok, issues = validate()
    payload = {"schema": "TGD_DIAGRAM_GATE_V1", "ok": ok,
               "archivos": len(load_manifest()["archivos"]),
               "commit": load_manifest()["fuente"]["commit"], "issues": issues}
    print(json.dumps(payload, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

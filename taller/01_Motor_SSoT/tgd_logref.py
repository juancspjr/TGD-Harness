#!/usr/bin/env python3
# Autoriza: ADR-143
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> estado/AUDIT_LOGREF_SUPLEMENTO.json y los
# archivos citados (sha256); sin sqlite3.
"""tgd_logref.py — suplemento de trazabilidad B3 (archivo+sha o prosa).

No reescribe `audit_findings`: declara, por finding, el archivo que su comando
citó y su sha256 de HOY (re-cotejado), o la razón de que no haya archivo. La
serie estricta (solo `antes.log`) queda como histórica; este suplemento es la
trazabilidad declarada, con denominador 183 (candidatos), no 452.
"""
import hashlib
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SUP = RAIZ / "estado" / "AUDIT_LOGREF_SUPLEMENTO.json"


def derivar(ruta=None):
    p = Path(ruta) if ruta else SUP
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"n": 0, "valid": 0, "invalid": 0, "missing": 0, "prose": 0,
                "sha256_fuente": None, "filas": []}
    valid = invalid = missing = prose = 0
    filas = []
    for f in d.get("filas", []):
        if not f.get("archivo"):
            prose += 1
            filas.append({"finding_id": f.get("finding_id"), "estado": "prosa"})
            continue
        q = RAIZ / str(f["archivo"])
        if not q.is_file():
            missing += 1
            filas.append({"finding_id": f.get("finding_id"), "estado": "missing"})
        else:
            sha = hashlib.sha256(q.read_bytes()).hexdigest()
            ok = sha == f.get("sha256")
            valid += 1 if ok else 0
            invalid += 0 if ok else 1
            filas.append({"finding_id": f.get("finding_id"),
                          "estado": "valido" if ok else "sha_distinto"})
    return {"n": len(d.get("filas", [])), "valid": valid, "invalid": invalid,
            "missing": missing, "prose": prose,
            "sha256_fuente": hashlib.sha256(p.read_bytes()).hexdigest(),
            "filas": filas}


def main():
    print(json.dumps(derivar(), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

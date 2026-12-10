#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: AST -> tgd_gate_double.py; estado -> GATE_CLASIFICACION/GATE_CHECKS.
"""Clasificación canónica del gate: inventario AST + probes + GSH de freshness.

No clasifica por nombre ni por decreto: cada conversión exige positivo, negativa
y ausencia en el proof. La unión declaración+cumplimiento debe cubrir el
inventario AST exacto. El artefacto sale con el GSH vivo; el faro rechaza uno
histórico.
"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path

import tgd_common as C
import tgd_gate_double as GD

RAIZ = Path(__file__).resolve().parents[2]
ESTADO = RAIZ / "estado"
TALLER = RAIZ / "taller"
OBJETIVO = ("DFD-5", "NEW-04", "CHECKPOINTS")


class ClasificacionError(RuntimeError):
    pass


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _rel(p):
    p = Path(p).resolve()
    try:
        return p.relative_to(RAIZ).as_posix()
    except ValueError:
        return p.name


def _leer(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ClasificacionError("BASE_ILEGIBLE:" + Path(p).name) from exc


def _casos(texto, code):
    lineas = [l for l in texto.splitlines() if l.startswith(code + " ")]
    positivo = any("POSITIVA=" in l and '"ok": true' in l for l in lineas)
    negativa = any("NEGATIVA_" in l and '"ok": false' in l for l in lineas)
    ausencia = any("AUSENCIA_" in l and '"ok": false' in l for l in lineas)
    return {"positiva": positivo, "negativa": negativa, "ausencia": ausencia}


def _escribir_nuevo(path, dato):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    crudo = (json.dumps(dato, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if p.exists():
        if p.read_bytes() == crudo:
            return p
        raise ClasificacionError("ARTEFACTO_INMUTABLE:" + p.name)
    try:
        fd = os.open(str(p), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError as exc:
        raise ClasificacionError("ARTEFACTO_INMUTABLE:" + p.name) from exc
    with os.fdopen(fd, "wb") as fh:
        fh.write(crudo)
    return p


def generar(base_path, proof_path, nid, out_dir=None, gsh=None):
    base = _leer(base_path)
    proof_path = Path(proof_path)
    if not proof_path.is_file():
        raise ClasificacionError("PRUEBA_AUSENTE:" + proof_path.name)
    texto = proof_path.read_text(encoding="utf-8", errors="replace")
    if "VEREDICTO=CONFORME" not in texto:
        raise ClasificacionError("PRUEBA_NO_CONFORME")
    inv = GD.inventario()
    declarados = {d["code"]: d for d in base.get("declaracion_detalle", [])}
    cumplidos = list(base.get("cumplimiento_codes", []))
    conversiones = []
    for code in OBJETIVO:
        if code in cumplidos:
            continue  # ya es CUMPLIMIENTO: no se degrada ni se reconvierte
        casos = _casos(texto, code)
        if code not in declarados:
            raise ClasificacionError("OBJETIVO_NO_DECLARADO:" + code)
        if not all(casos.values()):
            raise ClasificacionError("PRUEBA_INCOMPLETA:" + code + ":" + json.dumps(casos, sort_keys=True))
        cumplidos.append(code)
        conversiones.append(code)
    declarados = {k: v for k, v in declarados.items() if k not in conversiones}
    dup = sorted({c for c in cumplidos if cumplidos.count(c) > 1})
    if dup:
        raise ClasificacionError("CODIGO_DUPLICADO:" + ",".join(dup))
    union = set(cumplidos) | set(declarados)
    if union != set(inv):
        raise ClasificacionError("UNION_DISTINTA:" + json.dumps({
            "faltantes": sorted(set(inv) - union), "sobrantes": sorted(union - set(inv))},
            ensure_ascii=False, sort_keys=True))
    if gsh is None:
        cn = C.connect(readonly=True)
        try:
            gsh = cn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        finally:
            C.cerrar_lector(cn)
    salida = Path(out_dir) if out_dir else ESTADO
    fuente = (f"GATE_CLASIFICACION_{nid}: inventario AST {len(inv)}/{len(inv)}; "
              f"proof {proof_path.name} sha256 {_sha(proof_path)}")
    clas = {"nid": int(nid), "gsh": gsh, "total": len(inv),
            "declaracion": len(declarados), "cumplimiento": len(cumplidos),
            "pura": 0, "estructural": 0, "fuente": fuente, "problemas": [],
            "declaracion_detalle": [declarados[k] for k in sorted(declarados)],
            "cumplimiento_codes": sorted(cumplidos), "conversiones": conversiones,
            "proof": proof_path.name, "proof_sha256": _sha(proof_path)}
    checks = {"nid": int(nid), "gsh": gsh, "n": len(inv),
              "declaracion": len(declarados), "pura": 0, "estructural": 0,
              "cumplimiento": len(cumplidos), "fuente": fuente,
              "detalle": f"estado/GATE_CLASIFICACION_{nid}.json",
              "conversiones": conversiones,
              "pendientes": sorted(declarados)}
    p1 = _escribir_nuevo(salida / f"GATE_CLASIFICACION_{nid}.json", clas)
    p2 = _escribir_nuevo(salida / f"GATE_CHECKS_{nid}.json", checks)
    return {"clasificacion": _rel(p1), "checks": _rel(p2), "gsh": gsh,
            "n": len(inv), "cumplimiento": len(cumplidos),
            "declaracion": len(declarados), "conversiones": conversiones}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="estado/GATE_CLASIFICACION_730.json")
    ap.add_argument("--proof", default="taller/04_Evidencia_Correcciones/PROOF_GATE_CUELLO_1219.log")
    ap.add_argument("--nid", type=int, required=True)
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()
    try:
        print(json.dumps(generar(a.base, a.proof, a.nid, a.out_dir), ensure_ascii=False))
        return 0
    except ClasificacionError as exc:
        print(json.dumps({"veredicto": "ROJO", "code": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

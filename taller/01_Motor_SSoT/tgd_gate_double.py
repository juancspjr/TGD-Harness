#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem/AST -> tgd_validate.py y estado del runner.
"""Doble independiente de coherencia del gate: inventario, parsing y veredicto."""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
T = RAIZ / "taller"
FUENTES = (("tgd_validate.py", "CHECKS"),
           ("tgd_diagnostic_check.py", "CHECKS_ADV"),
           ("tgd_diagnostic_check.py", "CHECKS_CAP"),
           ("tgd_capability_check.py", "CHECKS_CAP"))


def inventario():
    out = {}
    for fn, nombre in FUENTES:
        p = T / "01_Motor_SSoT" / fn
        if not p.is_file():
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            vals = []
            if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
                if any(isinstance(t, ast.Name) and t.id == nombre for t in node.targets):
                    vals = node.value.elts
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and isinstance(node.func.value, ast.Name) and node.func.value.id == "CHECKS"
                  and node.func.attr == "append" and node.args):
                vals = [node.args[0]]
            for el in vals:
                if isinstance(el, ast.Tuple) and len(el.elts) >= 2:
                    try:
                        code = str(ast.literal_eval(el.elts[0]))
                        desc = str(ast.literal_eval(el.elts[1]))
                    except Exception:
                        continue
                    out.setdefault(code, desc)
    return out


def _payload(texto):
    for line in reversed(texto.splitlines()):
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                pass
    return {}


def evaluar(texto, payload=None, esperado=None):
    inv = esperado if esperado is not None else inventario()
    resultados = []
    for estado, code in re.findall(r"^\[(VERDE|ROJO)\]\s+([A-Za-z0-9_-]+)", texto, re.M):
        resultados.append((code, estado))
    codigos = [c for c, _ in resultados]
    duplicados = sorted({c for c in codigos if codigos.count(c) > 1})
    faltantes = sorted(set(inv) - set(codigos))
    sobrantes = sorted(set(codigos) - set(inv))
    verdes = {c for c, e in resultados if e == "VERDE"}
    rojos = sorted({c for c, e in resultados if e == "ROJO"})
    payload = _payload(texto) if payload is None else payload
    mismatches = []
    if duplicados or faltantes or sobrantes:
        mismatches.append("COBERTURA_INCOMPLETA")
    if payload.get("n_total") != len(inv):
        mismatches.append("N_TOTAL_DISTINTO")
    if payload.get("n_conformes") != len(verdes & set(inv)):
        mismatches.append("N_CONFORMES_DISTINTO")
    payload_rojos = [r.get("code") if isinstance(r, dict) else str(r)
                     for r in payload.get("rojos", [])]
    if sorted(payload_rojos) != rojos:
        mismatches.append("ROJOS_DISTINTOS")
    veredicto = "VERDE" if not mismatches and not rojos else "ROJO"
    if payload.get("veredicto") != veredicto:
        mismatches.append("VEREDICTO_DISTINTO")
        veredicto = "ROJO"
    return {"veredicto": veredicto, "n_total": len(inv),
            "n_conformes": len(verdes & set(inv)), "rojos": rojos,
            "cobertura": len(set(codigos) & set(inv)) / len(inv) if inv else 0.0,
            "faltantes": faltantes, "sobrantes": sobrantes,
            "duplicados": duplicados, "mismatches": sorted(set(mismatches)),
            "gsh": payload.get("gsh")}


def ejecutar():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                        "--json", "--sin-diario"], cwd=str(T), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return evaluar((r.stdout or "") + (r.stderr or ""))

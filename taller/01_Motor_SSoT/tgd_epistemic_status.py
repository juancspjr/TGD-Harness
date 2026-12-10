#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura); filesystem -> estado/GATE_EPISTEMIC_STATUS.json.
"""Separación epistémica del gate: ningún estado alternativo cuenta como EJECUTADO."""
import ast
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import tgd_common as C
import tgd_exceptions as EX

RAIZ = Path(C.BASE_DIR).parents[1]
T = Path(C.BASE_DIR).parents[0]
OUT = RAIZ / "estado" / "GATE_EPISTEMIC_STATUS.json"


def _validate_vivo():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                        "--json", "--sin-diario"], cwd=str(T), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    for line in reversed((r.stdout or "").splitlines()):
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                pass
    return {"veredicto":"NO_VERIFICADO","rojos":[]}


def _checks():
    fuentes = (("tgd_validate.py","CHECKS"),
               ("tgd_diagnostic_check.py","CHECKS_ADV"),
               ("tgd_diagnostic_check.py","CHECKS_CAP"),
               ("tgd_capability_check.py","CHECKS_CAP"))
    out, vistos = [], set()
    for fn, nombre in fuentes:
        p = T / "01_Motor_SSoT" / fn
        if not p.is_file():
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            vals = []
            if isinstance(node, ast.Assign) and isinstance(node.value,(ast.List,ast.Tuple)):
                if any(isinstance(t,ast.Name) and t.id==nombre for t in node.targets):
                    vals = node.value.elts
            elif (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                  and isinstance(node.func.value,ast.Name) and node.func.value.id=="CHECKS"
                  and node.func.attr=="append" and node.args):
                vals = [node.args[0]]
            for el in vals:
                if not isinstance(el,ast.Tuple) or len(el.elts)<2:
                    continue
                try:
                    code = ast.literal_eval(el.elts[0]); desc = ast.literal_eval(el.elts[1])
                except Exception:
                    continue
                if (fn,str(code)) in vistos:
                    continue
                vistos.add((fn,str(code)))
                out.append({"code":str(code),"descripcion":desc})
    return out


def generar(validate_data=None):
    v = validate_data or _validate_vivo()
    rojos = {r.get("code") for r in v.get("rojos",[]) if r.get("code")}
    conn = C.connect(readonly=True)
    try:
        excepciones = EX.listar(conn.cursor())
    finally:
        C.cerrar_lector(conn)
    validas = {e.get("metrica") for e in excepciones if e.get("firma_valida") and e.get("vigente")}
    filas = []
    for c in _checks():
        code, desc = c["code"], c["descripcion"]
        if code in rojos:
            estado = "ROJO"
        elif desc.startswith("[CUMPLIMIENTO]") or code == "PANEL-SSOT":
            estado = "VERDE_VERIFICADO"
        elif desc.startswith("[DECLARACION]"):
            estado = "VERDE_CON_TECHO" if any(m and m in desc for m in validas) else "NO_VERIFICADO"
        else:
            estado = "NO_VERIFICADO"
        filas.append({"code":code,"estado":estado,"descripcion":desc})
    conteo = {e:sum(1 for f in filas if f["estado"]==e) for e in sorted({f["estado"] for f in filas})}
    out = {"gsh":v.get("gsh"),"generado":datetime.datetime.now().isoformat(timespec="seconds"),
           "validate":v.get("veredicto"),"denominador":len(filas),"conteo":conteo,
           "regla":"solo VERDE_VERIFICADO acredita cumplimiento; VERDE_CON_TECHO/NO_VERIFICADO/RIESGO_ACEPTADO/HISTORICO no son EJECUTADO",
           "checks":filas}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    return out

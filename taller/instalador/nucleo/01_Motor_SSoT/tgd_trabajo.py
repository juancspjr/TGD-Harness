#!/usr/bin/env python3
# Autoriza: ADR-128
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sin sqlite3 ni filesystem; solo JSON en memoria.
"""tgd_trabajo.py — medición de TRABAJO de una spec (nodos/ops/queries), no tiempo.

P25.28-MEDIR-TRABAJO: la latencia es una métrica de máquina; lo que la deuda
exige medir es el trabajo que el preflight hizo antes de decidir. Una spec
rechazada no ejecuta impacto, así que se cuentan las unidades que sí recorrió:
  nodos   = nodos JSON de la spec (dict/list/escalar)
  ops     = operaciones declaradas
  queries = valores string sometidos al cotejo SQL/ruta
El conteo es determinista y no depende del reloj.
"""
import json


def medir(spec_texto):
    """Devuelve {nodos, ops, queries}; spec ilegible -> ceros (fail-closed)."""
    try:
        spec = json.loads(spec_texto)
    except (TypeError, ValueError):
        return {"nodos": 0, "ops": 0, "queries": 0}

    def nodos(x):
        n = 1
        if isinstance(x, dict):
            for v in x.values():
                n += nodos(v)
        elif isinstance(x, list):
            for v in x:
                n += nodos(v)
        return n

    queries = 0

    def strings(x):
        nonlocal queries
        if isinstance(x, str):
            queries += 1
        elif isinstance(x, dict):
            for v in x.values():
                strings(v)
        elif isinstance(x, list):
            for v in x:
                strings(v)

    strings(spec)
    ops = len(spec.get("operations") or []) if isinstance(spec, dict) else 0
    return {"nodos": nodos(spec), "ops": ops, "queries": queries}

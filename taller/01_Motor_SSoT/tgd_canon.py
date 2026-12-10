#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: ninguna; canonización pura del subconjunto JSON admitido.
"""Canonización JSON determinista para D5; rechaza floats y claves no string."""
import json


def canonical_bytes(obj):
    def revisar(v):
        if v is None or isinstance(v, (str, bool, int)):
            return
        if isinstance(v, float):
            raise ValueError("JCS_FLOAT_NO_ADMITIDO")
        if isinstance(v, list):
            for x in v:
                revisar(x)
            return
        if isinstance(v, dict):
            for k, x in v.items():
                if not isinstance(k, str):
                    raise ValueError("JCS_CLAVE_NO_STRING")
                revisar(x)
            return
        raise ValueError(f"JCS_TIPO_NO_ADMITIDO:{type(v).__name__}")
    revisar(obj)
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")

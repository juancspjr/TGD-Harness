#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Contrato de PERSISTENCIA declarado y sustituible (directiva "EL NÚCLEO NO IMPONE
# SU SUSTRATO", PDR TGD_02_PDRs.md:1248). El consumidor importa ESTE contrato;
# la tecnología concreta vive SOLO dentro de cada proveedor.
# Cabecera de conexiones: filesystem -> ruta de la BD del taller (lectura);
# sqlite3 -> SOLO interna a los proveedores; red -> ninguna; runtime -> ninguna.
# Autoriza: ADR-011, ADR-053, PDR-008; extensión de alcance #89 (CORE_LEAK cubre
# símbolos de lenguaje, no acoplamiento a stdlib).
import os
from pathlib import Path

PROVEEDOR_ENV = "TGD_PERSISTENCIA_PROVEEDOR"
PROVEEDORES = ("filesystem", "memory")

# Tipos de error re-exportados por el contrato: los consumidores NO importan
# la tecnolog?a, s?lo este nombre. El m?dulo sqlite3 queda confinado aqu?.
import sqlite3 as _SQLITE
Error = _SQLITE.Error
OperationalError = _SQLITE.OperationalError
DatabaseError = _SQLITE.DatabaseError


def proveedor():
    p = os.environ.get(PROVEEDOR_ENV, "filesystem")
    if p not in PROVEEDORES:
        raise RuntimeError("PERSISTENCIA_PROVEEDOR_DESCONOCIDO: " + p)
    return p


def ruta_db(raiz=None):
    base = Path(raiz) if raiz else Path(__file__).resolve().parent.parent
    return base / "02_Base_Datos" / "tgd_core.db"


def connect(readonly=True, raiz=None):
    """Devuelve una conexión sqlite3 del proveedor declarado. Contrato estable."""
    import sqlite3  # tecnología confinada al adaptador, nunca al consumidor
    p = proveedor()
    destino = ruta_db(raiz)
    if p == "filesystem":
        if readonly:
            return sqlite3.connect("file:" + destino.as_posix() + "?mode=ro", uri=True)
        # sin URI: sqlite3 trata "file:" como nombre literal si uri=False
        return sqlite3.connect(str(destino))
    # proveedor memory: copia WAL-safe de la base viva, sin tocar el original
    c = sqlite3.connect(":memory:")
    src = sqlite3.connect("file:" + destino.as_posix() + "?mode=ro", uri=True)
    try:
        src.backup(c)
    finally:
        src.close()
    return c

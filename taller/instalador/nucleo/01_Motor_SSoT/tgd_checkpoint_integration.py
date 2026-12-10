#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> ssot_meta (sólo lectura de la raíz);
# filesystem -> snapshots checkpoint_* (compensación de rollback).
"""Validación de rutas y compensación de snapshots para la integración v15."""
import re


def ruta_checkpoint_segura(ruta):
    """Ruta POSIX relativa al workspace; rechaza traversal y rutas de máquina."""
    if not isinstance(ruta, str) or not ruta or "\x00" in ruta or "\\" in ruta:
        raise RuntimeError("CHECKPOINT_PATH_INVALIDO")
    if ruta.startswith("/") or re.match(r"^[A-Za-z]:", ruta):
        raise RuntimeError("CHECKPOINT_PATH_ABSOLUTO")
    if any(p in ("", ".", "..") for p in ruta.split("/")):
        raise RuntimeError("CHECKPOINT_PATH_TRAVERSAL")
    return ruta


def limpiar_un_snapshot(conn, ruta):
    """Compensa un snapshot no cometido; nunca acepta una ruta fuera de la raíz."""
    import tgd_checkpoints as _cp
    ruta_checkpoint_segura(ruta)
    raiz = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='CHECKPOINT_ARTIFACT_ROOT'").fetchone()
    if not raiz or not ruta.startswith(raiz[0] + "/"):
        raise RuntimeError("CHECKPOINT_SNAPSHOT_FUERA_RAIZ:" + ruta)
    return _cp.discard_evidence_snapshot(conn, ruta)


def limpiar_snapshots_checkpoint(conn, rutas):
    """Compensación explícita de archivos creados por una TX que revirtió."""
    fallos = []
    for ruta in dict.fromkeys(rutas):
        try:
            limpiar_un_snapshot(conn, ruta)
        except Exception as exc:
            fallos.append(f"{ruta}:{type(exc).__name__}:{exc}")
    if fallos:
        raise RuntimeError("CHECKPOINT_SNAPSHOT_CLEANUP_FAILED: " + "; ".join(fallos))

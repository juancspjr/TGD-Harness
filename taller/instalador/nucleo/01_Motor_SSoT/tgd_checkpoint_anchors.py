#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> checkpoint_heads/raíz de artefactos (SOLO lectura).
"""Cotejo NEW-02 de anclas e inventario checkpoint v15, separado por F13."""
import hashlib

import tgd_common as C


def inventario_completo(conn):
    import tgd_checkpoints as _cp
    if hasattr(_cp, "inventario_completo"):
        return _cp.inventario_completo(conn)
    presentes = dict(C.inventario_guard(conn))
    if C.tabla_existe(conn, "checkpoint_blocks"):
        nombres = set(_cp.disparadores_inmutables())
        presentes.update({n: s for n, s in conn.execute(
            "SELECT name,sql FROM sqlite_master WHERE type='trigger'") if n in nombres})
    return presentes


def esperado_inventario(conn):
    esperado = {f"trg_guard_{t}_{op}": sql for (t, op), sql in C.guard_esperado().items()}
    if C.tabla_existe(conn, "checkpoint_blocks"):
        import tgd_checkpoints as _cp
        esperado.update(_cp.disparadores_inmutables())
    return esperado


def hash_inventario(conn):
    inv = inventario_completo(conn)
    carga = "\x1e".join(f"{n}\x1f{s}" for n, s in sorted(inv.items()))
    return hashlib.sha256(carga.encode("utf-8")).hexdigest()


def cotejar(conn, anclas):
    """Devuelve desajustes individuales de heads y raíz firmada."""
    if not C.tabla_existe(conn, "checkpoint_blocks"):
        return []
    import tgd_checkpoints as _cp
    desajustes = []
    firm_heads = anclas.get("checkpoint_heads")
    if not isinstance(firm_heads, dict) or set(firm_heads) != {"head", "journal", "evidence"}:
        desajustes.append("CHECKPOINT_HEADS_SIN_ANCLA: el manifiesto no firma las tres cabezas")
    elif firm_heads != _cp.heads(conn):
        desajustes.append("CHECKPOINT_HEADS_MISMATCH: las cabezas vivas difieren de las firmadas")
    firm_artefactos = anclas.get("checkpoint_artifacts")
    if not isinstance(firm_artefactos, dict) \
            or set(firm_artefactos) != {"root", "archivos", "sha256", "n_archivos"}:
        desajustes.append("CHECKPOINT_ARTIFACT_ROOT_SIN_ANCLA: falta la raíz firmada de snapshots")
    elif firm_artefactos != _cp.artifact_root_anchor(conn):
        desajustes.append("CHECKPOINT_ARTIFACT_ROOT_MISMATCH: la raíz de artefactos difiere de la firmada")
    return desajustes

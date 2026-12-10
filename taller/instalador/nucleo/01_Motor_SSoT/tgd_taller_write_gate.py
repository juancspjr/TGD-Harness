#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H-Q1/Q2 · TALLER_WRITE_GOVERNED — caza de escrituras en taller/ fuera de puerta.

Compara el árbol vivo de `taller/` contra una BASELINE gobernada guardada en
`store_records` por un changeset (hash por ruta) y contra las correcciones
gobernadas posteriores (`file:<ruta>` con sha + changeset). Un delta sin
gobernar es ROJO: el ciclo no cierra hasta gobernar (spec + battery_proof) o
revertir. Copias de batería NO aplican: la ley se ejecuta en el taller vivo.
"""
from __future__ import annotations

# Cabecera de conexiones: filesystem -> taller/10_Frontend (solo lectura) y
# store_records (solo lectura); sqlite3 -> tgd_core.db (ro, vía C.connect);
# red -> ninguna; escribe -> ninguna.
import hashlib, json, os
from pathlib import Path
import tgd_common as C

STORE = 'tgd_taller_write'
SKIP_DIRS = {'__pycache__', 'venv_juez', '.git', 'node_modules', 'shots', 'sandbox'}
EXTS = {'.py', '.mjs', '.js', '.css', '.json', '.md', '.ps1', '.sh', '.cmd', '.html', '.jsonl', '.log'}
SKIP_NAMES = {'STATE_MANIFEST.json', 'MANIFEST.json'}
SCOPE = '10_Frontend'  # el motor lo cubre F09/CONTRACT_DRIFT; la BD, H02/NEW-02; las vistas, H01

def _root() -> Path:
    return Path(C.DB_PATH).resolve().parent.parent

def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def check(cur):
    root = _root()
    if root.name.lower() != 'taller' or any(p.lower() in ('sandbox', 'estado', 'hc3_neg') for p in root.parts):
        return True, 'TALLER_WRITE_GOVERNED: NO_APLICA en copia de batería/diagnóstico'
    rows = cur.execute("SELECT registro, composicion FROM store_records WHERE store_id=?", (STORE,)).fetchall()
    baseline = None
    governed = {}
    for reg, comp in rows:
        try:
            j = json.loads(comp)
        except (ValueError, TypeError):
            continue
        if reg == 'BASELINE':
            baseline = j
        elif reg.startswith('file:'):
            governed[reg[5:]] = j
    if not baseline:
        return False, 'TALLER_WRITE_GOVERNED: sin BASELINE gobernada; no se puede cerrar el ciclo'
    expected = dict(baseline.get('files') or {})
    for rel, j in governed.items():
        if j.get('sha256'):
            expected[rel] = j['sha256']
    delta = []
    for p in sorted((root / SCOPE).rglob('*')):
        if not p.is_file() or any(x in p.parts for x in SKIP_DIRS):
            continue
        if p.suffix not in EXTS or p.name in SKIP_NAMES:
            continue
        rel = p.relative_to(root).as_posix()
        if _sha(p) != expected.get(rel):
            delta.append(rel)
    if delta:
        return False, f'TALLER_WRITE_GOVERNED: {len(delta)} archivo(s) con delta sin changeset: ' + ', '.join(delta[:6])
    return True, (f'TALLER_WRITE_GOVERNED: {len(expected)} rutas gobernadas · baseline cs #{baseline.get("cs")} · 0 deltas')

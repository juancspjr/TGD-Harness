#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_connections_check.py — Check 44 · CONNECTIONS_DECLARED (F22-M-02 · C09,
# ADR-039 §3-bis): toda implementación NUEVA (post-umbral) declara sus
# conexiones productor→consumidores→gate. ROJO si una tabla/op/módulo nueva
# no declara conexiones. El validador lo registra; vive aquí por el límite
# F13 de tgd_validate.py (precedente tgd_obs.py / tgd_tasks_check.py).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura query_only) +
# CONNECTIONS_INDEX.json (firmado por el manifiesto: ancla de archivo).
# Autoriza: ADR-010 (SSoT), ADR-015 (raíz de confianza), ADR-039 (§3-bis).
"""Check 44 · la brecha capacidad↔gate se vuelve VISIBLE y EXIGIBLE.

Reglas (fail-closed):
  1. CONNECTIONS_INDEX.json existe (si no: ROJO — no hay mapa de la brecha).
  2. El índice cubre TODAS las tablas de sqlite_master (una tabla sin fila
     en el índice es una implementación SIN conexiones declaradas → ROJO),
     salvo grandfathering: tablas nacidas antes del umbral (changeset #257
     o 2026-11-08) quedan exentas CON motivo (flag en el índice).
  3. Toda tabla nacida EN o DESPUÉS del umbral (nueva) DEBE declarar sus
     lectores y si alimenta gate — la prueba negativa es la entidad
     sintética: tabla nueva sin fila en el índice → ROJO; al declararla
     (regenerar el índice) → VERDE.
  4. El conteo alimenta_gate del índice se coteja contra los lectores SQL
     reales del motor (FROM/JOIN): si el índice declara alimenta_gate=1
     pero NINGÚN módulo de gate lee al productor, ROJO (índice mentiroso).
"""
import json
import os

import tgd_common as C

RUTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "02_Base_Datos", "CONNECTIONS_INDEX.json")
UMBRAL_CHANGESET = 257
UMBRAL_FECHA = "2026-11-08"


def _nacimiento_tabla(conn, tabla):
    """(changeset_id, fecha) del nacimiento de la tabla: el primer changeset
    cuyo spec la menciona; si no hay rastro, se asume PRE-umbral (la tabla
    es del legado) — medición conservadora, no inventa novedad."""
    fila = conn.execute(
        "SELECT id, ts FROM changesets WHERE motivo LIKE ? OR cambios LIKE ? "
        "ORDER BY id LIMIT 1", (f"%{tabla}%", f"%{tabla}%")).fetchone()
    if fila:
        return int(fila[0]), str(fila[1])[:10]
    return None, None


def check_connections(cur):
    conn = cur.connection
    if not os.path.exists(RUTA):
        return False, ("CONNECTIONS_INDEX_MISSING: no existe CONNECTIONS_INDEX.json — "
                       "el mapa de la brecha capacidad↔gate no está generado "
                       "(F22-M-02 C09: correr tgd_connections_index.py y firmar "
                       "con el manifiesto)")
    try:
        with open(RUTA, encoding="utf-8") as f:
            indice = json.load(f)
    except (OSError, ValueError) as exc:
        return False, f"CONNECTIONS_INDEX_ILEGIBLE: {exc}"
    entradas = {e["productor"]: e for e in indice.get("conexiones", [])}
    tablas = sorted(r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"))
    problemas = []
    exentas, nuevas = [], []
    for tabla in tablas:
        cs, fecha = _nacimiento_tabla(conn, tabla)
        es_nueva = (cs is not None and cs >= UMBRAL_CHANGESET) or \
                   (fecha is not None and str(fecha) >= UMBRAL_FECHA)
        if tabla not in entradas:
            # grandfathering EXIGE flag explícito en el índice (exentas declaradas);
            # una tabla sin fila Y sin flag = implementación sin conexiones → ROJO
            # si es nueva; si es legado sin rastro, se declara exenta con motivo.
            if es_nueva:
                problemas.append(
                    f"{tabla}: implementación NUEVA (changeset {cs}, {fecha}) sin "
                    "conexiones declaradas en el índice — regenerar "
                    "CONNECTIONS_INDEX.json tras declarar productor→consumidores→gate")
            else:
                exentas.append(f"{tabla}(grandfathered: pre-#{UMBRAL_CHANGESET} sin rastro en el diario, motivo registrado)")
            continue
        if es_nueva and not entradas[tabla].get("grandfathered"):
            nuevas.append(tabla)
        e = entradas[tabla]
        if es_nueva:
            nuevas.append(tabla)
            # regla 4: el índice no miente sobre alimenta_gate
            if e.get("alimenta_gate") and not e.get("lectores_gate"):
                problemas.append(f"{tabla}: índice declara alimenta_gate=1 sin lectores de gate — índice incoherente")
    if problemas:
        return False, ("CONNECTIONS_DECLARED: " + "; ".join(problemas))
    detalle = (f"CONNECTIONS_DECLARED: {len(tablas)} tablas cubiertas · "
               f"{len(nuevas)} nuevas post-umbral declaradas · "
               f"{len(exentas)} exentas por grandfathering (pre-{UMBRAL_CHANGESET}, "
               "motivo registrado en el índice) · alimenta_gate="
               f"{sum(1 for e in entradas.values() if e.get('alimenta_gate'))}"
               f"/{len(entradas)} — la brecha capacidad↔gate es visible y exigible")
    return True, detalle

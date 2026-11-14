#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_tasks_check.py — Check TASKS de gobernanza de tareas (F22-L, ADR-039 §2).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura query_only; la
# escritura de tareas va por la puerta tgd_amend, op task_upsert).
# Autoriza: ADR-010 (SSoT), ADR-015 (raíz de confianza), ADR-039 (gobernanza).
# Implementa el check TASKS (el validador lo registra; vive aquí por el límite
# F13 de tgd_validate.py — mismo precedente que PREFLIGHT/tgd_obs).
"""F22-L (ADR-039 §2) · check TASKS: la gobernanza de tareas es exigible.

Reglas (todas ROJO si se violan — fail-closed):
  1. Toda tarea en_progreso tiene changeset_id vinculado (no huérfanas).
  2. Toda tarea completada tiene evidencia no vacía y changeset_id.
  3. Toda tarea saltada_con_declaracion tiene motivo_salto no vacío.
  4. Horizonte: una tarea de prioridad 1 pendiente/en_progreso con
     changeset registrado hace >24 changesets es un empantanamiento
     (REGISTRO_DEUDA: el horizonte es dato para el Propietario, no
     bloqueante — declarado en ADR-039 §2.iv; el GATE de fases de la
     PUERTA es el que no deja cerrar la fase anterior con p1 abiertas).
"""
import tgd_common as C

HORIZONTE_CHANGESSETS = 24


def check_tasks(cur):
    """(ok, detalle) — la tabla puede no existir aún (base pre-v11 recién
    restaurada): en ese caso el check pasa CON ADVERTENCIA explícita (no hay
    tareas que gobernar; la migración v11 la crea en la próxima enmienda)."""
    conn = cur.connection
    if not C.tabla_existe(conn, "tasks"):
        return True, ("TASKS: tabla ausente (base pre-v11) — sin gobernanza "
                      "registrada; la migración v11 la crea al aplicar la "
                      "próxima enmienda (F22-L, ADR-039)")
    problemas = []
    filas = cur.execute("SELECT id, fase, estado, prioridad, changeset_id, "
                        "evidencia, motivo_salto FROM tasks").fetchall()
    if not filas:
        return True, "TASKS: tabla presente, 0 tareas registradas"
    por_estado = {}
    for (tid, fase, estado, pri, cs, evid, motivo) in filas:
        por_estado[estado] = por_estado.get(estado, 0) + 1
        if estado == "en_progreso" and cs is None:
            problemas.append(f"TASK_HUERFANA: {tid} ({fase}) en_progreso sin "
                             "changeset vinculado — una tarea que avanza "
                             "deja rastro en el diario (ADR-039 §2.i)")
        if estado == "completada" and (not (evid or "").strip() or cs is None):
            problemas.append(f"TASK_COMPLETADA_SIN_EVIDENCIA: {tid} ({fase}) "
                             "completada sin evidencia verificable o sin "
                             "changeset — 'completada' se demuestra, no se "
                             "declara (ADR-039 §2.ii)")
        if estado == "saltada_con_declaracion" and not (motivo or "").strip():
            problemas.append(f"TASK_SALTO_SIN_MOTIVO: {tid} ({fase}) "
                             "saltada_con_declaracion sin motivo_salto — la "
                             "REGLA RECTORA exige la declaración (ADR-039 §2.iii)")
    ultimo = conn.execute("SELECT COALESCE(MAX(id), 0) FROM changesets").fetchone()[0]
    empantanadas = [(tid, ultimo - (cs or 0)) for (tid, fase, estado, pri, cs, evid, motivo)
                    in filas if pri == 1 and estado in ("pendiente", "en_progreso")
                    and cs is not None and ultimo - cs > HORIZONTE_CHANGESSETS]
    resumen = " · ".join(f"{k}={v}" for k, v in sorted(por_estado.items()))
    ok = not problemas
    det = (f"gobernanza de tareas: {len(filas)} fila(s) ({resumen}); reglas "
           "i-iii sin violaciones" if ok else " · ".join(problemas[:6]))
    if empantanadas:
        det += (f" · REGISTRO_DEUDA: {len(empantanadas)} tarea(s) p1 con más de "
                f"{HORIZONTE_CHANGESSETS} changesets de horizonte "
                f"({'; '.join(f'{t} ({d} cs)' for t, d in empantanadas[:4])}) — "
                "dato para el Propietario, no bloqueante (ADR-039 §2.iv)")
    return ok, det

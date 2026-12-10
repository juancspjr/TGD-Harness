#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (migración dentro de la tx del amend).
"""Compatibilidad de esquema SQLite 3.46/3.53 para triggers portables."""
import tgd_common as C

TRIGGERS = {
    "trg_broker_autopadre": """
        CREATE TRIGGER trg_broker_autopadre
        BEFORE INSERT ON broker_events
        WHEN NEW.id_padre IS NOT NULL AND NEW.id_padre = NEW.id
        BEGIN
          SELECT RAISE(ABORT, 'BROKER_AUTO_PADRE: id_padre = propio id no es una cadena (ADR-045)');
        END
    """,
    "trg_broker_autopadre_upd": """
        CREATE TRIGGER trg_broker_autopadre_upd
        BEFORE UPDATE OF id_padre ON broker_events
        WHEN NEW.id_padre IS NOT NULL AND NEW.id_padre = NEW.id
        BEGIN
          SELECT RAISE(ABORT, 'BROKER_AUTO_PADRE (UPDATE): id_padre = propio id no es una cadena (ADR-045)');
        END
    """,
    "trg_broker_ciclo2hop": """
        CREATE TRIGGER trg_broker_ciclo2hop
        BEFORE UPDATE OF id_padre ON broker_events
        WHEN NEW.id_padre IS NOT NULL AND EXISTS (
          SELECT 1 FROM broker_events b WHERE b.id = NEW.id_padre AND b.id_padre = NEW.id)
        BEGIN
          SELECT RAISE(ABORT, 'BROKER_CICLO_2HOP: ciclo A-B-A prohibido por la base (ADR-045)');
        END
    """,
    "trg_jev_evaluador_distinto": """
        CREATE TRIGGER trg_jev_evaluador_distinto
        BEFORE INSERT ON jev_evaluations
        WHEN NEW.evaluado_id IS NOT NULL AND NEW.agente_id = NEW.evaluado_id
        BEGIN
          SELECT RAISE(ABORT, 'JEV_AUTOEVALUACION: evaluador y evaluado deben ser distintos (ADR-044)');
        END
    """,
}


def preparar(conn):
    """Recrea los cuatro triggers con RAISE literal, portable a SQLite 3.46+."""
    C._DDL_PERMITIDO += 1
    try:
        for nombre, sql in TRIGGERS.items():
            conn.execute(f"DROP TRIGGER IF EXISTS {nombre}")
            conn.execute(sql)
    finally:
        C._DDL_PERMITIDO -= 1

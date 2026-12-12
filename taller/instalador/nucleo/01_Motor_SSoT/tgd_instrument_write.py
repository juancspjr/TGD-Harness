#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Autoriza: ADR-031 (impacto), ADR-007 (contexto), ADR-023 (cobertura)
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO dentro de la tx del amend).
"""tgd_instrument_write.py — escrituras de la instrumentación base (#1053).

Extraídas de tgd_amend.py por el límite F13 (63222B > 61440B, DEUDA-DIVISION-AMEND).
Preservan el comportamiento: impacto calculado, impacto declarado y sesión de contexto.
"""
import os

import tgd_common as C
import tgd_contract_scan
import tgd_telemetry
from tgd_jev_auto import advisory_jev, auto_advisory  # noqa: F401 (re-export)


def registrar_impacto(cur, cid, impacto_calculado, impacto_declarado):
    """F21 + 125: respuesta del grafo y, si no hay filas, la declaración de la spec."""
    imp = impacto_calculado or {}
    for n, v in sorted((imp.get("tocados") or {}).items()):
        cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                    "VALUES (?,?,?,?)", (int(cid), "tocado", n, v))
    for n, deps in sorted((imp.get("dependientes") or {}).items()):
        for d in deps:
            cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                        "VALUES (?,?,?,?)", (int(cid), "dependiente", d, f"grafo:{n}"))
    for m in imp.get("no_visibles_requeridos", []):
        cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                    "VALUES (?,?,?,?)", (int(cid), "no_visible", m, "contract_sync:drift"))
    for t, v in imp.get("no_visibles_por_tipo", []):
        cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                    "VALUES (?,?,?,?)", (int(cid), "no_visible_por_tipo", t, v))
    tot = int(imp.get("nodos_transitivos_total", 0) or 0)
    for n in imp.get("nodos_transitivos", []):
        cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                    "VALUES (?,?,?,?)", (int(cid), "dependiente_transitivo", n,
                                        f"clausura_filtrada:{tot}/tope34"))
    n_filas = cur.execute(
        "SELECT COUNT(*) FROM impact_analyses WHERE changeset_id=?",
        (int(cid),)).fetchone()[0]
    if n_filas == 0:
        dec = impacto_declarado or {}
        for nodo, rol in ([(n, "tocado") for n in dec.get("nodos", []) or []]
                          + [(n, "no_visible") for n in dec.get("no_visibles", []) or []]
                          + [(n, "dependiente_transitivo")
                             for n in dec.get("nodos_transitivos", []) or []]):
            cur.execute("INSERT INTO impact_analyses (changeset_id, rol, nodo, via) "
                        "VALUES (?,?,?,?)", (int(cid), rol, nodo, "spec-declarado-125"))


def registrar_contexto(cur, cid, spec):
    """125: todo changeset aplicado deja sesión AMEND-<id> con agente."""
    agente = (spec.get("agente_id") or os.environ.get("TGD_AGENTE_ID") or "amend@motor")
    cur.execute(
        "INSERT OR IGNORE INTO audit_sessions (session_id, fase, rol_emisor, agente_id, "
        "ts_inicio, ts_fin, alcance, veredicto, gsh_al_cierre) "
        "VALUES (?,?,?,?,datetime('now'),NULL,?, 'EN_CURSO', NULL)",
        (f"AMEND-{int(cid)}", 0, "motor", agente,
         str(spec.get("motivo", ""))[:200]))


def cerrar_sesion_contexto(conn, cid, veredicto, gsh):
    """Cierra AMEND-<cid> con el GSH final; CORE la sella si v15 está activo."""
    sid = f"AMEND-{int(cid)}"
    if C.tabla_existe(conn, "checkpoint_blocks"):
        import tgd_checkpoints as _cp
        _cp.cerrar_sesion_tx(conn, sid, veredicto, gsh=gsh)
    else:
        conn.execute("UPDATE audit_sessions SET ts_fin=datetime('now'),veredicto=?,"
                     "gsh_al_cierre=? WHERE session_id=? AND veredicto='EN_CURSO'",
                     (veredicto, gsh, sid))


def sincronizar_contratos(conn, ruta_motor):
    """contract_sync re-anclado por la misma transacci?n del amend."""
    tgd_contract_scan.sincronizar(conn, ruta_motor)


def preparar_excepciones(conn, cur):
    """Puente F13: migra el registro de excepciones dentro de la tx del amend."""
    import tgd_exceptions as _ex
    _ex.preparar_schema(conn)
    _ex.sincronizar_desde_debts(cur)


telemetry = tgd_telemetry


def preparar_compatibilidad(conn):
    """Puente F13 para migraci?n de esquema portable."""
    import tgd_schema_compat as _sc
    _sc.preparar(conn)


def preparar_cache(conn, cur, gsh):
    """Puente F13: migra y puebla la cach? real de selecci?n."""
    import tgd_cache as _cache
    _cache.preparar_schema(conn)
    _cache.poblar_desde_bateria(cur, gsh)

# B7b (2026-12-11): defaults de whitelist anti-hardcodeo asegurados en cada
# TX del amend (patron C1b): un hijo fresco nace sin filas de domain_literals
# y su check_54 no puede eximir lo declarado; la genesis REAL19/20 lo midio
# (H9 de lanzadores en rojo solo en el hijo). Los defaults son copia exacta
# de las filas gobernadas del taller a esta fecha; si el taller las enmienda,
# estos defaults NO se tocan solos: divergen y se re-discuten en su slice.
WHITELIST_DEFAULT = {
    "WHITELIST_ANTI_HARDCODEO": '{"tgd_check_54.py": "el detector de las 12 clases: sus literales de regex/dominio son la firma del cazador, no rutas del entorno (ADR-069 CRIT-069-2, exención con motivo)", "tgd_battery.py": "payloads sintéticos de casos de prueba del juez embebidos como código-string: historia de evidencia, no literales del módulo (ADR-069)"}',
    "WHITELIST_ANTI_HARDCODEO_JS": '{"10_Frontend/gateway/session.mjs": "execFile powershell.exe deliberado para backup-diff del taller (adaptador de sistema, timeout acotado): el programa literal es la herramienta del adaptador", "10_Frontend/start.mjs": "lanzador del taller: spawns de apertura por plataforma (cmd.exe/open/xdg-open) son su funcion declarada; el programa literal es el sistema operativo, no un atajo"}',
}


def preparar_whitelist(conn, cur):
    """Asegura las filas whitelist del check 54 si faltan (idempotente)."""
    for lit, fuente in WHITELIST_DEFAULT.items():
        cur.execute("INSERT OR IGNORE INTO domain_literals VALUES (?,?)", (lit, fuente))

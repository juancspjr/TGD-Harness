#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_obs.py — Checks de observabilidad del taller (F22-I, ADR-038).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO lectura: estos checks
# son función pura del estado lógico; el veredicto lo firma tgd_validate).
# Autoriza: ADR-010 (SSoT), ADR-015 (raíz de confianza), ADR-033
# (auto-derivación), ADR-037 (enum 'usa'), ADR-038 (observabilidad).
# Implementa los 3 checks OBS (el validador los registra; viven aquí por el
# límite F13 de tgd_validate.py — mismo precedente que PREFLIGHT en
# tgd_preflight.py desde la fase 11).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C


def check_obs1_delivered_running(cur):
    """OBS-1 · DELIVERED == RUNNING (F22-I, ADR-038 §OBS-1): el diario
    deliverables registra cada ZIP entregado con su sha256 y el GSH que
    declara; el taller en ejecución debe coincidir con el ÚLTIMO ZIP
    registrado. Si difiere, ROJO con el detalle (qué ZIP, qué GSH declarado,
    qué GSH actual) — el hueco del 'ZIP perdido' queda cerrado: el taller
    SABE cuál es su último estado entregado y lo verifica. Fail-closed: sin
    la tabla o sin filas es ROJO (un taller que nunca registró entregas no
    es verificable; la primera entrega la siembra)."""
    conn = cur.connection
    if not C.tabla_existe(conn, "deliverables"):
        return False, ("tabla deliverables ausente — el diario de ZIPs entregados "
                       "nace con la migración V9 (ADR-038 §OBS-1); sin él el taller "
                       "no puede saber cuál es su último estado entregado (fail-closed)")
    fila = cur.execute("SELECT nombre, sha256, gsh, changeset_id FROM deliverables "
                       "ORDER BY id DESC LIMIT 1").fetchone()
    if fila is None:
        return False, ("deliverables vacío — ningún ZIP entregado registrado: la "
                       "primera entrega (empaquetado) siembra el diario; un taller "
                       "sin entregas verificables no pasa OBS-1 (fail-closed, "
                       "ADR-038 §OBS-1)")
    nombre, sha, gsh, cs = fila
    # F22-Q-V8.3 (N-4): VERDE sobre placeholder es falsa calma — el sha256
    # del entregable registrado debe ser hex-64 real (criterio 11: cero
    # placeholders en campos que un check lee: PENDIENTE_/TODO/#{).
    import re as _re
    if not _re.fullmatch(r"[0-9a-fA-F]{64}", str(sha or "")):
        return False, (f"OBS-1: sha256 del entregable '{nombre}' es placeholder "
                       f"({str(sha)[:24]}…) — el diario exige el hash real del "
                       "ZIP entregado; re-registrar la entrega con su sha256 "
                       "(tgd_package o la spec deliverable_upsert)")
    actual = cur.execute("SELECT value FROM ssot_meta WHERE "
                         "key='GLOBAL_STATE_HASH'").fetchone()[0]
    if gsh != actual:
        return False, (f"DELIVERED != RUNNING: el último ZIP registrado "
                       f"({nombre}, sha256 {sha[:12]}…) declara GSH {gsh[:12]}… "
                       f"y el taller en ejecución está en {actual[:12]}… — el "
                       "estado entregado y el vivo divergen: o se restauró desde "
                       "el ZIP (legítimo: re-registrar tras restore) o hay cambios "
                       "sin entregar (registrar la nueva entrega) — ADR-038 §OBS-1")
    return True, (f"delivered == running: último ZIP {nombre} (sha256 "
                  f"{sha[:12]}…) declara GSH {gsh[:12]}… == GSH del taller "
                  f"({cs} entregas registradas)")


def check_obs2_derivation_reality(cur):
    """OBS-2 · DERIVATION == REALITY (F22-I, ADR-038 §OBS-2): recomputa cada
    fuente de derivación contra el grafo real. (a) contracts.conexiones: cada
    import debe ser arista usa activa de su módulo (la derivación automática
    la mantiene; la discrepancia es el defecto del enum que F22-H halló —
    jamás vuelve a ser invisible). (b) graph_derivations: los nodos del
    detalle de cada fila deben existir en el grafo. Si difiere, ROJO con la
    fila exacta y la discrepancia."""
    conn = cur.connection
    if not C.tabla_existe(conn, "graph_derivations"):
        return False, ("tabla graph_derivations ausente — el diario de la "
                       "auto-derivación nace con ADR-033; sin él la derivación "
                       "no es auditable (fail-closed, ADR-038 §OBS-2)")
    problemas = []
    # (a) conexiones ↔ aristas usa activas
    faltan = []
    for ruta, conex in cur.execute("SELECT ruta_archivo, conexiones FROM "
                                   "contracts ORDER BY ruta_archivo").fetchall():
        base = ruta.split("/")[-1]
        for imp in (conex or "").split():
            hay = cur.execute(
                "SELECT COUNT(*) FROM dependencies WHERE "
                "COALESCE(estado,'active')='active' AND origen=? AND destino=? "
                "AND tipo_arista='usa'", (base, imp)).fetchone()[0]
            if not hay:
                faltan.append(f"{base} -usa-> {imp}")
    if faltan:
        problemas.append(f"CONEXIONES SIN ARISTA: {len(faltan)} de las conexiones "
                         f"de contracts no tienen arista usa activa (p. ej. "
                         f"{faltan[:3]}) — la derivación automática (ADR-033/037) "
                         "debió crearlas; su ausencia es drift del grafo")
    # (b) nodos del detalle del diario existen
    for fid, cs, detalle in cur.execute("SELECT id, changeset_id, detalle FROM "
                                        "graph_derivations ORDER BY id").fetchall():
        for tok in (detalle or "").split():
            nid = tok[4:] if tok.startswith("mod:") else (
                tok[5:] if tok.startswith("crit:") else None)
            if nid and not cur.execute(
                    "SELECT COUNT(*) FROM (SELECT id FROM processes UNION SELECT "
                    "id FROM stores UNION SELECT id FROM decisions UNION SELECT "
                    "id FROM entities) WHERE id=?", (nid,)).fetchone()[0]:
                problemas.append(f"graph_derivations #{fid} (changeset {cs}) "
                                 f"declara nodo {nid!r} que NO existe en el grafo")
    if problemas:
        return False, ("DERIVATION != REALITY: " + "; ".join(problemas[:4]))
    n_conex = sum(len((conex or "").split()) for (conex,) in cur.execute(
        "SELECT conexiones FROM contracts").fetchall())
    n_usa = cur.execute("SELECT COUNT(*) FROM dependencies WHERE "
                        "tipo_arista='usa' AND COALESCE(estado,'active')="
                        "'active'").fetchone()[0]
    n_filas = cur.execute("SELECT COUNT(*) FROM graph_derivations").fetchone()[0]
    return True, (f"derivation == reality: {n_conex} conexiones de contracts = "
                  f"{n_usa} aristas usa activas; {n_filas} filas del diario con "
                  "nodos existentes — el grafo derivado coincide con su fuente "
                  "(recomputado ahora, no confiado)")


def check_obs3_intent_success(cur):
    """OBS-3 · INTENT == SUCCESS (F22-I, ADR-038 §OBS-3): cada fila de
    graph_derivations declara aristas INTENTADAS; el conteo REAL se hace con
    SELECT COUNT(*) sobre el grafo (POST-commit), no con el rowcount de la
    sentencia. Si el intento supera lo real, la derivación falló en silencio
    — exactamente lo que el enum cerrado causó (15 intentadas vs 0 usa
    reales en #196). ROJO con la fila exacta."""
    conn = cur.connection
    if not C.tabla_existe(conn, "graph_derivations"):
        return False, ("tabla graph_derivations ausente (fail-closed, "
                       "ADR-038 §OBS-3)")
    import tgd_graph
    discrepancias = tgd_graph.verificar_postcommit(conn, None)
    if discrepancias:
        det = "; ".join(f"#{fid} (changeset {cs}): intentadas {intent} > "
                        f"reales {real}" for fid, cs, intent, real in discrepancias[:4])
        return False, (f"INTENT != SUCCESS: {len(discrepancias)} fila(s) del diario "
                       f"declaran más aristas de las que el grafo tiene ({det}) — "
                       "la derivación falló en silencio (el caso del enum cerrado "
                       "F22-H R9); ADR-038 §OBS-3")
    n = cur.execute("SELECT COUNT(*) FROM graph_derivations").fetchone()[0]
    return True, (f"intent == success: {n} fila(s) del diario verificadas "
                  "POST-commit (SELECT COUNT del grafo, no rowcount) — el conteo "
                  "declarado coincide con la realidad del grafo")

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


def _zip_manifest_gsh(ruta):
    """GSH declarado por el ZIP entregado; None si no es verificable."""
    import json as _json
    import zipfile
    try:
        with zipfile.ZipFile(ruta) as z:
            with z.open("taller/02_Base_Datos/STATE_MANIFEST.json") as f:
                d = _json.loads(f.read().decode("utf-8"))
        return (d.get("anclajes") or {}).get("global_state_hash")
    except (OSError, KeyError, ValueError, zipfile.BadZipFile):
        return None


def check_obs1_delivered_running(cur):
    """OBS-1 · la entrega registrada se ancla al ZIP REAL (ADR-038 §OBS-1).

    #105: el campo deliverables.gsh ya NO se auto-avanza en cada commit. El
    diario registra el ZIP que existe: su sha256 se recalcula y su GSH se lee
    del manifiesto del propio ZIP. Si el registro y el ZIP no cotejan, es ROJO
    (el registro miente). La distancia entre el ZIP entregado y el taller vivo
    se publica como DERIVA_ENTREGA: es una métrica, no un fallo. Fail-closed:
    sin tabla, sin filas, sin ZIP o sin manifiesto es ROJO."""
    from pathlib import Path
    conn = cur.connection
    if not C.tabla_existe(conn, "deliverables"):
        return False, ("tabla deliverables ausente — el diario de ZIPs entregados "
                       "nace con la migración V9 (ADR-038 §OBS-1); sin él el taller "
                       "no puede saber cuál es su último estado entregado (fail-closed); "
                       "APLICACION=NO_DERIVABLE; DENOMINADOR=NO_DERIVABLE")
    fila = cur.execute("SELECT nombre, sha256, gsh, changeset_id FROM deliverables "
                       "ORDER BY id DESC LIMIT 1").fetchone()
    if fila is None:
        return False, ("deliverables vacío — ningún ZIP entregado registrado: la "
                       "primera entrega (empaquetado) siembra el diario; un taller "
                       "sin entregas verificables no pasa OBS-1 (fail-closed, "
                       "ADR-038 §OBS-1); APLICACION=0/0; DENOMINADOR=0; "
                       "NO_APLICABLE_NO_PERMITIDO")
    nombre, sha, gsh, cs = fila
    medida_fallo = "; APLICACION=0/1; DENOMINADOR=1 (última entrega registrada)"
    import re as _re
    if not _re.fullmatch(r"[0-9a-fA-F]{64}", str(sha or "")):
        return False, (f"OBS-1: sha256 del entregable '{nombre}' es placeholder "
                       f"({str(sha)[:24]}…) — el diario exige el hash real del "
                       "ZIP entregado; re-registrar la entrega con su sha256"
                       + medida_fallo)
    raiz = Path(__file__).resolve().parents[2]
    ruta = None
    for base in (raiz, raiz / "entregas", raiz / "taller"):
        cand = base / str(nombre)
        if cand.is_file():
            ruta = cand
            break
    if ruta is None:
        return False, (f"OBS-1: el ZIP registrado '{nombre}' no existe en la raíz "
                       "de entregas — el diario apunta a un artefacto ausente; "
                       "fail-closed (no se puede verificar la entrega)" + medida_fallo)
    sha_real = C.file_sha256(ruta)
    if sha_real != str(sha).lower():
        return False, (f"OBS-1: sha256 del ZIP '{nombre}' no coincide — registro "
                       f"{str(sha)[:12]}… vs archivo {sha_real[:12]}…: el diario "
                       "no describe el artefacto que dice entregar" + medida_fallo)
    gsh_zip = _zip_manifest_gsh(ruta)
    if not gsh_zip:
        return False, (f"OBS-1: el ZIP '{nombre}' no tiene manifiesto legible "
                       "con anclajes.global_state_hash — entrega no verificable"
                       + medida_fallo)
    if gsh_zip != gsh:
        return False, (f"OBS-1: el registro declara GSH {str(gsh)[:12]}… pero el "
                       f"ZIP '{nombre}' declara {gsh_zip[:12]}… — el diario se "
                       "adelantó al artefacto (registro falso); re-registrar la "
                       "entrega real" + medida_fallo)
    actual = cur.execute("SELECT value FROM ssot_meta WHERE "
                         "key='GLOBAL_STATE_HASH'").fetchone()[0]
    max_cs = cur.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0]
    deriva = 0 if actual == gsh_zip else 1
    saltos = max(0, int(max_cs) - int(cs)) if cs is not None else None
    return True, (f"delivered ZIP {nombre} (sha256 {sha[:12]}…, GSH "
                  f"{gsh_zip[:12]}…); DERIVA_ENTREGA={deriva}"
                  + (f" (changesets desde la entrega: {saltos})" if saltos is not None else "")
                  + f"; running {actual[:12]}…; APLICACION=1/1; DENOMINADOR=1 "
                    "(última entrega registrada, ZIP+sha+GSH verificados ahora)")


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
    # (a) conexiones ? aristas usa activas: IGUALDAD EXACTA en ambos sentidos.
    esperadas = set()
    n_conex = 0
    for ruta, conex in cur.execute("SELECT ruta_archivo, conexiones FROM contracts").fetchall():
        base = ruta.split("/")[-1]
        n_conex += len((conex or "").split())
        for imp in (conex or "").split():
            esperadas.add((base, imp))
    reales = {(o, d) for o, d in cur.execute(
        "SELECT origen,destino FROM dependencies WHERE tipo_arista='usa' "
        "AND COALESCE(estado,'active')='active'")}
    faltan = sorted(esperadas - reales)
    sobran = sorted(reales - esperadas)
    if faltan:
        problemas.append(f"CONEXIONES SIN ARISTA: {len(faltan)} (p. ej. {faltan[:3]})")
    if sobran:
        problemas.append(f"ARISTAS USA SIN CONEXION: {len(sobran)} (p. ej. {sobran[:3]})")
    # (b) nodos del detalle del diario existen — F22-Q-V62 (1.7): union
    # precargada una vez (antes: una subquery UNION por token).
    nodos_existentes = {r[0] for r in cur.execute(
        "SELECT id FROM processes UNION SELECT id FROM stores UNION "
        "SELECT id FROM decisions UNION SELECT id FROM entities")}
    for fid, cs, detalle in cur.execute("SELECT id, changeset_id, detalle FROM "
                                        "graph_derivations ORDER BY id").fetchall():
        _toks = (detalle or "").split()
        # Legado truncado (#211, 91 modulos): un detalle de exactamente 2000
        # chars cortado a media palabra deja un token final parcial que NUNCA
        # fue declarado (mod:... sin .py). Se ignora SOLO ese resto final;
        # un fantasma en medio del detalle sigue contando (negativa en sandbox).
        if len(detalle or "") == 2000 and _toks and _toks[-1].startswith("mod:") \
                and not _toks[-1].endswith(".py"):
            _toks = _toks[:-1]
        for tok in _toks:
            nid = tok[4:] if tok.startswith("mod:") else (
                tok[5:] if tok.startswith("crit:") else None)
            if nid and nid not in nodos_existentes:
                problemas.append(f"graph_derivations #{fid} (changeset {cs}) "
                                 f"declara nodo {nid!r} que NO existe en el grafo")
    if problemas:
        return False, ("DERIVATION != REALITY: " + "; ".join(problemas[:4]))
    # n_conex ya acumulado en el primer barrido de contracts (1.7).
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

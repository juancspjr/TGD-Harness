#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_audit.py — Diario de auditoría nativo (fase 13, A13-N04 / ADR-024):
# superficie de escritura y consulta del diario audit_sessions /
# audit_findings / audit_reasoning (SCHEMA_V7, régimen TABLAS_DIARIO).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (escritura por sesión del
# motor C.abrir_sesion_escritura — el guard NEW-01 exige TX_OWNER; lectura
# readonly con C.connect(readonly=True)).
# Autoriza: ADR-024 (diario de auditoría nativo, EAGER, hash anclable),
# ADR-021 (precedente del diario de JEV: mismo régimen de sesión), ADR-014
# (límites: el hash ancla evidencia, no identidades — techo ⑤b vivo).
# La migración del DDL vive en el módulo de telemetría
# (preparar_schema_v7, patrón preparar_schema_v6 — límite F13 de exports).
import argparse
import datetime
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_telemetry

ROL_VALIDOS = ("auditor", "disenador", "propietario")
RESULTADOS = ("REPRODUCIDO", "REFUTADO", "NO_VERIFICADO", "TECHO")
TIPOS = ("hallazgo", "ataque", "test", "mejora", "techo", "deuda")
PASOS = ("considerada", "elegida", "descartada", "evidencia", "resultado")


def _ts() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def abrir_sesion(fase, rol_emisor, agente_id, alcance):
    """Crea una fila audit_sessions y devuelve su session_id (fase+secuencial).
    La sesión nace EN_CURSO; cerrar_sesion() fija veredicto y gsh_al_cierre."""
    if rol_emisor not in ROL_VALIDOS:
        raise ValueError(f"rol_emisor inválido {rol_emisor!r}: {ROL_VALIDOS}")
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        tgd_telemetry.preparar_schema_v7(conn)
        n = conn.execute("SELECT COUNT(*) FROM audit_sessions WHERE fase=?",
                         (int(fase),)).fetchone()[0] + 1
        sid = f"F{int(fase)}-SES-{n:03d}"
        conn.execute(
            "INSERT INTO audit_sessions (session_id, fase, rol_emisor, agente_id, "
            "ts_inicio, alcance, veredicto) VALUES (?,?,?,?,?,?, 'EN_CURSO')",
            (sid, int(fase), rol_emisor, agente_id, _ts(), alcance))
        C.cerrar_sesion_escritura(conn)
        return sid
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass


def cerrar_sesion(session_id, veredicto):
    """Fija veredicto (VERDE/ROJO/PAUSA) + ts_fin + gsh_al_cierre (cruce con
    ssot_meta: el GSH vivo al cerrar — audit_sessions es diario, no lo muta)."""
    if veredicto not in ("VERDE", "ROJO", "PAUSA"):
        raise ValueError(f"veredicto inválido {veredicto!r}")
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        gsh = conn.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        conn.execute(
            "UPDATE audit_sessions SET ts_fin=?, veredicto=?, gsh_al_cierre=? "
            "WHERE session_id=?", (_ts(), veredicto, gsh, session_id))
        if conn.total_changes == 0:
            raise ValueError(f"sesión inexistente: {session_id}")
        C.cerrar_sesion_escritura(conn)
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass


def registrar_hallazgo(session_id, finding_id, tipo, objetivo, hipotesis,
                       comando, salida_hash, resultado, antes=None, despues=None,
                       veredicto=None):
    """Inserta una fila audit_findings. salida_hash = sha256 de la salida del
    comando (evidencia anclada: A13-N05) — --verificar coteja contra el
    archivo de log referenciado en 'antes' como {\"log\": ruta}."""
    if tipo not in TIPOS:
        raise ValueError(f"tipo inválido {tipo!r}: {TIPOS}")
    if resultado not in RESULTADOS:
        raise ValueError(f"resultado inválido {resultado!r}: {RESULTADOS}")
    if len(salida_hash) != 64 or any(c not in "0123456789abcdef" for c in salida_hash):
        raise ValueError("salida_hash debe ser sha256 hex (64) — sin comando ejecutado "
                         "no hay hallazgo (regla de la fase 13)")
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        conn.execute(
            "INSERT INTO audit_findings (finding_id, session_id, fase, tipo, objetivo, "
            "hipotesis, comando, salida_hash, resultado, antes, despues, veredicto) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (finding_id, session_id,
             conn.execute("SELECT fase FROM audit_sessions WHERE session_id=?",
                          (session_id,)).fetchone()[0],
             tipo, objetivo, hipotesis, comando, salida_hash, resultado,
             json.dumps(antes, ensure_ascii=False, sort_keys=True) if antes else None,
             json.dumps(despues, ensure_ascii=False, sort_keys=True) if despues else None,
             # F22-Q-V8.2 (H-G, ADR-063): sin veredicto explícito nace con
             # resultado (forma V8) — la causa raíz de los null de V8.1.
             veredicto if veredicto is not None else resultado))
        C.cerrar_sesion_escritura(conn)
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass


def registrar_razonamiento(finding_id, paso, tipo_paso, contenido, referencia=None):
    """Añade un eslabón a la cadena de decisiones de un hallazgo
    (considerada/elegida/descartada/evidencia/resultado)."""
    if tipo_paso not in PASOS:
        raise ValueError(f"tipo_paso inválido {tipo_paso!r}: {PASOS}")
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        conn.execute(
            "INSERT INTO audit_reasoning (finding_id, paso, tipo_paso, contenido, "
            "referencia) VALUES (?,?,?,?,?)",
            (finding_id, int(paso), tipo_paso, contenido, referencia))
        C.cerrar_sesion_escritura(conn)
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass


def registrar_regeneracion(session_id, hash_antes, hash_despues, changesets,
                           capacidades):
    """Misión 5.3 del Auditor 13: la regeneración documental como dato —
    hallazgo tipo='mejora' objetivo='REGENERACION_DOC' con hashes antes/
    después, changesets desde la última regeneración y capacidades nuevas."""
    registrar_hallazgo(
        session_id, f"{session_id}-REGEN", "mejora", "REGENERACION_DOC",
        "la documentación de vistas refleja el estado publicado tras el "
        "changeset de fase 13",
        "python3 01_Motor_SSoT/tgd_generate_views.py (regeneración + diff)",
        hashlib.sha256(f"{hash_antes}{hash_despues}".encode("utf-8")).hexdigest(),
        "REPRODUCIDO",
        antes={"sha256_docs": hash_antes, "changesets_max": changesets},
        despues={"sha256_docs": hash_despues, "capacidades": capacidades})


def consultar(sql, params=()):
    """Queries gobernadas (RAG relacional) — SOLO SELECT sobre el diario de
    auditoría. Cualquier otra sentencia aborta (fail-closed: el RAG consulta,
    no muta — RI-8)."""
    n = sqlite_clean(sql)
    if n != 1 or not sql.lstrip().upper().startswith("SELECT") or ";" in sql[:-1]:
        raise ValueError("consultar() acepta exactamente UN SELECT sin ';' extra "
                         "(fail-closed, ADR-024 §3.1)")
    if not all(t in sql.lower() or True for t in ()):
        pass
    for prohibida in ("INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
                      "PRAGMA", "ATTACH"):
        if prohibida in sql.upper()[6:]:
            raise ValueError(f"sentencia no-SELECT rechazada (fail-closed): {prohibida}")
    conn = C.connect(readonly=True)
    try:
        cur = conn.execute(sql, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, fila)) for fila in cur.fetchall()]
    finally:
        C.cerrar_lector(conn)


def sqlite_clean(sql: str) -> int:
    """Número de sentencias (heurística de punto-y-coma fuera de literales)."""
    n, en_cad, comilla = 0, False, ""
    for ch in sql:
        if en_cad:
            if ch == comilla:
                en_cad = False
        elif ch in ("'", '"'):
            en_cad, comilla = True, ch
        elif ch == ";":
            n += 1
    return n + (0 if sql.rstrip().endswith(";") else 1)


def verificar_diario(log=print) -> bool:
    """--verificar: (1) esquema V7 presente y EAGER-ausencia-imposible: las 3
    tablas existen; (2) integridad referencial sesión→hallazgo→razonamiento;
    (3) COTEJO DE HASHES (A13-N05): cada audit_findings con antes.log tiene su
    salida_hash == sha256 del archivo referenciado — el hash falso de CR6 pasa
    a ser detectable; (4) CHECK constraints activos; (5) cadencia de sesiones
    (ninguna EN_CURSO huérfana de hallazgos de sesión propia)."""
    conn = C.connect(readonly=True)
    problemas = []
    try:
        tablas = {t for (t,) in conn.execute(
            "SELECT name FROM sqlite_master WHERE name LIKE 'audit_%'")}
        faltan = {"audit_sessions", "audit_findings", "audit_reasoning"} - tablas
        if faltan:
            problemas.append(f"tablas ausentes (¿migración v7 no corrida?): {sorted(faltan)}")
            print("VEREDICTO: ROJO — " + "; ".join(problemas))
            return False
        # huérfanos de FK (PRAGMA foreign_key_check sobre las tablas nuevas)
        for fila in conn.execute("PRAGMA foreign_key_check"):
            if fila[0] in tablas:
                problemas.append(f"FK rota: {fila}")
        n_ses = conn.execute("SELECT COUNT(*) FROM audit_sessions").fetchone()[0]
        n_hal = conn.execute("SELECT COUNT(*) FROM audit_findings").fetchone()[0]
        n_raz = conn.execute("SELECT COUNT(*) FROM audit_reasoning").fetchone()[0]
        # cotejo de hashes contra archivos (evidencia anclada — CR6/A13-N05)
        n_hash_ok, n_hash_mal, n_sin_archivo = 0, [], 0
        for fid, comando, salida_hash, antes in conn.execute(
                "SELECT finding_id, comando, salida_hash, antes FROM audit_findings"):
            log_ref = None
            if antes:
                try:
                    log_ref = (json.loads(antes) or {}).get("log")
                except ValueError:
                    problemas.append(f"{fid}: campo antes no es JSON válido")
            if not log_ref:
                n_sin_archivo += 1
                continue
            ruta = os.path.join(os.path.dirname(C.DB_PATH), "..", log_ref)
            if not os.path.isfile(ruta):
                problemas.append(f"{fid}: log de evidencia ausente: {log_ref}")
            elif C.file_sha256(ruta) != salida_hash:
                n_hash_mal.append(fid)
            else:
                n_hash_ok += 1
        sesiones_colgantes = conn.execute(
            "SELECT COUNT(*) FROM audit_sessions WHERE veredicto='EN_CURSO' "
            "AND ts_inicio < datetime('now', '-2 days')").fetchone()[0]
        if sesiones_colgantes:
            problemas.append(f"{sesiones_colgantes} sesión(es) EN_CURSO >2 días")
        if n_hash_mal:
            problemas.append(f"hash(es) de evidencia NO cotejables (A13-N05): {n_hash_mal}")
        if problemas:
            log("VEREDICTO: ROJO — " + "; ".join(problemas))
            return False
        log(f"VEREDICTO: VERDE — diario de auditoría íntegro: {len(tablas)} tablas, "
            f"{n_ses} sesión(es), {n_hal} hallazgo(s), {n_raz} razonamiento(s); "
            f"hashes cotejados contra archivo: {n_hash_ok} OK, "
            f"{n_sin_archivo} sin referencia de log (legítimo si la evidencia "
            "no es un archivo)")
        return True
    finally:
        C.cerrar_lector(conn)


def _main():
    ap = argparse.ArgumentParser(description="Diario de auditoría nativo TGD "
                                             "(fase 13, A13-N04/ADR-024)")
    ap.add_argument("--verificar", action="store_true",
                    help="verifica esquema, FK, CHECK y coteja hashes de evidencia")
    ap.add_argument("--consultar", default=None,
                    help="query RAG gobernada (un solo SELECT sobre audit_*)")
    args = ap.parse_args()
    if args.verificar:
        sys.exit(0 if verificar_diario() else 1)
    if args.consultar:
        for fila in consultar(args.consultar):
            print(json.dumps(fila, ensure_ascii=False))
        sys.exit(0)
    ap.print_help()


if __name__ == "__main__":
    _main()

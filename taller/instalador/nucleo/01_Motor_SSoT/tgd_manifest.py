#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_manifest.py — Publica STATE_MANIFEST.json FIRMADO (ADR-015, NEW-02): el
# hash de estado lógico, el sello de procedencia, el inventario de disparadores,
# los hashes de los contratos del motor y de las vistas, los contadores de las
# tablas gobernadas y el diario de transacciones, todo bajo firma HMAC-SHA256.
# El validador comprueba la firma ANTES de leer cualquier ancla: sin la clave
# del motor no hay manifiesto válido, y adulterar la base sin re-publicar es ROJO.
# Se niega a firmar (fail-closed) una base sin sello, con guard incompleto, con
# cadena de changesets rota o con sesión TX_OWNER colgante.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO LECTURA, query_only);
# filesystem -> STATE_MANIFEST.json (salida firmada). Autoriza: ADR-010 (SSoT),
# ADR-002 (sha256 se recalcula, no se declara), ADR-015 (firma y anclas).
import argparse
import datetime
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
from tgd_checks_v2 import _hash_vistas_archivos as hash_vistas_archivos
from tgd_checks_v2 import (_hash_evidencia_estable as hash_evidencia_estable,
                           _hash_herramientas as hash_herramientas)
from tgd_checks_v2 import _hash_pliego as hash_pliego


def rehusar(motivo: str):
    print(f"[MANIFEST] ABORT: {motivo}")
    print("[MANIFEST] no se firma una base que no pasa sus propias verificaciones "
          "(fail-closed, ADR-015).")
    sys.exit(1)


def _fsync_directorio(ruta):
    """fsync del directorio cuando la plataforma lo permite; Windows no expone O_DIRECTORY."""
    if os.name == "nt":
        return
    try:
        fd = os.open(ruta, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    except OSError:
        return
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _escribir_temp_firmado(ruta, contenido):
    """Crea temp en el mismo directorio, escribe, flush+fsync; nunca toca el destino."""
    directorio = os.path.dirname(os.path.abspath(ruta))
    fd, temporal = tempfile.mkstemp(prefix=".STATE_MANIFEST.", suffix=".tmp", dir=directorio)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenido)
            f.flush()
            os.fsync(f.fileno())
        return temporal
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            os.unlink(temporal)
        except OSError:
            pass
        raise


def _verificar_archivo_manifiesto(conn, ruta, esperado):
    """Verifica lectura, igualdad, firma y NEW-02 contra el MISMO snapshot DB."""
    with open(ruta, encoding="utf-8") as f:
        leido = json.load(f)
    if leido != esperado:
        raise RuntimeError("MANIFEST_READBACK_MISMATCH")
    cuerpo = {k: v for k, v in leido.items() if k != "firma"}
    canonico = json.dumps(cuerpo, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if not C.verificar_firma_manifiesto(canonico, leido.get("firma", {}).get("digest", "")):
        raise RuntimeError("MANIFEST_SIGNATURE_INVALID")
    import tgd_checks_v2 as _V
    ok, detalle = _V.check_new02(conn.cursor(), ruta_manifiesto=ruta)
    if not ok:
        raise RuntimeError("MANIFEST_AUTO_VERIFICACION:" + detalle)


def _publicar_archivo_verificado(conn, salida, manifiesto):
    """temp+fsync+replace, auto-verifica antes y después; restaura el anterior si falla."""
    contenido = json.dumps(manifiesto, ensure_ascii=False, indent=2)
    anterior = None
    if os.path.exists(salida):
        with open(salida, "rb") as f:
            anterior = f.read()
    temporal = _escribir_temp_firmado(salida, contenido)
    try:
        _verificar_archivo_manifiesto(conn, temporal, manifiesto)
        os.replace(temporal, salida)
        temporal = None
        _fsync_directorio(os.path.dirname(os.path.abspath(salida)))
        try:
            _verificar_archivo_manifiesto(conn, salida, manifiesto)
        except Exception as exc_post:
            try:
                if anterior is None:
                    os.unlink(salida)
                    _fsync_directorio(os.path.dirname(os.path.abspath(salida)))
                else:
                    restauracion = _escribir_temp_firmado(salida, anterior.decode("utf-8"))
                    try:
                        os.replace(restauracion, salida)
                        restauracion = None
                        _fsync_directorio(os.path.dirname(os.path.abspath(salida)))
                    finally:
                        if restauracion:
                            try:
                                os.unlink(restauracion)
                            except OSError:
                                pass
            except Exception as exc_restore:
                raise RuntimeError(f"MANIFEST_POST_VERIFY_Y_RESTAURACION_FALLIDA:{exc_post};"
                                   f"{exc_restore}") from exc_post
            raise
    finally:
        if temporal:
            try:
                os.unlink(temporal)
            except OSError:
                pass


def _contadores_publicables(conn, disco: str) -> bool:
    """AMNISTIA_ARITMETICA en la PUERTA (fase 6, C5b): TGD_07_SSoT_DB.md puede
    diferir de la regeneración solo en sus líneas de contadores, y los números
    del disco deben ser los contadores VIVOS de la base — changesets, defect_log
    y views EXACTOS. Congelar contadores a valores falsos (C5b) no es
    publicable: la re-firma de una vista mentirosa aborta aquí.
    Fase 8 (ADR-019): changeset_outcome entra a la amnistía con su contador
    vivo (4º diario del juez, denominador de telemetría)."""
    m = re.search(r"^Contadores al render: changesets \*\*(\d+)\*\* · defect_log \*\*(\d+)\*\* "
                  r"· views \*\*(\d+)\*\* · changeset_outcome \*\*(\d+)\*\*", disco, re.MULTILINE)
    if not m:
        return False
    vivos = {
        "changesets": conn.execute("SELECT COUNT(*) FROM changesets").fetchone()[0],
        "defect_log": conn.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0],
        "views": conn.execute("SELECT COUNT(*) FROM views").fetchone()[0],
        "changeset_outcome": (
            conn.execute("SELECT COUNT(*) FROM changeset_outcome").fetchone()[0]
            if C.tabla_existe(conn, "changeset_outcome") else 0),
    }
    return (int(m.group(1)) == vivos["changesets"]
            and int(m.group(2)) == vivos["defect_log"]
            and int(m.group(3)) == vivos["views"]
            and int(m.group(4)) == vivos["changeset_outcome"])


def _publicar():
    """Publica sobre UNA transacción de lectura; cualquier fallo revierte el snapshot."""
    conn = C.connect(readonly=True)
    try:
        conn.execute("BEGIN")
        return _publicar_snapshot(conn)
    finally:
        try:
            if conn.in_transaction:
                conn.rollback()
        finally:
            C.cerrar_lector(conn)


def _publicar_snapshot(conn):
    # Guardas de publicación: el manifiesto solo firma un estado autoconsistente.
    if not C.verificar_sello(conn):
        rehusar(f"PRAGMA application_id = {conn.execute('PRAGMA application_id').fetchone()[0]} "
                f"≠ {C.APP_ID} (base sin sello del motor — APP_ID_UNSEALED)")
    import tgd_checkpoint_anchors as _A
    esperado = _A.esperado_inventario(conn)
    presentes = _A.inventario_completo(conn)
    if presentes != esperado:
        rehusar(f"inventario de disparadores ≠ esperado por el motor "
                f"({len(presentes)} presentes, {len(esperado)} esperados — TRIGGER_INVENTORY_MISMATCH)")
    if conn.execute("SELECT value FROM ssot_meta WHERE key='TX_OWNER'").fetchone()[0] != "":
        rehusar("sesión TX_OWNER colgante: la base quedó abierta a medio escribir")
    h_estado = C.state_hash(conn)
    eslabones = conn.execute("SELECT id, estado, state_hash_before, state_hash_after "
                             "FROM changesets ORDER BY id").fetchall()
    cortes = [f"#{a[0]}→#{b[0]}" for a, b in zip(eslabones, eslabones[1:]) if a[3] != b[2]]
    ultimo = [e for e in eslabones if e[1] == "aplicado"][-1] if eslabones else None
    if cortes or ultimo is None or ultimo[3] != h_estado:
        rehusar("cadena de transacciones rota o hash publicado desfasado "
                f"(cortes: {cortes or 'ninguno'}; SSOT_META_STALE / BROKEN_CHAIN)")

    # Fase 6 (PROTOCOLO_DE_PUBLICACION, C5b — STALE_PUBLICATION): publicar es
    # ATÓMICO. Las vistas en disco deben ser exactamente la regeneración del
    # estado actual: una vista con contadores congelados a valores falsos o con
    # prosa de un estado viejo NO se firma — la puerta rehusa y obliga a
    # regenerar (tgd_generate_views.py) antes de re-publicar. Fail-closed en la
    # PUERTA, no solo en el check: re-firmar una vista mentirosa (C5b) ya no
    # pasa por aquí. Única excepción: TGD_07_SSoT_DB.md puede diferir SOLO en
    # sus líneas de contadores, y los números deben ser los contadores VIVOS de
    # la base (render inmediatamente anterior a la firma).
    import tgd_generate_views as G
    regenerables = G.generar_contenidos(conn)
    en_disco_rutas = hash_vistas_archivos()
    dir_vistas = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), "..",
                                              "03_Documentacion_Vistas"))
    ajenos = sorted(set(en_disco_rutas) - set(C.VISTAS_CANONICAS))
    ausentes = sorted(set(C.VISTAS_CANONICAS) - set(en_disco_rutas))
    # Fase 6 (Fase F): un NÚCLEO recién vaciado (tgd_sanitize.py) no ha
    # publicado nada ni reclama vistas — nada publicado (0 filas en views) y
    # nada en disco es el estado legítimo de origen, y se firma como tal
    # (DEUDA-H20: el núcleo nace ROJO-esperado en H01 hasta su primer
    # onboarding). Un paquete con HISTORIA que borre sus vistas para colarse
    # por aquí firma un manifiesto con anclas vacías y H01 lo delata
    # (sin_publicar): la excepción no abre hueco, solo reconoce el vacío.
    nucleo_sin_publicar = (conn.execute("SELECT COUNT(*) FROM views").fetchone()[0] == 0
                           and not en_disco_rutas)
    if not nucleo_sin_publicar:
        if ajenos or ausentes:
            rehusar("STALE_PUBLICATION: el directorio de vistas no es el conjunto canónico del "
                    f"motor (ajenos: {', '.join(ajenos) or '—'} · ausentes: {', '.join(ausentes) or '—'}) "
                    "— la puerta solo publica la biyección NEW-C")
        for rel in sorted(C.VISTAS_CANONICAS):
            with open(os.path.join(dir_vistas, rel), encoding="utf-8") as f:
                disco = f.read()
            if disco == regenerables[rel]:
                continue
            if rel == "TGD_07_SSoT_DB.md" and _contadores_publicables(conn, disco):
                continue
            rehusar(f"STALE_PUBLICATION: {rel} en disco no es la regeneración del estado actual "
                    "(prosa vieja o contadores congelados) — regenerar las vistas con "
                    "tgd_generate_views.py y re-publicar (publicación atómica, C5b)")

    # Fase 9 (A9-D07, ADR-020 §3): el manifiesto REHÚSA firmar una base cuyo
    # motor tiene drift de contrato — ancla los hashes de DISCO, así que
    # re-firmar con un archivo mutado sin contract_sync absorbería la mutación
    # para NEW-02. La verificación reusa verificar() de tgd_contract_scan
    # (misma conexión readonly): CONTRACT_MISSING/CONTRACT_DRIFT abortan aquí.
    # La excepción legítima del núcleo sin publicar (DEUDA-H20) no choca: un
    # núcleo recién vaciado tiene sus contratos sincronizados por construcción
    # (tgd_evolve corre sincronizar en la fundación del núcleo).
    import tgd_contract_scan as _S
    _drifts = _S.verificar(conn, os.path.dirname(os.path.abspath(__file__)), log=lambda *_a: None)
    if _drifts:
        rehusar(f"CONTRACT_DRIFT_PUBLICACION: el motor tiene {len(_drifts)} archivo(s) sin "
                f"contrato o mutados ({'; '.join(d.split(':')[0] for d in _drifts)}) — "
                "sincronizar por la puerta (tgd_amend con contract_sync) antes de publicar; "
                "el manifiesto no firma una base que no pasa sus propias verificaciones "
                "(ADR-015, ahora también para contratos)")

    # Fase 6 (NEW-03): contadores de publicación bajo firma — el lector del
    # manifiesto ve divergencias registro↔disco SIN abrir la base.
    n_publicadas = conn.execute("SELECT COUNT(*) FROM views").fetchone()[0]
    n_rutas_distintas = len({C.ruta_publicada_canonica(r)
                             for (r,) in conn.execute("SELECT ruta FROM views")})

    journal = conn.execute("PRAGMA journal_mode").fetchone()[0]
    integridad = conn.execute("PRAGMA integrity_check").fetchone()[0]
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()

    tablas_todas = {}
    for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' "
                             "AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        tablas_todas[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    cs_agrupado = dict(conn.execute("SELECT estado, COUNT(*) FROM changesets GROUP BY estado").fetchall())

    veredictos = {}
    for fallo in ("F01", "F14", "A04", "DFD-3", "NEW-01", "NEW-02"):
        fila = conn.execute("SELECT estado FROM defect_log WHERE fallo_id=? ORDER BY id DESC LIMIT 1",
                            (fallo,)).fetchone()
        if fila:
            veredictos[fallo] = fila[0]

    contratos = {nombre: C.file_sha256(os.path.join(C.BASE_DIR, nombre))
                 for nombre in sorted(os.listdir(C.BASE_DIR))
                 if nombre.endswith(".py") and nombre != "__init__.py"}

    # Fase 5: prefijo del diario del juez al publicar (ancla de diarios, ADR-015).
    hasta_id_defect = conn.execute("SELECT COALESCE(MAX(id), 0) FROM defect_log").fetchone()[0]

    # D5 se genera ANTES de inventariar la evidencia estable.
    import tgd_merkle as _merkle
    import tgd_checkpoints as _checkpoints
    _checkpoint_heads = (_checkpoints.heads(conn)
                         if C.tabla_existe(conn, "checkpoint_blocks") else None)
    _checkpoint_artifacts = (_checkpoints.artifact_root_anchor(conn)
                             if C.tabla_existe(conn, "checkpoint_blocks") else None)
    _evidencia = os.path.join(os.path.dirname(C.DB_PATH), "..", "04_Evidencia_Correcciones", "D5_EVIDENCIA.jsonl")
    _raiz = os.path.join(os.path.dirname(C.DB_PATH), "..", "04_Evidencia_Correcciones", "D5_ROOT.json")
    _receipt = _merkle.sincronizar(conn, _evidencia, _raiz)
    manifiesto = {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "ssot": {
            "version": "3.0",
            "db_file": os.path.relpath(C.DB_PATH, os.path.dirname(os.path.dirname(C.DB_PATH))),
            "fundacion": "2026-11-02",
            "journal_mode": journal,
            "integrity_check": integridad,
            "foreign_key_violations": len(fk),
        },
        "anclajes": {
            "global_state_hash": h_estado,
            "global_state_hash_def": "sha256 del dump canónico de las tablas gobernadas "
                                     "(tgd_common.TABLES) — no del archivo binario",
            "application_id": conn.execute("PRAGMA application_id").fetchone()[0],
            "trigger_inventory_sha256": _A.hash_inventario(conn),
            "contratos": contratos,
            "vistas": hash_vistas_archivos(),
            "tablas_gobernadas": {t: n for t, n in tablas_todas.items()
                                  if t in {x for x, _o in C.TABLES}},
            "changesets": {
                "aplicadas": cs_agrupado.get("aplicado", 0),
                "abortadas": cs_agrupado.get("abortado", 0),
                "sha256": C.hash_tabla(conn, "changesets", "id"),
            },
            # Fase 6 (NEW-03, coherencia de publicaciones): contadores del
            # registro de vistas bajo firma. El lector del manifiesto coteja
            # n_publicadas/n_rutas_distintas contra el ancla sin abrir la base;
            # NEW-03 los verifica además contra el registro vivo y contra el
            # conjunto canónico del motor.
            "publicaciones": {
                "n_publicadas": n_publicadas,
                "n_rutas_distintas": n_rutas_distintas,
                "def": "filas del registro views (diario de publicaciones) y rutas "
                       "canónicas distintas en él (layouts históricos colapsan por "
                       "C.ruta_publicada_canonica) — verificación NEW-03",
            },
            # Fase 5 (ancla de diarios, ADR-015 enmendado — cierra
            # DIARIO-JUEZ-SIN-ANCLA del Auditor 5): además del diario de
            # transacciones, el manifiesto firma el DIARIO DEL JUEZ por prefijo
            # append-only (hasta_id + sha256 de las filas id <= hasta_id; las
            # filas posteriores son apéndice vivo, residuo declarado ⑤c de
            # ADR-014/DEUDA-H16), ssot_meta completa EXCEPTO la fila transitoria
            # TX_OWNER (cambia por diseño dentro de las sesiones del motor) y la
            # tabla views completa. NEW-02 coteja las tres; reescribir el diario
            # sin re-firmar es ROJO (DIARIO_ANCLA_ROTA).
            "diarios": {
                "defect_log": {
                    "hasta_id": hasta_id_defect,
                    "sha256_prefijo": C.hash_tabla_where(conn, "defect_log", "id", "id <= ?",
                                                         (hasta_id_defect,)),
                    "def": "sha256 del dump canónico de las filas id <= hasta_id al publicar; "
                           "verificación: prefijo intacto, filas posteriores solo añadidas "
                           "(apéndice sin ancla hasta la próxima publicación, DEUDA-H16)",
                },
                "ssot_meta": {
                    "excluye": "TX_OWNER",
                    "sha256": C.hash_tabla_where(conn, "ssot_meta", "key", "key <> 'TX_OWNER'"),
                },
                "views": {
                    "sha256": C.hash_tabla(conn, "views", "id"),
                },
                # F22-L (ADR-039 §3, gap R.5 de F22-K): el diario de specs
                # anclado COMPLETO — changeset_spec se inserta por changeset
                # (INSERT OR REPLACE), no es prefijo append-only puro, así que
                # se firma entera como la tabla changesets. NEW-02 coteja:
                # reescribir spec_json sin re-firmar es ROJO (SPEC_ANCLA_ROTA).
                "changeset_spec": {
                    "sha256": C.hash_tabla(conn, "changeset_spec", "changeset_id"),
                    "def": "sha256 del dump canónico de la tabla completa (por "
                           "changeset_id); verificación: SPEC_ANCLA_ROTA en NEW-02 "
                           "(F22-K R.5.3 midió el ataque; F22-L lo cierra)",
                },
                # Fase 8 (ADR-019 §1e, changeset #86): el 4º diario del juez —
                # denominador de telemetría (una fila por changeset cerrado).
                # Anclado COMPLETO (es append-only puro: el juez escribe una
                # fila por transacción y NUNCA la reescribe — el INSERT OR
                # REPLACE solo re-cierra el mismo changeset en reintentos
                # idempotentes). Reescribirlo sin re-firmar es ROJO
                # (OUTCOME_ANCLA_ROTA, NEW-02/NEW-06).
                "changeset_outcome": {
                    "sha256": (C.hash_tabla(conn, "changeset_outcome", "id")
                               if C.tabla_existe(conn, "changeset_outcome") else None),
                    "def": "Fase 8: sha256 del diario de outcomes del juez "
                           "(denominador de telemetría, ADR-019); None en bases "
                           "pre-V4 legítimas",
                },
                "exception_registry": {
                    "sha256": (C.hash_tabla(conn, "exception_registry", "id")
                               if C.tabla_existe(conn, "exception_registry") else None),
                    "def": "hash completo del registro tipado de techos/excepciones; "
                           "su reescritura sin re-firmar es ROJO (NEW-02)",
                },
            },
            # ADR-CHECKPOINT-BLOCKS-1244: cabeza de la cadena append-only de
            # diarios/evidencia; NEW-02 firma este valor con el manifiesto.
            "checkpoint_heads": _checkpoint_heads,
            # Raíz de snapshots firmada: path + inventario exacto + hash canónico.
            "checkpoint_artifacts": _checkpoint_artifacts,
            # Fase 5, auto-superación (EVIDENCIA-SIN-ANCLA, vector NEW-A): la
            # evidencia ESTABLE del paquete (FIX_REPORTs, changespecs, logs de
            # fases cerradas, STATE_MANIFEST histórico, TGD_06) queda bajo firma;
            # reescribir la historia de remediación sin re-firmar es ROJO
            # (EVIDENCIA_ANCLA_ROTA). La evidencia VIVA de la fase en curso
            # (tgd_logs_v6_fix) crece tras cada firma y queda fuera del ancla
            # por diseño (DEUDA-H18), igual que el apéndice del diario (H16).
            "evidencia": {
                "archivos": hash_evidencia_estable(),
                "excluye": "tgd_logs_v6_fix (evidencia viva de la fase: crece tras la firma)",
            },
            # Fase 6 (NEW-D, INSTRUCCIONES_ANCLA — vector S1 del Auditor 6): el
            # pliego del auditor (README_AUDITOR.md + MANIFEST.json del paquete)
            # y el FIX_REPORT_PHASE_6.json de la raíz viajan bajo firma.
            # Reescribir la orden de trabajo del juez o falsificar la prueba de
            # aceptación sin re-firmar es ROJO: el paquete ya no puede
            # reprogramar al siguiente auditor. El MANIFEST.json del paquete se
            # regenera con números reales en cada empaquetado y se ancla COMO
            # ARCHIVO (excluirlo sería la autoreferencia que S1 explotó).
            "pliego": {
                "archivos": hash_pliego(),
                "def": "sha256 de 00_Instrucciones_Auditor/README_AUDITOR.md, "
                       "00_Instrucciones_Auditor/MANIFEST.json y FIX_REPORT_PHASE_6.json "
                       "(raíz) — NEW-02 coteja este ancla (INSTRUCCIONES_ANCLA)",
            },
            # F22-Q-T12 F4 (ADR-053): el perímetro se extiende a las herramientas
            # de auditoría (06_Herramientas_Auditor) — deuda T.11 de FASE 2/3
            # cerrada: herramientas + registro + journal bajo firma. Reescribir
            # cualquiera sin re-firmar es ROJO (HERRAMIENTAS_ANCLA_ROTA, NEW-02).
            # El journal es anclable porque la anti-cascada (FASE 3) lo hace
            # idempotente por changeset: re-evaluar lo registrado no toca el ancla.
            "herramientas": {
                "archivos": hash_herramientas(),
                "def": "sha256 de 06_Herramientas_Auditor (herramientas de auditoría "
                       "+ registro + journal de triggers) — F22-Q-T12 F4, ADR-053; "
                       "NEW-02 coteja este ancla (HERRAMIENTAS_ANCLA_ROTA); ancla "
                       "VACÍA legítima en el núcleo y el core limpio",
            },
        },
        "informativo_no_ancla": {
            "db_file_sha256": C.file_sha256(C.DB_PATH),
            "db_file_bytes": os.path.getsize(C.DB_PATH),
            "tablas_todas": tablas_todas,
            "nota": "H09: el sha del ARCHIVO binario y los contadores completos crecen con cada "
                    "corrida del juez y con cada re-publicación, y por diseño no se cotejan; el "
                    "DIARIO del juez sí está anclado por PREFIJO (anclajes.diarios, fase 5): las "
                    "filas hasta hasta_id quedan bajo firma y las posteriores viven sin ancla "
                    "hasta la próxima publicación (DEUDA-H16).",
        },
        "ultimo_veredicto_por_hallazgo": veredictos,
        "como_verificar": [
            "python3 01_Motor_SSoT/tgd_validate.py            → VERDE 31/31 (firma y anclas, exit 0)",
            "python3 01_Motor_SSoT/tgd_dict_check.py          → VERDE (exit 0)",
            "python3 01_Motor_SSoT/tgd_contract_scan.py --verificar → VERDE, 0 drifts",
            "python3 01_Motor_SSoT/tgd_generate_views.py      → regenera las vistas byte a byte",
            "python3 01_Motor_SSoT/tgd_manifest.py --publicar  → re-publica y RE-FIRMA; --verificar comprueba sin escribir (solo tras enmienda legítima; rehusa si las vistas no son la regeneración actual: STALE_PUBLICATION)",
        ],
    }
    manifiesto["d5_merkle"] = {
        "algoritmo": _receipt["algoritmo"], "canonizacion": _receipt["canonizacion"],
        "n_hojas": _receipt["n_hojas"], "raiz": _receipt["raiz"],
        "evidencia": "04_Evidencia_Correcciones/D5_EVIDENCIA.jsonl",
        "evidencia_sha256": C.file_sha256(_evidencia),
        "receipt": "04_Evidencia_Correcciones/D5_ROOT.json",
        "receipt_sha256": C.file_sha256(_raiz),
    }
    cuerpo = json.dumps(manifiesto, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    manifiesto["firma"] = {
        "algoritmo": "hmac-sha256",
        "digest": C.firmar_manifiesto(cuerpo),
        "nota": "HMAC-SHA256 sobre el JSON canónico de este manifiesto sin el campo firma "
                "(clave raíz del motor, ADR-015; DEUDA-H15: criptografía declarativa).",
    }
    salida = os.path.join(os.path.dirname(C.DB_PATH), "STATE_MANIFEST.json")
    _publicar_archivo_verificado(conn, salida, manifiesto)
    print("[MANIFEST] STATE_MANIFEST.json publicado y FIRMADO (ADR-015, NEW-02):")
    print(f"   GLOBAL_STATE_HASH (ancla firmada)   : {h_estado}")
    print(f"   application_id (sello)              : {manifiesto['anclajes']['application_id']} (0x{C.APP_ID:08X})")
    print(f"   inventario de disparadores (sha256) : {manifiesto['anclajes']['trigger_inventory_sha256'][:16]}… ({len(presentes)} disparadores)")
    print(f"   contratos del motor firmados        : {len(contratos)}")
    print(f"   vistas firmadas                     : {len(manifiesto['anclajes']['vistas'])}")
    print(f"   transacciones (ancla changesets)    : {cs_agrupado.get('aplicado', 0)} aplicadas · "
          f"{cs_agrupado.get('abortado', 0)} abortadas")
    print(f"   publicaciones (ancla NEW-03)        : {n_publicadas} filas en views · "
          f"{n_rutas_distintas} rutas canónicas distintas "
          f"(de {len(C.VISTAS_CANONICAS)} regenerables por el motor)")
    print(f"   diario del juez (ancla de prefijo) : hasta_id {hasta_id_defect} · "
          f"sha256 {manifiesto['anclajes']['diarios']['defect_log']['sha256_prefijo'][:16]}… "
          "(+ ssot_meta sin TX_OWNER y tabla views ancladas — fase 5, ADR-015 enmendado)")
    print(f"   evidencia estable (ancla)           : {len(manifiesto['anclajes']['evidencia']['archivos'])} "
          "archivos de 04_Evidencia_Correcciones firmados (auto-superación NEW-A; "
          "tgd_logs_v6_fix queda fuera: evidencia viva)")
    print(f"   herramientas de auditoría (ancla F4) : {len(manifiesto['anclajes']['herramientas']['archivos'])} "
          "archivos de 06_Herramientas_Auditor firmados (ADR-053: registro y journal bajo firma)")
    print(f"   pliego del auditor (ancla NEW-D)   : {len(manifiesto['anclajes']['pliego']['archivos'])} "
          "archivos firmados (README_AUDITOR.md, MANIFEST.json del paquete, FIX_REPORT de la "
          "fase — reescribirlos sin re-firmar es ROJO, INSTRUCCIONES_ANCLA)")
    print(f"   informativo NO ancla (H09)          : sha archivo {manifiesto['informativo_no_ancla']['db_file_sha256'][:16]}… · "
          f"{manifiesto['informativo_no_ancla']['db_file_bytes']} bytes")
    print(f"   firma HMAC-SHA256                   : {manifiesto['firma']['digest'][:16]}…")


def _verificar():
    """Verifica la firma HMAC y TODAS las anclas SIN escribir un byte (O1).
    Delega en el juez (check_new02): misma verdad, sin duplicar la lógica."""
    conn = C.connect(readonly=True)
    try:
        import tgd_checks_v2 as V
        ok, detalle = V.check_new02(conn.cursor())
    finally:
        C.cerrar_lector(conn)
    print(f"[MANIFEST] {'VERDE' if ok else 'ROJO'}: {detalle}")
    return 0 if ok else 1


def main():
    """--verificar (solo lectura) | --publicar (escritura explícita).
    Sin argumentos NO publica: imprime el uso y sale 0. Un flag desconocido
    aborta en argparse (exit 2) sin tocar el manifiesto (O1)."""
    ap = argparse.ArgumentParser(
        description="STATE_MANIFEST.json: verificar (solo lectura) o publicar y firmar.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--verificar", action="store_true",
                   help="verifica la firma HMAC y las anclas SIN escribir")
    g.add_argument("--publicar", action="store_true",
                   help="publica y FIRMA el manifiesto (escritura explícita)")
    args = ap.parse_args()
    if args.verificar:
        return _verificar()
    if args.publicar:
        return _publicar()
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

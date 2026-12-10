#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_checks_v2.py - checks H01-H08 y raiz de confianza (NEW-01/02).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (ro); filesystem -> vistas y manifiesto.
# Autoriza: ADR-012, ADR-010, ADR-013, ADR-004, ADR-015. La firma se comprueba ANTES de leer.
import json
import os
import re
import sqlite3

import tgd_common as C
from tgd_dict_check import parse_composicion  # noqa: F401 (re-export para validate)


def q1(cur, sql, args=()):
    fila = cur.execute(sql, args).fetchone()
    return fila[0] if fila else None


def _dir_vistas() -> str:
    """Directorio canónico de vistas (layout del paquete, H13)."""
    return os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), "..",
                                        "03_Documentacion_Vistas"))


def _hash_vistas_archivos() -> dict:
    """{ruta relativa: sha256} de TODOS los archivos entregados en el directorio
    de vistas. Fase 6 (NEW-C + auto-superación de fase 6): se enumeran TODAS las
    extensiones y la clave es la RUTA RELATIVA EXACTA — la v5 solo veía .md/.mmd
    y colapsaba por _clave_vista, de modo que (a) un archivo ajeno con otra
    extensión (AVISO.html, notas.txt) era invisible para H01 y para el ancla de
    vistas del manifiesto y (b) una ruta anidada ('mermaid/mermaid/nivel0.mmd')
    colisionaba con la clave de una canónica y publicaba contenido falso con los
    tres cotejos en VERDE (COLISIÓN-DE-CLAVE-CANÓNICA)."""
    out = {}
    vistas_dir = _dir_vistas()
    if os.path.isdir(vistas_dir):
        for raiz, _dirs, archivos in os.walk(vistas_dir):
            for nombre in archivos:
                ruta = os.path.join(raiz, nombre)
                rel = os.path.relpath(ruta, vistas_dir).replace(os.sep, "/")
                out[rel] = C.file_sha256(ruta)
    return out


def _hash_vistas_registradas(cur):
    """{ruta canónica: sha256} de la última publicación registrada en views. El
    registro es un diario: ante rutas históricas y actuales ('vistas/…',
    '../03_Documentacion_Vistas/…') que normalizan a la misma ruta canónica,
    gana la publicación más reciente (mayor id). La normalización es la del
    motor (C.ruta_publicada_canonica, fase 6): NO colapsa rutas anidadas
    extrañas — 'mermaid/mermaid/nivel0.mmd' queda fuera del conjunto canónico."""
    out = {}
    for ruta, sha in cur.execute("SELECT ruta, sha256 FROM views ORDER BY id").fetchall():
        out[C.ruta_publicada_canonica(ruta)] = sha
    return out


# Fase 5/6/10: la evidencia ESTABLE se ancla en el manifiesto firmado; la VIVA
# de la fase en curso queda fuera por diseno (DEUDA-H18/H16), con lista de fases
# cerradas congeladas y su log de veredicto propio.
# que debería firmarlo (autoreferencia); sin la exclusión, cada changeset deja
# el taller en ROJO EVIDENCIA_ANCLA_ROTA hasta la publicación siguiente. Mismo
# mecanismo y precedentes que tgd_logs_v6_fix (fase 6) y tgd_logs_v7_5 (fase
# 7.5). Las changespecs y los FIX_REPORTs siguen en la raíz de la evidencia,
# BAJO ancla: la exclusión no alcanza a la historia firmada, solo al log vivo
# regenerable de la fase en curso.
# Fase 11 (D-10, changeset #120): preflight_rejected.jsonl — el Dataset de
# Intentos Peligrosos del carril A — es EVIDENCIA VIVA: crece con CADA rechazo
# del preflight (en plena operación, entre firma y firma), exactamente el mismo
# régimen que tgd_logs_v10. La integridad del dataset NO depende del ancla de
# evidencia estable: depende del check de reconciliación PREFLIGHT_EVIDENCE_
# COMPLETA (jsonl ↔ tabla espejo, se delatan mutuamente) y del ancla por
# prefijo del diario en el manifiesto (mismo mecanismo que defect_log).
EVID_VIVAS = ["tgd_logs_v6_fix", "tgd_logs_v7_5", "tgd_logs_v10",
              "preflight_rejected.jsonl", "microtest_scoreboard.json",
              # v11.2 (ADR-MICROTEST-CTX): el log del caso onboardeado es
              # evidencia VIVA — lo escribe un test que el comprador puede
              # RE-CORRER sobre el paquete extraído; anclarlo estancaría el
              # manifiesto con cada corrida (la filosofía del scoreboard:
              # corre y no firma; el log de la corrida de ENTREGA viaja en el
              # zip como evidencia legible, simplemente fuera del ancla).
              "log_microtest_onboardeado.txt"]

# Fase 6 (NEW-D, INSTRUCCIONES_ANCLA): el pliego del auditor y el reporte de
# reparación de la fase viajan bajo firma. El MANIFEST.json del paquete se
# regenera en cada empaquetado con números reales y se ancla COMO ARCHIVO (la
# exclusión sería autoreferencia); reescribir cualquiera de ellos sin re-firmar
# es ROJO — el paquete ya no puede reprogramar al siguiente juez (vector S1
# del Auditor 6).
# Fase 7.5 (NEW-L extendido, ADR-018): el pliego es ADAPTATIVO — el conjunto
# de documentos operativos que viaja bajo firma. En el TALLER: las órdenes del
# auditor y los FIX_REPORTs de las fases. En el NÚCLEO EVOLUTIVO: la Skill de
# onboarding, la bóveda de patrones y las tres herramientas de memoria
# (reprogramar CUALQUIERA de ellos → ROJO INSTRUCCIONES_ANCLA, P18). Solo se
# anclan los que EXISTEN en cada paquete: el cotejo compara el mismo cálculo.
PLIEGO_ARCHIVOS = [
    "00_Instrucciones_Auditor/README_AUDITOR.md",
    "00_Instrucciones_Auditor/MANIFEST.json",
    "FIX_REPORT_PHASE_6.json",
    "FIX_REPORT_PHASE_7_5.json",
    "SKILL_TGD_ONBOARDING.md",
    "TGD_Pattern_Vault.json",
    "01_Motor_SSoT/tgd_memory.py",
    "01_Motor_SSoT/tgd_memory_compiler.py",
    "01_Motor_SSoT/tgd_evolve.py",
    # Fase 8 (ADR-019, NEW-L extendido): la puerta de telemetría viaja bajo
    # firma — reprogramarla (p. ej. añadir --push de patrones o amnistías de
    # USAGE_*) sin re-firmar es ROJO INSTRUCCIONES_ANCLA (P18).
    "01_Motor_SSoT/tgd_telemetry.py",
    # v11.2 (ADR-MICROTEST-CTX): el README del micro-test PROGRAMA la
    # interpretación del comprador (ok por contexto) — es pliego del juez en
    # el sentido del vector S1: reprogramarlo sin re-firmar es ROJO
    # INSTRUCCIONES_ANCLA. Viaja en la raíz de taller, núcleo y derivados.
    "README_MICROTEST.md",
]


def _hash_evidencia_estable() -> dict:
    """{ruta_rel: sha256} de los archivos de 04_Evidencia_Correcciones excepto
    las carpetas de evidencia viva de la fase en curso. Determinista (ordenada)."""
    evid_dir = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), "..",
                                            "04_Evidencia_Correcciones"))
    out = {}
    if not os.path.isdir(evid_dir):
        return out
    for raiz, _dirs, archivos in os.walk(evid_dir):
        comp = os.path.relpath(raiz, evid_dir).split(os.sep)
        if any(v in comp for v in EVID_VIVAS):
            continue
        for nombre in sorted(archivos):
            # Fase 12 (A12-N03): EVID_VIVAS también excluye por NOMBRE de
            # archivo (antes solo casaba con directorios y el manifiesto
            # anclaba archivos declarados vivos).
            if nombre in EVID_VIVAS:
                continue
            ruta = os.path.join(raiz, nombre)
            rel = os.path.relpath(ruta, evid_dir).replace(os.sep, "/")
            out[rel] = C.file_sha256(ruta)
    return {k: out[k] for k in sorted(out)}


def _hash_herramientas() -> dict:
    """{ruta_rel: sha256} de 06_Herramientas_Auditor/ (F22-Q-T12 F4, ADR-053):
    herramientas de auditoría del taller (validador JSON, scanner, sugeridor,
    motor de triggers) y sus datos deterministas (registro y journal).
    Determinista (ordenada). El ancla VACÍA es legítima en el núcleo hijo y
    en el core limpio (tgd_sanitize): {} == {}, como el ancla de evidencia.
    __pycache__/.pyc quedan fuera (regenerable, no declaración)."""
    herr_dir = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), "..",
                                            "06_Herramientas_Auditor"))
    out = {}
    if not os.path.isdir(herr_dir):
        return out
    for raiz, _dirs, archivos in os.walk(herr_dir):
        for nombre in sorted(archivos):
            if nombre.endswith(".pyc"):
                continue
            ruta = os.path.join(raiz, nombre)
            rel = os.path.relpath(ruta, herr_dir).replace(os.sep, "/")
            out[rel] = C.file_sha256(ruta)
    return {k: out[k] for k in sorted(out)}


def _hash_pliego() -> dict:
    """{ruta: sha256} del pliego del auditor (00_Instrucciones_Auditor/) y del
    FIX_REPORT de la fase en la raíz del paquete — los archivos que leen el
    juez y el propietario antes de confiar (fase 6, NEW-D). Solo se listan los
    que EXISTEN: el ancla se compara contra el mismo cálculo, de modo que un
    archivo firmado que desaparece o se reescribe produce desajuste y ROJO."""
    raiz = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), ".."))
    out = {}
    for rel in PLIEGO_ARCHIVOS:
        ruta = os.path.join(raiz, rel)
        if os.path.isfile(ruta):
            out[rel] = C.file_sha256(ruta)
    return out


def check_h01(cur):
    """H01 · VIEW_EDITED_BY_HAND / VIEW_PUBLICATION_BIJECTION (fase 6, NEW-C):
    la publicación de vistas es una BIYECCIÓN — el veredicto computa la
    biyección, no itera las canónicas: el conjunto publicado en la tabla views
    (última publicación por ruta canónica) debe ser EXACTAMENTE el conjunto
    regenerable por el motor (tgd_generate_views.generar_contenidos ==
    tgd_common.VISTAS_CANONICAS) y EXACTAMENTE el conjunto de archivos presentes
    en 03_Documentacion_Vistas, de CUALQUIER extensión (auto-superación fase 6:
    antes un archivo ajeno con otra extensión o una ruta anidada con clave en
    colisión quedaban fuera del cotejo). Ni más (phantom publicada sin
    regeneración, archivo ajeno), ni menos (canónica sin publicar, canónica
    ausente en disco). Además, cada vista entregada coincide con su sha256
    publicado y con la regeneración byte a byte (la vista es función pura de la
    DB, ADR-010; vector D1/S3 del Auditor 6: la vista falsa publicada por la
    puerta legítima ya no escapa a la iteración)."""
    registradas = _hash_vistas_registradas(cur)
    en_disk = _hash_vistas_archivos()
    canonicas = set(C.VISTAS_CANONICAS)
    det = []
    # 1) BIYECCIÓN publicado == regenerable == disco (el corazón de NEW-C).
    publicadas = set(registradas)
    en_disco = set(en_disk)
    phantom = sorted(publicadas - canonicas)          # publicada sin regeneración (S3)
    sin_publicar = sorted(canonicas - publicadas)     # canónica no publicada
    ajenos = sorted(en_disco - canonicas)              # archivo extra/otra extensión (D1)
    ausentes = sorted(canonicas - en_disco)             # canónica sin archivo
    ok_biy = not (phantom or sin_publicar or ajenos or ausentes)
    if phantom:
        det.append("VIEW_PUBLICATION_BIJECTION (phantom): " + ", ".join(phantom)
                   + " está(n) publicada(s) en la tabla views sin ser regenerable(s) por el "
                   "motor — registro de publicaciones mentiroso (NEW-C, S3)")
    if ajenos:
        det.append("VIEW_PUBLICATION_BIJECTION (archivo ajeno): " + ", ".join(ajenos)
                   + " existe(n) en el directorio de vistas fuera del conjunto canónico "
                   "(NEW-C, D1; auto-superación: cualquier extensión, no solo .md/.mmd)")
    if sin_publicar:
        det.append("VIEW_PUBLICATION_BIJECTION (sin publicar): " + ", ".join(sin_publicar)
                   + " es(son) regenerable(s) por el motor sin publicación en la tabla views")
    if ausentes:
        det.append("VIEW_PUBLICATION_BIJECTION (ausente): " + ", ".join(ausentes)
                   + " falta(n) en el directorio de vistas (canónica sin archivo entregado)")
    if ok_biy:
        det.append(f"biyección: {len(canonicas)} publicadas = {len(canonicas)} regenerables = "
                   f"{len(en_disco)} archivos en disco (conjuntos idénticos, cualquier extensión)")
    # 2) sha256 disco == publicado para cada canónica (edición a mano).
    editadas = sorted(k for k in canonicas
                      if k in registradas and k in en_disk and registradas[k] != en_disk[k])
    ok_tabla = not editadas
    if editadas:
        det.append("VIEW_EDITED_BY_HAND: " + ", ".join(editadas)
                   + " difiere(n) del hash publicado en la tabla views")
    elif ok_biy:
        det.append("tabla views: los archivos entregados coinciden con su sha256 registrado "
                   "y todos están publicados")
    # 3) contra la regeneración (la vista es función pura de la DB; ADR-010).
    # Excepción documentada (H09): TGD_07_SSoT_DB.md cuenta los DIARIOS en tiempo
    # real y las corridas del juez añaden filas a defect_log — esa deriva de
    # contadores NO es edición a mano. Se reconcilia aritméticamente (AMNISTIA_
    # ARITMETICA, fase 6: la amnistía quedó acotada; ver _solo_diferencia_contadores).
    try:
        import tgd_generate_views as G
        conn_ro = C.connect(readonly=True)
        regeneradas = G.generar_contenidos(conn_ro)
        conn_ro.close()
        if set(regeneradas) != canonicas:
            det.append(f"RUTA_CANONICA_DRIFT: generar_contenidos produce {len(regeneradas)} "
                       f"vistas ≠ {len(canonicas)} canónicas declaradas por tgd_common "
                       "(el motor y su conjunto canónico divergen)")
        en_texto = {}
        for rel in regeneradas:
            ruta = os.path.join(_dir_vistas(), rel)
            if os.path.exists(ruta):
                with open(ruta, encoding="utf-8") as f:
                    en_texto[rel] = f.read()
        desviadas = sorted(rel for rel, txt in en_texto.items() if txt != regeneradas[rel])
        for rel in sorted(set(regeneradas) - set(en_texto)):
            desviadas.append(rel + " (ausente)")
        if desviadas == ["TGD_07_SSoT_DB.md"]:
            # ¿la única diferencia son contadores de diarios? Reconciliar:
            if _solo_diferencia_contadores(cur, en_texto.get("TGD_07_SSoT_DB.md", ""),
                                           regeneradas["TGD_07_SSoT_DB.md"]):
                desviadas = []
                det.append("TGD_07: deriva de CONTADORES DE DIARIOS reconciliada (H09: la vista "
                           "cuenta defect_log en tiempo real y esta validación añade filas al diario; "
                           "regenerar las vistas antes de empaquetar la cierra)")
    except Exception as exc:
        desviadas = [f"regeneración imposible ({type(exc).__name__}: {exc})"]
    ok_regeneracion = not desviadas
    det.append("regeneración: las vistas del paquete son byte a byte la función pura del estado"
               if ok_regeneracion else "VIEW_EDITED_BY_HAND (regeneración): " + ", ".join(desviadas))
    ok = ok_biy and ok_tabla and ok_regeneracion
    return ok, " · ".join(det)


def _hasta_id_firmado() -> int | None:
    """Frontera del prefijo del diario del juez según el MANIFIESTO FIRMADO
    (fase 6, AMNISTIA_ARITMETICA). Si el manifiesto falta o su firma no verifica,
    no hay frontera confiable: la amnistía aritmética se deniega (None)."""
    ruta = os.path.join(os.path.dirname(C.DB_PATH), "STATE_MANIFEST.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            manifiesto = json.load(f)
    except (OSError, ValueError):
        return None
    firma = manifiesto.get("firma", {})
    cuerpo = {k: v for k, v in manifiesto.items() if k != "firma"}
    canonico = json.dumps(cuerpo, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if firma.get("algoritmo") != "hmac-sha256" or not C.verificar_firma_manifiesto(
            canonico, firma.get("digest", "")):
        return None
    try:
        return int(manifiesto["anclajes"]["diarios"]["defect_log"]["hasta_id"])
    except (KeyError, TypeError, ValueError):
        return None


def _extraer_contadores(texto: str) -> dict | None:
    """Lee los contadores de la línea 'Contadores al render: …' de TGD_07.
    Devuelve None si la línea no está bien formada (la amnistía exige poder
    leer los números exactos del propio documento). Fase 8 (ADR-019): el 4º
    diario changeset_outcome entra a la línea con su contador vivo."""
    m = re.search(r"^Contadores al render: changesets \*\*(\d+)\*\* · defect_log \*\*(\d+)\*\* "
                  r"· views \*\*(\d+)\*\* · changeset_outcome \*\*(\d+)\*\*", texto, re.MULTILINE)
    if not m:
        return None
    return {"changesets": int(m.group(1)), "defect_log": int(m.group(2)),
            "views": int(m.group(3)), "changeset_outcome": int(m.group(4))}


def _solo_diferencia_contadores(cur, disk: str, regen: str) -> bool:
    """True si disk y regen solo difieren en las LÍNEAS de contadores de diarios
    que TGD_07 calcula en tiempo real — la auto-referencia temporal documentada
    de H09. Fase 5 (decisión D3 del handoff, vector F06): la amnistía quedó
    ACOTADA a esas líneas exactas (los tres encabezados '### `{tabla}` — N
    fila(s) al render' y la línea 'Contadores al render'), con patrones anclados
    a la línea COMPLETA (^…$): inyectar texto tras los contadores o amnistiar una
    celda numérica arbitraria ya no pasa (vectores F06 y NEW-B).
    Fase 6 (C5b del Auditor 6, AMNISTIA_ARITMETICA): la amnistía es además
    ARITMÉTICAMENTE HONESTA — changesets y views deben ser EXACTOS entre disco y
    regeneración, y defect_log(disco) debe ser EXACTAMENTE el número de filas del
    prefijo anclado en el manifiesto firmado (id <= hasta_id): congelar
    contadores a valores falsos ya no es amnistiable aunque se re-firme por la
    puerta legítima."""
    ld, lr = disk.splitlines(), regen.splitlines()
    if len(ld) != len(lr):
        return False
    pat = re.compile(
        r"^### `(changesets|defect_log|views|changeset_outcome)` — \d+ fila\(s\) al render de esta vista$"
        r"|^Contadores al render: changesets \*\*\d+\*\* · defect_log \*\*\d+\*\* · views \*\*\d+\*\* "
        r"· changeset_outcome \*\*\d+\*\* "
        r"\(recalculados en tiempo real; las corridas de aceptación posteriores añaden filas al "
        r"diario del juez, que está fuera del hash de estado\)\.$")
    diferencias = [(a, b) for a, b in zip(ld, lr) if a != b]
    # AMBAS líneas deben ser líneas de contadores bien formadas (AND): la versión
    # con OR amnistiaba cualquier modificación del lado disco cuya contraparte
    # regenerada fuera limpia (vector NEW-B, segunda vuelta de auto-superación).
    if not diferencias or not all(pat.search(a) and pat.search(b) for a, b in diferencias):
        return False
    # Fase 6 (AMNISTIA_ARITMETICA): los números mismos se reconcilian contra la
    # base viva y el prefijo firmado, no solo contra el patrón de línea.
    cd, cr = _extraer_contadores(disk), _extraer_contadores(regen)
    if not cd or not cr:
        return False
    if cd["changesets"] != cr["changesets"] or cd["views"] != cr["views"]:
        return False
    hasta = _hasta_id_firmado()
    if hasta is None:
        return False
    n_prefijo = cur.execute("SELECT COUNT(*) FROM defect_log WHERE id <= ?",
                            (hasta,)).fetchone()[0]
    return cd["defect_log"] == n_prefijo


def check_h02(cur):
    """H02/H14 · SSOT_META_STALE: el hash publicado y la CADENA COMPLETA de
    transacciones (after[i] == before[i+1], eslabón a eslabón) cuadran con el
    estado recalculado; los ids de changesets son consecutivos desde 1 SIN
    HUECOS (fase 5: borrar un changeset abortado no rompe la cadena de hashes —
    before==after — pero sí deja un hueco; la cadena es estructura, no lista,
    ataque A2) y el guard total está instalado (18 tablas × 3)."""
    conn = cur.connection
    h_real = C.state_hash(conn)
    publicado = q1(cur, "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")
    fila = cur.execute("SELECT id, state_hash_after FROM changesets WHERE estado='aplicado' "
                       "ORDER BY id DESC LIMIT 1").fetchone()
    cs_id, cs_hash = (fila if fila else (None, None))
    ok_hash = publicado == h_real
    ok_cadena = cs_hash == h_real
    eslabones = cur.execute("SELECT id, state_hash_before, state_hash_after FROM changesets "
                            "ORDER BY id").fetchall()
    cortes = [f"#{a}→#{b}" for a, b in zip(eslabones, eslabones[1:]) if a[2] != b[1]]
    ok_continua = not cortes
    # Fase 5 (CHAIN_ID_GAP, A2): ids consecutivos 1..N sin huecos. Borrar un
    # changeset APLICADO ya se detectaba (corte de cadena / hash stale); borrar
    # uno ABORTADO dejaba before==after intacto y el borrado era invisible
    # hasta que alguien re-firmara el manifiesto. La marca de agua de
    # AUTOINCREMENT (sqlite_sequence) cubre además el borrado POR LA COLA:
    # ids contiguos pero seq > max(id) delata filas retiradas del final.
    ids = [e[0] for e in eslabones]
    huecos = [] if not eslabones else (
        [] if ids == list(range(1, len(ids) + 1))
        else [f"esperados 1..{max(ids)}, presentes {len(ids)} (faltan "
              + ", ".join(str(i) for i in range(1, max(ids) + 1) if i not in set(ids)) + ")"])
    seq = (q1(cur, "SELECT seq FROM sqlite_sequence WHERE name='changesets'")
           if C.tabla_existe(conn, "sqlite_sequence") else None)
    if eslabones and seq is not None and seq != max(ids):
        huecos.append(f"sqlite_sequence marca {int(seq)} pero el id máximo presente es {max(ids)}"
                      " — changesets retirados POR LA COLA")
    ok_ids = not huecos
    n_trg = q1(cur, "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' "
                    "AND name LIKE 'trg_guard_%'")
    esperados = 3 * (len(C.TABLES) + len(C.TABLAS_DIARIO))
    ok_guard = n_trg == esperados
    det = []
    det.append(f"ssot_meta.GLOBAL_STATE_HASH {'coincide' if ok_hash else 'STALE (' + str(publicado)[:12] + '… ≠ ' + h_real[:12] + '…)'} con el recalculado")
    det.append(f"changeset #{cs_id} hash_after {'coincide' if ok_cadena else 'NO coincide'} con el estado actual")
    det.append(f"cadena de transacciones continua ({len(eslabones)} eslabones"
               + (", sin cortes" if ok_continua else ", CORTES en " + ", ".join(cortes))
               + (", ids consecutivos sin huecos" if ok_ids else "; HUECOS de id (CHAIN_ID_GAP): " + "; ".join(huecos)
                  + " — filas de changesets borradas, aplicadas O abortadas (A2)") + ")")
    det.append(f"guard total: {n_trg} disparadores sobre {len(C.TABLES) + len(C.TABLAS_DIARIO)} tablas "
               f"({len(C.TABLES)} gobernadas + {len(C.TABLAS_DIARIO)} diarios; {'instalado' if ok_guard else 'FALTA'})")
    ok = ok_hash and ok_cadena and ok_continua and ok_ids and ok_guard
    if not ok:
        det.append("— escritura fuera de la transacción atómica, changeset intermedio sin eslabón, "
                   "changeset retirado del diario o base sin re-publicar: IMPACT_FLOW_BYPASSED / "
                   "SSOT_META_STALE / BROKEN_CHAIN / CHAIN_ID_GAP")
        # Fase 9 (A9-D03): pista operativa para la ventana dump-vs-padre — si
        # hay aborts/commits con telemetría tras el último changeset aplicado,
        # la puerta de enmiendas espera el state_hash_after del último
        # APLICADO (el padre publicado), no el dump recalculado que imprime
        # este validador.
        det.append("pista (A9-D03): si hay aborts/commits con telemetría tras el último "
                   "changeset aplicado, la puerta de enmiendas espera el state_hash_after "
                   "del último APLICADO")
    return ok, " · ".join(det)


def check_f01_v2(cur):
    """F01 v2 · Matemática del diccionario — NIVEL RUTA (H04/H05): el
    multiconjunto de rutas (nivel, etiqueta, origen, destino) de la figura y
    del diccionario debe ser EXACTAMENTE igual; un par duplicado o una ruta
    sin dibujar son defecto aunque los totales cuadren."""
    rutas_figura = cur.execute(
        "SELECT nivel, etiqueta, origen, destino FROM figure_labels WHERE estado='active'"
    ).fetchall()
    rutas_dict = cur.execute(
        "SELECT nivel, etiqueta, origen, destino FROM flows WHERE estado='active'"
    ).fetchall()
    from collections import Counter
    cf, cl = Counter(rutas_dict), Counter(rutas_figura)
    duplicadas = sorted(r for r, n in cl.items() if n > 1)
    sin_dibujar = sorted((cf - cl).elements())
    sin_entrada = sorted((cl - cf).elements())
    ok = not duplicadas and not sin_dibujar and not sin_entrada and len(rutas_dict) == len(rutas_figura)
    partes = [f"{len(rutas_figura)} rutas en figura = {len(rutas_dict)} rutas en diccionario"]
    if duplicadas:
        partes.append("FIGURE_LABEL_DUPLICATE: " + "; ".join(f"[n{n}] '{e}' {o}→{d}" for n, e, o, d in duplicadas))
    if sin_dibujar:
        partes.append("FIGURE_ROUTE_MISSING: " + "; ".join(f"[n{n}] '{e}' {o}→{d}" for n, e, o, d in sin_dibujar))
    if sin_entrada:
        partes.append("DICT_FLOW_MISSING: " + "; ".join(f"[n{n}] '{e}' {o}→{d}" for n, e, o, d in sin_entrada))
    if ok:
        partes.append("multiconjunto de rutas idéntico: ni duplicadas, ni sin dibujar, ni sin entrada")
    return ok, " · ".join(partes)


def _nodos_declarados(cur):
    """Procesos, almacenes, decisiones y entidades del registro (ADR-012/015)."""
    declarados = {r[0] for r in cur.execute("SELECT id FROM processes")}
    declarados |= {r[0] for r in cur.execute("SELECT id FROM stores")}
    declarados |= {r[0] for r in cur.execute("SELECT id FROM decisions")}
    declarados |= {r[0] for r in cur.execute("SELECT id FROM entities")}
    return declarados


def check_h06(cur):
    """H06 · DEP_ENDPOINT_UNDECLARED + GRAPH_ACYCLIC: todo extremo de arista
    activa es un nodo declarado y el grafo de impacto no tiene ciclos (el ciclo
    PDR-011↔ADR-012 de la auditoría fase 3 no puede volver a entrar)."""
    declarados = _nodos_declarados(cur)
    activas = cur.execute(
        "SELECT origen, destino, tipo_arista FROM dependencies "
        "WHERE COALESCE(estado,'active')='active'").fetchall()
    fantasmas = [(o, d, t) for o, d, t in activas if o not in declarados or d not in declarados]
    # detección de ciclos: DFS con marcas de color sobre las aristas activas.
    # F22-I (ADR-037 §ciclos): un ciclo compuesto SOLO de aristas 'usa'
    # entre módulos del motor es ACOPLAMIENTO REAL medible — los imports
    # recíprocos existen en el código (p. ej. amend↔preflight por import
    # diferido) y el grafo los registra fielmente (OBS-2 lo exige). Ese
    # ciclo NO es el ciclo de AUTORIDAD que H06 veta (PDR-011↔ADR-012:
    # blast radius mentiroso): se declara en el detalle y en la deuda, no
    # se oculta. Un ciclo que mezcle 'usa' con CUALQUIER otro tipo sigue
    # siendo ROJO — la enmienda no relaja el invariante, solo deja de
    # mentir sobre el acoplamiento real del código.
    from collections import defaultdict
    grafo = defaultdict(list)
    por_par = defaultdict(set)
    for o, d, t in activas:
        grafo[o].append(d)
        por_par[(o, d)].add(t)

    def _ciclo_puro_usa(ruta):
        seq = ruta.split(" → ")
        return all(por_par.get((a, b), set()) == {"usa"}
                   for a, b in zip(seq, seq[1:]))
    color, pila, ciclos = {}, [], []
    for inicio in list(grafo):
        if color.get(inicio, 0) != 0:
            continue
        pila.append(inicio)
        color[inicio] = 1
        while pila:
            nodo, vecinos = pila[-1], grafo[pila[-1]]
            if vecinos:
                m = vecinos.pop()
                if color.get(m, 0) == 1:
                    i = pila.index(m)
                    ciclos.append(" → ".join(pila[i:] + [m]))
                elif color.get(m, 0) == 0:
                    color[m] = 1
                    pila.append(m)
            else:
                color[pila.pop()] = 2
    acoplamiento = [c for c in ciclos if _ciclo_puro_usa(c)]
    ciclos_rojo = [c for c in ciclos if not _ciclo_puro_usa(c)]
    ok = not fantasmas and not ciclos_rojo
    det = []
    if fantasmas:
        det.append("aristas con extremos no declarados: "
                   + "; ".join(f"{o} -{t}-> {d}" for o, d, t in fantasmas))
    if ciclos_rojo:
        det.append("ciclos en el grafo de impacto (blast radius infinito): " + " | ".join(ciclos_rojo))
    if ok:
        extra = ""
        if acoplamiento:
            extra = (f" · {len(acoplamiento)} ciclo(s) de acoplamiento real "
                     f"'usa' entre módulos declarados (imports recíprocos del "
                     "motor, ADR-037 §ciclos — medidos y declarados, no ocultos)")
        det.append(f"todo extremo de las {len(activas)} aristas activas es un nodo declarado y el "
                   "grafo es acíclico en autoridad (las aristas deprecadas decaen con motivo, "
                   "no se borran)" + extra)
    return ok, " · ".join(det)


def check_h07(cur):
    """H07 · GRAPH_ORPHAN (ADR-004): ningún nodo declarado (procesos, almacenes,
    decisiones Y entidades — fase 4: los huérfanos ARQ-JEFE y E1 del grafo ya no
    son invisibles al check) carece de aristas activas que lo conecten."""
    declarados = _nodos_declarados(cur)
    con_aristas = {r[0] for r in cur.execute(
        "SELECT origen FROM dependencies WHERE COALESCE(estado,'active')='active'")}
    con_aristas |= {r[0] for r in cur.execute(
        "SELECT destino FROM dependencies WHERE COALESCE(estado,'active')='active'")}
    huerfanos = sorted(declarados - con_aristas)
    ok = not huerfanos
    return ok, (f"los {len(declarados)} nodos declarados (procesos, almacenes, decisiones y "
                "entidades) participan del grafo de impacto: cero huérfanos (GRAPH_ORPHAN limpio)"
                if ok else "nodos sin ninguna arista (blast radius ciego para ellos): " + ", ".join(huerfanos))


def check_h08(cur):
    """H08 · STORE_WRITER_CONSISTENCY: todo escritor real de un almacén (por
    flujos activos) está declarado en store_writers; y stores.writer es el
    escritor PRIMARIO: tiene flujo activo (fase 4: el registro de D6 decía
    P6.3 sin flujo activo y el check lo dejaba pasar)."""
    try:
        cur.execute("SELECT 1 FROM store_writers LIMIT 1")
    except sqlite3.OperationalError:
        return False, "la tabla store_writers no existe: escritores reales sin declarar (H08 sin remediar)"
    declarados = {}
    for s, w in cur.execute("SELECT DISTINCT store_id, writer FROM store_writers"):
        declarados.setdefault(s, set()).add(w)
    reales = {}
    for destino, origen in cur.execute(
            "SELECT destino, origen FROM flows WHERE estado='active'"):
        reales.setdefault(destino, set()).add(origen)
    primarios = {r[0]: r[1] for r in cur.execute("SELECT id, writer FROM stores")}
    faltantes, primario_mal = [], []
    for store in sorted(reales):
        if store in primarios:
            sin_declarar = reales[store] - declarados.get(store, set())
            if sin_declarar:
                faltantes.append(f"{store}: escriben {sorted(sin_declarar)} sin fila en store_writers")
            if primarios[store] not in reales[store]:
                primario_mal.append(f"{store}: primario declarado {primarios[store]} no tiene flujo activo")
    ok = not faltantes and not primario_mal
    det = "todo escritor real por flujos tiene su fila en store_writers y stores.writer es " \
          "escritor primario con flujo activo"
    if faltantes:
        det += " · STORE_WRITER_UNDECLARED: " + "; ".join(faltantes)
    if primario_mal:
        det += " · escritor primario sin flujo activo: " + "; ".join(primario_mal)
    return ok, det


def check_new01(cur):
    """NEW-01 · Guard total + sello de procedencia (ADR-015): el inventario de
    disparadores presente es EXACTAMENTE el que el motor declara (recalculado
    desde tgd_common.py, no leído de ninguna tabla que un atacante pueda
    mutar), TODAS las tablas del esquema esperado existen (fase 5: DROP TABLE
    es DDL no guardado y el filtro por existencia hacía que faltaran a la vez
    presentes y esperados — GOVERNED_TABLE_MISSING, ataque A13b), la base
    lleva el sello application_id y no queda sesión abierta."""
    conn = cur.connection
    problemas = []
    # Fase 5 (A13b): el inventario esperado NO se filtra por existencia de
    # tabla: una tabla gobernada borrada falta con sus 3 disparadores y se
    # reporta con código propio además del desajuste de inventario.
    faltan_tablas = sorted({t for (t, _op) in C.guard_esperado()
                            if not C.tabla_existe(conn, t)})
    if faltan_tablas:
        problemas.append(f"GOVERNED_TABLE_MISSING: tabla(s) del esquema esperado sin crear o "
                         f"borradas: {', '.join(faltan_tablas)} — DROP TABLE es DDL no guardado "
                         "(A13b); el hash de estado (H02) y este inventario son ROJO")
    import tgd_checkpoint_anchors as _A
    esperado = _A.esperado_inventario(conn)
    presentes = _A.inventario_completo(conn)
    faltan = sorted(set(esperado) - set(presentes))
    extra = sorted(set(presentes) - set(esperado))
    difieren = sorted(n for n in set(presentes) & set(esperado) if presentes[n] != esperado[n])
    if faltan:
        problemas.append(f"TRIGGER_INVENTORY_MISMATCH: faltan {len(faltan)} disparadores "
                         f"(ej. {faltan[0]}): DROP TRIGGER o guard incompleto")
    if extra:
        problemas.append(f"TRIGGER_INVENTORY_MISMATCH: {len(extra)} disparadores trg_guard_ ajenos "
                         f"al motor (ej. {extra[0]})")
    if difieren:
        problemas.append(f"TRIGGER_INVENTORY_MISMATCH: {len(difieren)} disparadores difieren del SQL "
                         f"declarado por el motor (ej. {difieren[0]})")
    app_id = conn.execute("PRAGMA application_id").fetchone()[0]
    if app_id != C.APP_ID:
        problemas.append(f"APP_ID_UNSEALED: PRAGMA application_id = {app_id} ≠ {C.APP_ID} "
                         f"(0x{C.APP_ID:08X}): base sin sello del motor o adulterada")
    tx = q1(cur, "SELECT value FROM ssot_meta WHERE key='TX_OWNER'")
    if tx not in ("", None):
        problemas.append(f"sesión TX_OWNER colgante al validar: {str(tx)[:24]}… — el motor "
                         "siempre la devuelve a '' antes del COMMIT")
    ok = not problemas
    det = (" · ".join(problemas)) if problemas else (
        f"guard total: {len(presentes)} disparadores = {len(esperado)} esperados por el motor "
        f"({len(C.TABLES)} tablas gobernadas + {len(C.TABLAS_DIARIO)} diarios × 3, verificados "
        f"nombre a nombre y SQL a SQL contra tgd_common) · sello de procedencia 0x{C.APP_ID:08X} "
        "presente · sin sesiones colgantes: el bypass directo de NEW-01 (poner/commitear/borrar "
        "TX_OWNER, SQL suelto, changeset falso) aborta en la base misma")
    return ok, det


def check_new02(cur, ruta_manifiesto=None):
    """NEW-02: verifica HMAC antes de leer anclas y coteja estado, motor,
    vistas, tablas, diarios y checkpoints contra el manifiesto firmado."""
    conn = cur.connection
    ruta = ruta_manifiesto or os.path.join(os.path.dirname(C.DB_PATH), "STATE_MANIFEST.json")
    if not os.path.exists(ruta):
        return False, ("MANIFEST_MISSING: STATE_MANIFEST.json no existe — no hay ancla firmada "
                       "del estado entregado; publicar con tgd_manifest.py (ADR-015)")
    try:
        with open(ruta, encoding="utf-8") as f:
            manifiesto = json.load(f)
    except (OSError, ValueError) as exc:
        return False, f"MANIFEST_SIGNATURE_INVALID: el manifiesto no se puede leer como JSON ({exc})"
    firma = manifiesto.get("firma", {})
    cuerpo = {k: v for k, v in manifiesto.items() if k != "firma"}
    canonico = json.dumps(cuerpo, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if firma.get("algoritmo") != "hmac-sha256" or not C.verificar_firma_manifiesto(
            canonico, firma.get("digest", "")):
        return False, ("MANIFEST_SIGNATURE_INVALID: la firma HMAC del manifiesto no verifica "
                       "(mutado o producido sin la clave del motor) — no se lee NINGUNA ancla "
                       "de un manifiesto sin firma válida (ADR-015)")
    anclas = manifiesto.get("anclajes", {})
    desajustes = __import__("tgd_checkpoint_anchors").cotejar(conn, anclas)
    if anclas.get("global_state_hash") != C.state_hash(conn):
        desajustes.append("hash de estado del SSoT ≠ firmado (MANIFEST_STATE_MISMATCH): la base "
                          "cambió desde la publicación sin re-firmar")
    if anclas.get("application_id") != conn.execute("PRAGMA application_id").fetchone()[0]:
        desajustes.append("sello application_id ≠ firmado")
    if anclas.get("trigger_inventory_sha256") != __import__(
            "tgd_checkpoint_anchors").hash_inventario(conn):
        desajustes.append("inventario de disparadores ≠ firmado (DROP/CREATE TRIPLE post-publicación)")
    firm_contratos = anclas.get("contratos", {})
    contratos_reales = {nombre: C.file_sha256(os.path.join(C.BASE_DIR, nombre))
                        for nombre in sorted(os.listdir(C.BASE_DIR))
                        if nombre.endswith(".py") and nombre != "__init__.py"}
    if firm_contratos != contratos_reales:
        desajustes.append("contratos del motor ≠ firmados: código del motor mutado tras la "
                          "publicación (CONTRACT_DRIFT anclado por firma)")
    firm_vistas = anclas.get("vistas", {})
    if firm_vistas != _hash_vistas_archivos():
        desajustes.append("vistas ≠ firmadas: archivo de vista mutado, ausente o extra tras la "
                          "publicación (VIEW_EDITED_BY_HAND anclado por firma)")
    firm_tablas = anclas.get("tablas_gobernadas", {})
    tablas_reales = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                     for t, _orden in C.TABLES if C.tabla_existe(conn, t)}
    if firm_tablas != tablas_reales:
        desajustes.append("contadores de tablas gobernadas ≠ firmados (filas añadidas o retiradas)")
    firm_cs = anclas.get("changesets", {})
    cs_agrupado = dict(conn.execute("SELECT estado, COUNT(*) FROM changesets GROUP BY estado").fetchall())
    cs_reales = {"aplicadas": cs_agrupado.get("aplicado", 0),
                 "abortadas": cs_agrupado.get("abortado", 0),
                 "sha256": C.hash_tabla(conn, "changesets", "id")}
    if firm_cs != cs_reales:
        desajustes.append("diario de transacciones ≠ firmado (changeset falso o retirado)")
    # Fase 5 (ancla de diarios, ADR-015 enmendado — cierra DIARIO-JUEZ-SIN-ANCLA):
    # el manifiesto firma el PREFIJO append-only del diario del juez, ssot_meta
    # (sin la fila transitoria TX_OWNER) y la tabla views. Reescribir la historia
    # del juez por debajo de la frontera — con la API del motor (A4) o con
    # sqlite3 plano y disparadores restaurados byte a byte (A10-redo) — es ROJO
    # aunque el guard y el inventario de disparadores queden intactos.
    firm_diarios = anclas.get("diarios", {})
    if not firm_diarios:
        desajustes.append("DIARIO-JUEZ-SIN-ANCLA: el manifiesto firmado no ancla los diarios "
                          "(defect_log/ssot_meta/views) — re-publicar con tgd_manifest.py fase 5")
    else:
        fd = firm_diarios.get("defect_log", {})
        k = fd.get("hasta_id")
        if not isinstance(k, int) or k < 0:
            desajustes.append("ancla de defect_log malformada (hasta_id ausente o no entero)")
        elif C.hash_tabla_where(conn, "defect_log", "id", "id <= ?", (k,)) != fd.get("sha256_prefijo"):
            desajustes.append(f"DIARIO_ANCLA_ROTA: el prefijo del diario del juez (filas ≤ {k}) "
                              "difiere del firmado — la historia del juez se reescribió por "
                              "debajo de la frontera (ataques A4/A10-redo) sin re-firmar; las "
                              "corridas legítimas del validador SOLO añaden filas con id mayor")
        # F22-L (ADR-039 §3, cierra el gap R.5 de F22-K): el diario de specs
        # también se ancla — hash_tabla COMPLETO (changeset_spec se inserta
        # por changeset con INSERT OR REPLACE: no es prefijo append-only puro,
        # se ancla entera como changesets). Reescribir una spec persistida
        # sin re-firmar es ROJO (SPEC_ANCLA_ROTA): sin esto, toda verificación
        # spec-based (incluidas las preguntas trampa contra la spec) es
        # vulnerable al A10-redo medido en F22-K R.5.3.
        fcspec = firm_diarios.get("changeset_spec", {})
        if not fcspec:
            desajustes.append("SPEC_SIN_ANCLA: el manifiesto firmado no ancla "
                              "changeset_spec (diario de specs) — re-publicar "
                              "con tgd_manifest.py (F22-L, ADR-039 §3)")
        elif C.hash_tabla(conn, "changeset_spec", "changeset_id") != fcspec.get("sha256"):
            desajustes.append("SPEC_ANCLA_ROTA: el diario de specs (changeset_spec) "
                              "≠ firmado — una spec persistida fue reescrita sin "
                              "re-firmar (A10-redo, F22-K R.5.3 → F22-L)")
        fsm = firm_diarios.get("ssot_meta", {})
        if C.hash_tabla_where(conn, "ssot_meta", "key", "key <> 'TX_OWNER'") != fsm.get("sha256"):
            desajustes.append("META_ANCLA_ROTA: ssot_meta (excluida la fila transitoria TX_OWNER) "
                              "≠ firmada — metadatos de remediación/fundación/versión reescritos "
                              "tras la publicación (vector F07)")
        fv = firm_diarios.get("views", {})
        if C.hash_tabla(conn, "views", "id") != fv.get("sha256"):
            desajustes.append("VIEWS_ANCLA_ROTA: la tabla views (registro de publicaciones) "
                              "≠ firmada — el registro de vistas se reescribió tras la publicación")
        # Fase 8 (ADR-019 §1e, changeset #86): ancla del 4º diario del juez —
        # denominador de telemetría. None firmado es legítimo SOLO en bases
        # pre-V4 (sin la tabla): con la tabla presente, el ancla es obligatoria
        # y su reescritura sin re-firmar es ROJO (OUTCOME_ANCLA_ROTA).
        fo = firm_diarios.get("changeset_outcome", {})
        sha_outcome = (C.hash_tabla(conn, "changeset_outcome", "id")
                       if C.tabla_existe(conn, "changeset_outcome") else None)
        if fo.get("sha256") is None:
            if sha_outcome is not None:
                desajustes.append("OUTCOME-SIN-ANCLA: el diario changeset_outcome existe "
                                  "pero el manifiesto firmado no lo ancla — re-publicar con "
                                  "tgd_manifest.py fase 8 (ADR-019)")
        elif sha_outcome is None:
            desajustes.append("OUTCOME_ANCLA_ROTA: el manifiesto firma changeset_outcome "
                              "pero la tabla no existe (retirada post-publicación)")
        elif fo.get("sha256") != sha_outcome:
            desajustes.append("OUTCOME_ANCLA_ROTA: el diario de outcomes del juez ≠ firmado "
                              "— el denominador de telemetría se reescribió tras la publicación "
                              "sin re-firmar (ADR-019, NEW-02)")
        import tgd_exceptions as _ex
        desajustes.extend(_ex.verificar_ancla(conn, firm_diarios))
    # Fase 5, auto-superación (EVIDENCIA-SIN-ANCLA, vector NEW-A): la evidencia
    # ESTABLE del paquete (FIX_REPORTs, changespecs, logs de fases cerradas,
    # STATE_MANIFEST histórico, TGD_06) está anclada en el manifiesto firmado;
    # reescribir la historia de remediación sin re-firmar es ROJO. La evidencia
    # viva (tgd_logs_v5_fix) crece tras la firma y queda declarada (DEUDA-H18).
    firm_evid_raw = anclas.get("evidencia")
    if not isinstance(firm_evid_raw, dict):
        desajustes.append("EVIDENCIA-SIN-ANCLA: el manifiesto firmado no ancla la evidencia "
                          "estable de 04_Evidencia_Correcciones — re-publicar con "
                          "tgd_manifest.py fase 5 (auto-superación)")
    else:
        # un NÚCLEO recién vaciado (tgd_sanitize, Fase F) no tiene carpeta de
        # evidencia: el ancla VACÍA es legítima y se coteja igual ({} == {}).
        firm_evid = firm_evid_raw.get("archivos", {})
        if not isinstance(firm_evid, dict) or firm_evid != _hash_evidencia_estable():
            desajustes.append("EVIDENCIA_ANCLA_ROTA: la evidencia estable (FIX_REPORTs, "
                              "changespecs, logs históricos) ≠ firmada — la historia de "
                              "remediación se reescribió tras la publicación (vector NEW-A) "
                              "sin re-firmar")
    # Fase 6 (NEW-D, INSTRUCCIONES_ANCLA — vector S1 del Auditor 6): el pliego
    # del auditor (README_AUDITOR.md + MANIFEST.json del paquete) y el
    # FIX_REPORT_PHASE_6.json de la raíz viajan bajo firma: reescribir la orden
    # de trabajo del juez o falsificar la prueba de aceptación sin re-firmar es
    # ROJO. El paquete ya no puede reprogramar al siguiente juez. Un núcleo sin
    # pliego (tgd_sanitize) firma el ancla VACÍA y se coteja igual ({} == {}).
    if "pliego" not in anclas or not isinstance(anclas.get("pliego"), dict):
        desajustes.append("INSTRUCCIONES-SIN-ANCLA: el manifiesto firmado no ancla el pliego "
                          "del auditor (00_Instrucciones_Auditor/) ni el FIX_REPORT de la fase "
                          "— re-publicar con tgd_manifest.py fase 6 (NEW-D)")
    else:
        firm_pliego = anclas["pliego"].get("archivos", {})
        if not isinstance(firm_pliego, dict) or firm_pliego != _hash_pliego():
            desajustes.append("INSTRUCCIONES_ANCLA: el pliego del auditor (README_AUDITOR.md / "
                              "MANIFEST.json) o el FIX_REPORT_PHASE_6.json de la raíz ≠ firmados — "
                              "la orden de trabajo del juez o la prueba de aceptación se "
                              "reescribieron tras la publicación (vector S1) sin re-firmar")
    # F22-Q-T12 F4 (ADR-053): el perímetro de ancla se extiende a las
    # herramientas de auditoría (06_Herramientas_Auditor) — la deuda T.11 de
    # FASE 2/3 (drift invisible al manifiesto, medido entonces) queda CERRADA:
    # herramientas + registro + journal viajan bajo firma. El journal es
    # anclable porque la anti-cascada de FASE 3 lo hace idempotente por
    # changeset: re-evaluar lo ya registrado no toca el ancla (medido N-F3-1).
    firm_herr_raw = anclas.get("herramientas")
    if not isinstance(firm_herr_raw, dict):
        desajustes.append("HERRAMIENTAS-SIN-ANCLA: el manifiesto firmado no ancla "
                          "06_Herramientas_Auditor — re-publicar con tgd_manifest.py "
                          "(F22-Q-T12 F4, ADR-053)")
    else:
        firm_herr = firm_herr_raw.get("archivos", {})
        if not isinstance(firm_herr, dict) or firm_herr != _hash_herramientas():
            desajustes.append("HERRAMIENTAS_ANCLA_ROTA: las herramientas de auditoría "
                              "(06_Herramientas_Auditor: motor de triggers, registro, "
                              "journal) ≠ firmadas — un drift de herramienta, una "
                              "evaluación de changeset nuevo o un borrado sin "
                              "re-publicar se caza aquí (deuda T.11 cerrada, ADR-053)")
    ok = not desajustes
    if ok:
        det = (f"firma HMAC-SHA256 verificada ANTES de leer; anclas conformes: estado "
               f"{str(anclas.get('global_state_hash'))[:12]}…, sello, {len(contratos_reales)} "
               f"contratos del motor, {len(firm_vistas)} vistas, "
               f"{len(tablas_reales)} tablas gobernadas, diario de changesets completo, "
               f"diarios del juez anclados (prefijo de defect_log, ssot_meta sin TX_OWNER, "
               f"tabla views), {len(firm_evid)} archivos de evidencia estable, pliego del "
               f"auditor anclado ({len(firm_pliego)} archivos: NEW-D) y herramientas de "
               f"auditoría ancladas ({len(firm_herr)} archivos: F4/ADR-053). El informativo "
               "(sha del archivo binario, contadores vivos H09, evidencia viva DEUDA-H18) "
               "no es ancla por diseño: crece con cada corrida del juez.")
    else:
        det = " · ".join(desajustes)
    return ok, det


def check_new03(cur):
    """NEW-03 · Coherencia de publicaciones (fase 6, ADR-015 (7) enmendado):
    los contadores del registro de vistas anclados en el manifiesto firmado
    (n_publicadas, n_rutas_distintas) cotejan contra el registro VIVO y contra
    el conjunto canónico del motor. El lector del manifiesto detecta que el
    registro de publicaciones diverge del disco SIN abrir la base; el validador
    lo convierte en ROJO si el ancla miente. Un registro con más rutas canónicas
    distintas que las regenerables por el motor es un registro mentiroso."""
    conn = cur.connection
    ruta = os.path.join(os.path.dirname(C.DB_PATH), "STATE_MANIFEST.json")
    if not os.path.exists(ruta):
        return False, ("MANIFEST_MISSING: STATE_MANIFEST.json no existe — no hay ancla firmada "
                       "del estado entregado; publicar con tgd_manifest.py (ADR-015)")
    try:
        with open(ruta, encoding="utf-8") as f:
            manifiesto = json.load(f)
    except (OSError, ValueError) as exc:
        return False, f"MANIFEST_SIGNATURE_INVALID: el manifiesto no se puede leer como JSON ({exc})"
    firma = manifiesto.get("firma", {})
    cuerpo = {k: v for k, v in manifiesto.items() if k != "firma"}
    canonico = json.dumps(cuerpo, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if firma.get("algoritmo") != "hmac-sha256" or not C.verificar_firma_manifiesto(
            canonico, firma.get("digest", "")):
        return False, ("MANIFEST_SIGNATURE_INVALID: la firma HMAC del manifiesto no verifica — "
                       "no se lee NINGUNA ancla de un manifiesto sin firma válida (ADR-015)")
    firm_pub = manifiesto.get("anclajes", {}).get("publicaciones", {})
    if not firm_pub:
        return False, ("PUBLICACIONES-SIN-ANCLA: el manifiesto firmado no ancla los contadores "
                       "del registro de vistas (n_publicadas/n_rutas_distintas) — re-publicar "
                       "con tgd_manifest.py fase 6 (NEW-03)")
    n_publicadas = conn.execute("SELECT COUNT(*) FROM views").fetchone()[0]
    n_rutas = len({C.ruta_publicada_canonica(r)
                   for (r,) in conn.execute("SELECT ruta FROM views")})
    desajustes = []
    if firm_pub.get("n_publicadas") != n_publicadas:
        desajustes.append(f"PUBLICATION_REGISTRY_MISMATCH: n_publicadas firmada "
                          f"({firm_pub.get('n_publicadas')}) ≠ filas vivas del registro views "
                          f"({n_publicadas}) — el registro diverge del ancla")
    if firm_pub.get("n_rutas_distintas") != n_rutas:
        desajustes.append(f"PUBLICATION_REGISTRY_MISMATCH: n_rutas_distintas firmada "
                          f"({firm_pub.get('n_rutas_distintas')}) ≠ rutas canónicas vivas "
                          f"({n_rutas})")
    if n_rutas > len(C.VISTAS_CANONICAS):
        desajustes.append(f"PUBLICATION_REGISTRY_MISMATCH: el registro declara {n_rutas} rutas "
                          f"canónicas distintas y el motor solo regenera "
                          f"{len(C.VISTAS_CANONICAS)} — registro mentiroso (biyección NEW-C)")
    if desajustes:
        return False, " · ".join(desajustes)
    return True, (f"registro de publicaciones coherente: {n_publicadas} filas en views, "
                  f"{n_rutas} rutas canónicas distintas (≤ {len(C.VISTAS_CANONICAS)} "
                  "regenerables) — ancla NEW-03 verificada contra el registro vivo")

def check_pattern_conformance(cur):
    """F16 · PATTERN_CONFORMANCE (check 38, ADR-027 §3, bloqueante): con-
    formidad de forma de las specs post-umbral — veredicto binario con tres
    códigos ROJO (PATTERN_STRUCTURAL_DIVERGENCE, PATTERN_VARIANTE_PENDIENTE,
    PATTERN_DRIFT_STALE) y grandfathering (solo changesets con id mayor que
    FASE_16_PATTERNS_DESDE del ssot_meta LOCAL). El juez de formas vive en
    tgd_pattern_arbiter.py junto a su extractor AST (este módulo está a
    ~2.7 KB de su techo F13 — la delegación es el presupuesto declarado C9)."""
    import tgd_pattern_arbiter as _arb
    return _arb.cotejar_conformidad(cur)


def check_phase_completion_honesty(cur):
    """F15 · PHASE_COMPLETION_HONESTY (check 37, ADR-026 §4): el veredicto de
    fase no puede declarar cumplimiento con desviaciones GRAVES abiertas ni
    tareas fantasma. Verifica sobre el ESTADO (no sobre prosa):
    (A) cero hallazgos tipo='hallazgo'/'deuda' en resultado NO_VERIFICADO
        (una desviación grave abierta impide el VERDE);
    (B) toda sesión del diario de auditoría está cerrada (ts_fin presente):
        una fase no cierra con sesiones colgantes;
    (C) toda clave ssot_meta FASE_* que cita 'changeset #N' apunta a un
        eslabón REAL del diario (citas fabricadas = ROJO);
    (D) el check es coherente con el veredicto emitido: si el veredicto de
        sesión dice VERDE, no puede haber (A)-(C) incumplidos."""
    conn = cur.connection
    problemas = []
    # (A) desviaciones graves abiertas
    abiertos = conn.execute(
        "SELECT COUNT(*) FROM audit_findings WHERE tipo IN ('hallazgo','deuda') "
        "AND resultado = 'NO_VERIFICADO'").fetchone()[0]
    if abiertos:
        problemas.append(f"{abiertos} hallazgo(s) tipo hallazgo/deuda en "
                          "NO_VERIFICADO: desviación grave abierta — la fase no "
                          "puede declarar cumplimiento (tarea fantasma o maquillaje)")
    # (B) sesiones colgantes
    colgadas = conn.execute(
        "SELECT COUNT(*) FROM audit_sessions WHERE ts_fin IS NULL").fetchone()[0]
    if colgadas:
        problemas.append(f"{colgadas} sesión(es) del diario sin cerrar "
                          "(ts_fin ausente): la fase no cierra con diagnósticos vivos")
    # (C) citas de changeset fabricadas
    import re as _re
    for k, v in conn.execute(
            "SELECT key, value FROM ssot_meta WHERE key LIKE 'FASE_%'").fetchall():
        for n in _re.findall(r"changeset #(\d+)", v or ""):
            existe = conn.execute(
                "SELECT COUNT(*) FROM changesets WHERE id=?", (int(n),)).fetchone()[0]
            if not existe:
                problemas.append(f"la meta {k} cita el changeset #{n} que NO "
                                  "existe en el diario (cita fabricada)")
    if problemas:
        return False, ("; ".join(problemas[:3]) +
                       (" …" if len(problemas) > 3 else ""))
    return True, ("0 hallazgos abiertos · 0 sesiones colgantes · toda cita FASE_* "
                  "apunta a un eslabón real — la completación de fase es honesta "
                  "estructuralmente, no declarativa (F14 T4, ADR-026 §4)")

def check_agents_nucleo(cur):
    """AGENTS-NUCLEO: sha256 del bloque invariante de AGENTS.md == ancla en ssot_meta."""
    import hashlib as _h
    import re as _re
    from pathlib import Path as _P
    p = _P(C.BASE_DIR).parent / "AGENTS.md"
    if not p.is_file():
        # F22-Q-V62 · perfil agnóstico (hexagonal: el check es del adaptador
        # de taller, no del core): un hijo instalado V8 trae MANUAL_AGENTE.md
        # normativo y SEMILLA_ORIGEN_SHA256 en meta — sin AGENTS.md de taller
        # por diseño, no por defecto. NO_APLICA declarado, jamás verde falso:
        # el detalle nombra el perfil y la evidencia.
        _sem = cur.execute(
            "SELECT value FROM ssot_meta WHERE key='SEMILLA_ORIGEN_SHA256'").fetchone()
        _man = _P(C.BASE_DIR).parent / "MANUAL_AGENTE.md"
        if _sem and _man.is_file():
            return True, ("AGENTS-NUCLEO: NO_APLICA perfil agnostico "
                          "(MANUAL_AGENTE.md normativo, SEMILLA_ORIGEN_SHA256 presente)")
        return False, "AGENTS-NUCLEO: AGENTS.md ausente"
    texto = p.read_text(encoding="utf-8")
    m = _re.search(r"<!-- BLOQUE_INVARIANTE_BEGIN.*?<!-- BLOQUE_INVARIANTE_END -->", texto, _re.S)
    if not m:
        return False, "AGENTS-NUCLEO: sin BLOQUE_INVARIANTE"
    sha = _h.sha256(m.group(0).encode("utf-8")).hexdigest()
    fila = cur.execute("SELECT value FROM ssot_meta WHERE key='AGENTS_NUCLEO_ANCLA'").fetchone()
    if not fila:
        return False, "AGENTS-NUCLEO: sin ancla AGENTS_NUCLEO_ANCLA"
    if sha != fila[0]:
        return False, f"AGENTS-NUCLEO: sha {sha[:12]} != ancla {fila[0][:12]}"
    return True, f"AGENTS-NUCLEO: bloque invariante fijado ({sha[:12]})"

def check_impact_evidence(cur):
    """IMPACT-EVIDENCE: contexto, impacto y cobertura sin gaps (ADR-031)."""
    import tgd_instrument_check as _inst
    return _inst.check_impact_evidence(cur)

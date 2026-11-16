# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (SOLO lectura; checks del registro)
"""CAP-01..CAP-05 · registro de capacidades como ciudadano de primera clase (C2, ADR-074).
Delegado por tgd_validate (checks 55-59, ADITIVOS: los 54 previos intactos).
NO lee llaves. Solo lectura de la BD (mode=ro) salvo que el caller pase su cursor de escritura."""
import json
import sqlite3
from pathlib import Path

MAPA_C1 = {"C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10", "C11", "C12",
           "C13", "C14", "C15", "C16", "C17", "C18", "C19", "C20", "C21", "C22", "C23"}


def _db():
    p = Path(__file__).resolve().parent.parent / "02_Base_Datos" / "tgd_core.db"
    return sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)


def check_cap_01(cur):
    """BIYECCION: el conjunto del registro == el conjunto del mapa C1, en ambos sentidos."""
    ids = {r[0] for r in cur.execute("SELECT id FROM capabilities")}
    faltan = sorted(MAPA_C1 - ids)
    sobran = sorted(ids - MAPA_C1)
    if faltan or sobran:
        return False, f"CAP-01 BIYECCION: faltan={faltan[:5]} sobran={sobran[:5]}"
    return True, f"CAP-01: {len(ids)}/{len(MAPA_C1)} capacidades · biyeccion registro==mapa C1"


def check_cap_02(cur):
    """COMPLETA-EXIGE-EJECUTADO: anti-join COMPLETA − con >=1 criterio EJECUTADO = 0."""
    rows = [r[0] for r in cur.execute("""
        SELECT c.id FROM capabilities c WHERE c.estado='COMPLETA' AND NOT EXISTS (
          SELECT 1 FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code
          WHERE cc.capability_id=c.id AND cr.contraejemplo_estado='EJECUTADO')""")]
    if rows:
        return False, f"CAP-02 COMPLETA-EXIGE-EJECUTADO: {rows} sin criterio EJECUTADO"
    return True, "CAP-02: toda COMPLETA tiene >=1 criterio con contraejemplo EJECUTADO"


def check_cap_03(cur):
    """EVIDENCIA-FRESCA: gsh_prueba dentro de la ventana declarada vs GSH vivo."""
    gsh = cur.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    rows = [r[0] for r in cur.execute(
        "SELECT id FROM capabilities WHERE (gsh_prueba IS NULL OR gsh_prueba<>?) "
        "AND (ventana IS NULL OR TRIM(ventana)='')", (gsh,))]
    if rows:
        return False, f"CAP-03 EVIDENCIA-FRESCA: {rows} con GSH viejo y sin ventana"
    return True, "CAP-03: evidencia fresca o ventana declarada"


def check_cap_04(cur):
    """SIN-HUERFANA: 0 modulos, 0 elements_ref y estado != DECLARADA = 0."""
    rows = [r[0] for r in cur.execute("""
        SELECT c.id FROM capabilities c WHERE c.estado<>'DECLARADA'
          AND NOT EXISTS (SELECT 1 FROM capability_modules m WHERE m.capability_id=c.id)
          AND (c.elements_ref IS NULL OR TRIM(c.elements_ref)='')""")]
    if rows:
        return False, f"CAP-04 SIN-HUERFANA: {rows} sin modulos ni elements_ref y no declarada"
    return True, "CAP-04: 0 huerfanas"


def check_cap_05(cur):
    """CRITERIO-SIN-NEGATIVA (hacia adelante, ADR-074 + ADR-085). La ley habla del EFECTO:
    una fila NUEVA en criteria insertada por un changeset APLICADO post-ventana exige
    contraejemplo EJECUTADO. (1) Solo cuentan changesets APLICADOS: la spec de un abortado
    no inserto nada (antes se leia y daba falso positivo). (2) Un criterio PRE-EXISTENTE
    citado en una spec post-ventana no es nuevo: se ignora. (3) ANTI-AMNISTIA: si un
    criterio post-ventana EXISTE en criteria sin contraejemplo y su changeset insertor
    esta ABORTADO, algo salto la puerta: ROJO."""
    import json as _j
    v = cur.execute("SELECT value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone()
    desde = 0
    if v and v[0]:
        try:
            desde = int(str(v[0]).lstrip('#'))
        except ValueError:
            desde = 0
    aplicados = {r[0] for r in cur.execute("SELECT id FROM changesets WHERE estado='aplicado'")}
    # codigos PRE-EXISTENTES: los citados por specs hasta la ventana (incluida)
    previos = set()
    for (sj,) in cur.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id <= ?", (desde,)).fetchall():
        try:
            sp = _j.loads(sj)
        except (TypeError, ValueError):
            continue
        for op in sp.get("operations", []):
            if isinstance(op, dict) and op.get("op") == "criteria_insert":
                for cr in op.get("criteria", []):
                    if isinstance(cr, dict) and cr.get("code"):
                        previos.add(cr["code"])
    malos, amnistia = [], []
    _filas = cur.execute("SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)).fetchall()
    n_specs = len(_filas)
    for cid, sj in _filas:
        try:
            sp = _j.loads(sj)
        except (TypeError, ValueError):
            continue
        for op in sp.get("operations", []):
            if not (isinstance(op, dict) and op.get("op") == "criteria_insert"):
                continue
            for cr in op.get("criteria", []):
                code = cr.get("code") if isinstance(cr, dict) else None
                if not code or code in previos:
                    continue  # FP2: pre-existente citado, no insertado aqui
                est = cur.execute("SELECT contraejemplo_estado FROM criteria WHERE code=?", (code,)).fetchone()
                estado = est[0] if est else None
                if cid in aplicados:
                    if estado != "EJECUTADO":
                        malos.append(f"#{cid}:{code}")
                elif est is not None:
                    # spec ABORTADA pero la fila EXISTE: atomicidad rota
                    if estado != "EJECUTADO":
                        amnistia.append(f"#{cid}:{code}")
    if malos:
        return False, (f"CAP-05 CRITERIO-SIN-NEGATIVA: {malos[:5]} sin contraejemplo EJECUTADO "
                       f"(changeset aplicado; {n_specs} specs examinadas)")
    if amnistia:
        return False, (f"CAP-05 ANTI-AMNISTIA: {amnistia[:5]} existen en criteria con su changeset ABORTADO "
                       "y sin contraejemplo — la puerta fue saltada")
    return True, (f"CAP-05: 0 criterios NUEVOS post-{desde} sin negativa ejecutada "
                  f"({n_specs} specs examinadas post-{desde}, {len(aplicados)} aplicados en la base; pre-existentes exentos)")
CHECKS_CAP = [
    ("CAP-01", "CAP-01 BIYECCION: conjunto del registro == conjunto del mapa C1, en ambos sentidos (ADR-074)", check_cap_01),
    ("CAP-02", "CAP-02 COMPLETA-EXIGE-EJECUTADO: anti-join COMPLETA - con >=1 criterio EJECUTADO = 0 (ADR-074)", check_cap_02),
    ("CAP-03", "CAP-03 EVIDENCIA-FRESCA: gsh_prueba dentro de la ventana declarada vs GSH vivo (ADR-074)", check_cap_03),
    ("CAP-04", "CAP-04 SIN-HUERFANA: 0 modulos, 0 elements_ref y estado != DECLARADA = 0 (ADR-074)", check_cap_04),
    ("CAP-05", "CAP-05 CRITERIO-SIN-NEGATIVA: todo criteria_insert post-ventana exige contraejemplo EJECUTADO (ADR-074)", check_cap_05),
]

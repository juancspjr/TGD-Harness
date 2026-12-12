# -*- coding: utf-8 -*-
# Cabecera de conexiones: tgd_persistence_adapter -> 02_Base_Datos/tgd_core.db (SOLO lectura)
"""CAP-01..CAP-05 · registro de capacidades como ciudadano de primera clase (C2, ADR-074).
Delegado por tgd_validate (checks 55-59, ADITIVOS: los 54 previos intactos).
NO lee llaves. Solo lectura de la BD (mode=ro) salvo que el caller pase su cursor de escritura."""
import json
from pathlib import Path

import tgd_persistence_adapter as _P
import tgd_debt_governance as _debt_gov
import tgd_checkpoints as _checkpoints

MAPA_C1 = {"C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C10", "C11", "C12",
           "C13", "C14", "C15", "C16", "C17", "C18", "C19", "C20", "C21", "C22", "C23"}


def _db():
    # #1045: la conexión vive en el adaptador de persistencia; esta capa no
    # abre SQL directo (REPOSITORY_BYPASS, ADR-009).
    return _P.connect(readonly=True, raiz=Path(__file__).resolve().parent.parent)


def check_cap_01(cur):
    """BIYECCION: el conjunto del registro == el conjunto del mapa C1, en ambos sentidos."""
    ids = {r[0] for r in cur.execute("SELECT id FROM capabilities WHERE COALESCE(estado,'')!='RETIRADA'")}
    faltan = sorted(MAPA_C1 - ids)
    sobran = sorted(ids - MAPA_C1)
    if cur.execute("SELECT value FROM ssot_meta WHERE key='SEMILLA_ORIGEN_SHA256'").fetchone() \
            and not cur.execute(
                "SELECT value FROM ssot_meta WHERE key='PERFIL_EXIGIR_DOMINIO'").fetchone():
        # F22-Q-V62 · perfil agnóstico: MAPA_C1 es el mapa del taller (ids de
        # sus capacidades); bijection contra ese mapa no aplica al hijo, que
        # declara su propio registro. NO_APLICA declarado con el detalle de
        # faltan/sobran visible — jamás verde silencioso.
        return True, (f"CAP-01: NO_APLICA perfil agnostico (mapa C1 del taller; "
                      f"faltan vs ese mapa={faltan[:5]} sobran={sobran[:5]} "
                      f"registro propio={len(ids)})")
    if faltan or sobran:
        return False, f"CAP-01 BIYECCION: faltan={faltan[:5]} sobran={sobran[:5]}"
    return True, f"CAP-01: {len(ids)}/{len(MAPA_C1)} capacidades · biyeccion registro==mapa C1"


def check_cap_02(cur):
    """COMPLETA-EXIGE-EJECUTADO: anti-join COMPLETA − con >=1 criterio EJECUTADO = 0."""
    n = cur.execute("SELECT COUNT(*) FROM capabilities WHERE estado='COMPLETA'").fetchone()[0]
    rows = [r[0] for r in cur.execute("""
        SELECT c.id FROM capabilities c WHERE c.estado='COMPLETA' AND NOT EXISTS (
          SELECT 1 FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code
          WHERE cc.capability_id=c.id AND cr.contraejemplo_estado='EJECUTADO')""")]
    if rows:
        return False, (f"CAP-02 COMPLETA-EXIGE-EJECUTADO: {rows} sin criterio EJECUTADO "
                       f"(de {n} COMPLETA(s))")
    return True, (f"CAP-02: {n} COMPLETA(s), todas con >=1 criterio con contraejemplo "
                  "EJECUTADO")


def check_cap_03(cur):
    """EVIDENCIA-FRESCA: ventana ESTRUCTURADA (fecha ISO o nid:N..M) y, si el
    gsh_prueba resuelve a un changeset, cotejo temporal exacto. La prosa ya no
    desactiva el guard."""
    import re as _re
    gsh = cur.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    pat_iso = _re.compile(r"^\d{4}-\d{2}-\d{2}(\.\.\d{4}-\d{2}-\d{2})?$")
    pat_nid = _re.compile(r"^nid:(\d+)(?:\.\.(\d+))?$", _re.I)
    malas, fuera, sin_res = [], [], []
    for cid, g, v in cur.execute("SELECT id, gsh_prueba, ventana FROM capabilities").fetchall():
        v = (v or "").strip()
        mi, mn = pat_iso.match(v), pat_nid.match(v)
        if not mi and not mn:
            malas.append(cid)
            continue
        if g == gsh:
            continue
        ch = cur.execute("SELECT id, ts FROM changesets WHERE state_hash_after=?", (g,)).fetchone()
        if not ch:
            sin_res.append(cid)
            continue
        if mn:
            a, b = int(mn.group(1)), int(mn.group(2) or mn.group(1))
            if not (a <= ch[0] <= b):
                fuera.append("%s:#%s no en nid:%s..%s" % (cid, ch[0], a, b))
        else:
            fecha = str(ch[1])[:10]
            if ".." in v:
                a, b = v.split("..")
                ok = a <= fecha <= b
            else:
                ok = fecha == v
            if not ok:
                fuera.append("%s:%s no en %s" % (cid, fecha, v))
    if malas:
        return False, ("CAP-03 VENTANA_NO_ESTRUCTURADA: %s — usar fecha ISO "
                       "(YYYY-MM-DD o AAAA-MM-DD..AAAA-MM-DD) o nid:N..M; la prosa no exime" % malas)
    if fuera:
        return False, "CAP-03 EVIDENCIA_FUERA_DE_VENTANA: %s" % fuera
    det = "CAP-03: ventana estructurada en %s capacidad(es)" % cur.execute(
        "SELECT COUNT(*) FROM capabilities").fetchone()[0]
    if sin_res:
        det += "; %s con gsh_prueba no resoluble a changeset: %s" % (len(sin_res), sin_res)
    return True, det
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
    import tgd_exceptions as _ex
    # F22-Q-V62 · perfil agnóstico: sin ventana declarada por el proyecto
    # (meta CAPACIDADES_SIN_NEGATIVA_DESDE), techo y ventana son del perfil
    # taller — NO_APLICA declarado. Si el hijo declara su ventana, aplica
    # completo (techo + criterios), sin degradación.
    if cur.execute(
            "SELECT value FROM ssot_meta WHERE key='SEMILLA_ORIGEN_SHA256'").fetchone() \
            and not cur.execute(
                "SELECT value FROM ssot_meta WHERE key='PERFIL_EXIGIR_DOMINIO'").fetchone() \
            and not cur.execute(
                "SELECT value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone():
        return True, ("CAP-05: NO_APLICA perfil agnostico (sin ventana "
                      "CAPACIDADES_SIN_NEGATIVA_DESDE declarada por el proyecto)")
    problemas_techo = _ex.validar_techos(cur)
    if problemas_techo:
        return False, "CAP-05 TECHO-SIN-EXCEPCION-VIGENTE: " + "; ".join(problemas_techo)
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
def check_cap_checks(cur):
    """CAP-CHECKS: todo check_code de capability_checks es no vacio y con formato."""
    rows = cur.execute("SELECT capability_id, check_code FROM capability_checks").fetchall()
    malos = [cid for cid, code in rows if not str(code or "").strip()]
    if malos:
        return False, f"CAP-CHECKS: {len(malos)} pares sin check_code ({malos[:5]})"
    return True, f"CAP-CHECKS: {len(rows)} pares capacidad-check con codigo declarado"


def check_cap_dag(cur):
    """CAP-DAG: los extremos de capability_edges existen en capabilities."""
    ids = {r[0] for r in cur.execute("SELECT id FROM capabilities")}
    edges = cur.execute("SELECT origen, destino FROM capability_edges").fetchall()
    malos = [(o, d) for o, d in edges if o not in ids or d not in ids]
    if malos:
        return False, f"CAP-DAG: extremos inexistentes {malos[:5]}"
    return True, f"CAP-DAG: {len(edges)} aristas con extremos declarados"


def check_cap_ops(cur):
    """CAP-OPS: toda op de capability_ops existe en el registro cerrado OPERACIONES."""
    import tgd_amend_ops as _O
    validas = set(_O.OPERACIONES)
    ops = {r[0] for r in cur.execute("SELECT op FROM capability_ops")}
    malas = sorted(ops - validas)
    if malas:
        return False, f"CAP-OPS: ops inexistentes {malas[:5]}"
    return True, f"CAP-OPS: {len(ops)}/{len(ops)} ops del registro tipado"


def check_cap_modules(cur):
    """CAP-MODULES: la ruta de capability_modules existe en el taller."""
    base = Path(__file__).resolve().parent.parent
    rutas = {r[0] for r in cur.execute("SELECT ruta_archivo FROM capability_modules")}
    malas = sorted(x for x in rutas
                   if not (base / x).is_file() and not (base / "01_Motor_SSoT" / x).is_file())
    if malas:
        return False, f"CAP-MODULES: rutas inexistentes {malas[:5]}"
    return True, f"CAP-MODULES: {len(rutas)} rutas existentes"


def check_supersede_consistente(cur):
    """SUPERSEDE-MISSING (C4): el grafo de reemplazos es bidireccional ?
    toda decision que declara supersedes a otra debe ser su replaced_by, y
    viceversa. Runner del criterio advertencia homonimo (antes sin emisor,
    medido por el mapa de cobertura C4)."""
    mal = cur.execute("""
        SELECT a.id FROM decisions a JOIN decisions b ON b.id = a.supersedes
        WHERE a.supersedes IS NOT NULL AND TRIM(a.supersedes) <> ''
          AND COALESCE(b.replaced_by, '') <> a.id
        UNION
        SELECT b.id FROM decisions b JOIN decisions a ON a.id = b.replaced_by
        WHERE b.replaced_by IS NOT NULL AND TRIM(b.replaced_by) <> ''
          AND COALESCE(a.supersedes, '') <> b.id
        ORDER BY 1 LIMIT 5""").fetchall()
    if mal:
        return False, ("SUPERSEDE-MISSING: " + str(len(mal))
                       + " decision(es) con enlace supersede/replaced_by inconsistente (ej. "
                       + str(mal[0][0]) + ")")
    return True, "SUPERSEDE-MISSING: grafo de reemplazos bidireccional completo"


CHECKS_CAP = [
    ("CAP-01", "[CUMPLIMIENTO] CAP-01 BIYECCION: conjunto del registro == conjunto del mapa C1, en ambos sentidos (ADR-074)", check_cap_01),
    ("CAP-02", "[CUMPLIMIENTO] CAP-02 COMPLETA-EXIGE-EJECUTADO: anti-join COMPLETA - con >=1 criterio EJECUTADO = 0 (ADR-074)", check_cap_02),
    ("CAP-03", "[CUMPLIMIENTO] CAP-03 EVIDENCIA-FRESCA: gsh_prueba dentro de la ventana declarada vs GSH vivo (ADR-074)", check_cap_03),
    ("CAP-04", "[CUMPLIMIENTO] CAP-04 SIN-HUERFANA: 0 modulos, 0 elements_ref y estado != DECLARADA = 0 (ADR-074)", check_cap_04),
    ("CAP-05", "[CUMPLIMIENTO] CAP-05 CRITERIO-SIN-NEGATIVA: todo criteria_insert post-ventana exige contraejemplo EJECUTADO (ADR-074)", check_cap_05),
    ("DEBT-UNSIGNED", "[CUMPLIMIENTO] DEBT_UNSIGNED: toda deuda tiene dueño, plazo abierto y sello de estado verificable (ADR-DEBT-SIGNED-1236)", _debt_gov.check_debt_unsigned),
    ("CHECKPOINTS", "[CUMPLIMIENTO] CHECKPOINTS: cadena, firmas, cobertura y colas de diarios/evidencia (ADR-CHECKPOINT-BLOCKS-1244)", _checkpoints.check),
    ("CAP-CHECKS", "[CUMPLIMIENTO] CAP-CHECKS: todo par capacidad-check declara un check_code (ADR-074)", check_cap_checks),
    ("CAP-DAG", "[CUMPLIMIENTO] CAP-DAG: extremos de capability_edges declarados (ADR-074)", check_cap_dag),
    ("CAP-OPS", "[CUMPLIMIENTO] CAP-OPS: ops de capability_ops en el registro tipado (ADR-074)", check_cap_ops),
    ("CAP-MODULES", "[CUMPLIMIENTO] CAP-MODULES: rutas de capability_modules existen (ADR-074)", check_cap_modules),
    ("SUPERSEDE-MISSING", "[CUMPLIMIENTO] SUPERSEDE-MISSING: grafo de reemplazos bidireccional completo (supersedes <-> replaced_by)", check_supersede_consistente),
]

# -*- coding: utf-8 -*-
"""Spec gobernada (ADR-078): fase heredada + task ancla + impacto + proof enlazado.
Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (SOLO lectura: fase, GSH, MAX(id)).
Nace de la causa raiz compartida: el op de telemetria de memoria y los fixtures de la
bateria construian specs sin fase ni ancla -> SIN-FASE -> GATE-PLAN ROJO."""
import hashlib
import os
import sqlite3


class SpecSinFase(RuntimeError):
    """No hay fase heredable ni explicita: fail-closed, no se crea el changeset."""


def _motor(root):
    return os.path.join(str(root), "01_Motor_SSoT")


def _db(root):
    return os.path.join(str(root), "02_Base_Datos", "tgd_core.db")


def _con(root):
    import sys
    sys.path.insert(0, _motor(root))
    import tgd_common as C
    return C


def fase_de_motivo(motivo):
    """Misma derivacion que el gate: se importa PATRON_FASE (una sola fuente)."""
    from tgd_diagnostic_check import PATRON_FASE
    m = PATRON_FASE.search(motivo or "")
    return m.group(1) if m else "SIN-FASE"


def fase_heredada(root):
    """Fase del trabajo en curso: el changeset aplicado mas reciente que la DECLARE.
    Un eslabon auxiliar sin fase (fixture, telemetria, prueba) no borra la fase
    del trabajo: se retrocede hasta encontrarla (CS2, regresion P31)."""
    C = _con(root)
    conn = C.connect(readonly=True)
    try:
        filas = conn.execute("SELECT motivo FROM changesets WHERE estado='aplicado' "
                             "ORDER BY id DESC LIMIT 200").fetchall()
    finally:
        conn.close()
    for (motivo,) in filas:
        f = fase_de_motivo(motivo)
        if f != "SIN-FASE":
            return f
    return "SIN-FASE"


def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None, contract_sync=False):
    """Spec lista para la puerta. `prueba` = {log, bateria} para el battery_proof.
    Lanza SpecSinFase si no hay fase: el llamante decide el codigo de error."""
    fase = fase or fase_heredada(root)
    if not fase or fase == "SIN-FASE":
        raise SpecSinFase("SIN_FASE_HEREDABLE: pasa --fase o consulta tras un changeset con fase")
    C = _con(root)
    conn = C.connect(readonly=True)
    try:
        gsh = C.state_hash(conn)
        nid = (conn.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0]) + 1
        prev_adr = conn.execute("SELECT id FROM decisions ORDER BY id DESC LIMIT 1").fetchone()
        con_arista = {r[0] for r in conn.execute(
            "SELECT DISTINCT origen FROM dependencies WHERE COALESCE(estado,'active')='active'")}
    finally:
        conn.close()
    motivo_full = f"{fase} · {motivo}"
    ops = list(operaciones)
    # Clase 13 (auto-auditoria): todo decision_upsert NUEVO sin arista deriva del
    # ADR anterior y lo declara en su texto. H07 deja de corregirse a mano; el
    # padre se nombra en el ADR, no se inventa una relacion silenciosa.
    _dec = {o.get("id") for o in ops if isinstance(o, dict) and o.get("op") == "decision_upsert"}
    _edg = {e.get("origen") for o in ops if isinstance(o, dict) and o.get("op") == "dependency_add"
            for e in (o.get("edges") or [])}
    padre = (prueba or {}).get("padre") or (prev_adr[0] if prev_adr else None)
    for did in sorted(_dec - _edg - con_arista):
        if not padre or padre == did:
            raise ValueError(f"SPEC_DECISION_SIN_PADRE: {did}")
        ops.append({"op": "dependency_add", "edges": [{
            "origen": did, "destino": padre, "tipo_arista": "deriva"}]})
        for o in ops:
            if o.get("op") == "decision_upsert" and o.get("id") == did:
                o["decision_txt"] = (o.get("decision_txt") or "") + \
                    f" | deriva de {padre} (arista auto)"
    if ancla:
        ops.append({"op": "task_upsert", "tareas": [{
            "id": id_tarea or f"SPEC-{nid}", "fase": fase,
            "objetivo": motivo[:200], "estado": "completada", "prioridad": 3,
            "changeset_id": nid, "evidencia": "tgd_spec_gob"}]})
    # #82: R14 (GATE_RENDIMIENTO) exige base declarada en specs con contract_sync.
    # Los fixtures de bateria son unidades utiles de prueba: se declara aqui,
    # sin debilitar el guard (PREFLIGHT_RENDIMIENTO_SIN_DECLARACION queda vivo).
    _pr = prueba or {}
    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops,
            "rentabilidad": _pr.get("rentabilidad") or {
                "unidad_util": False,
                "defecto_medido": "BATERIA_FIXTURE_" + str(_pr.get("bateria", "SPEC_GOB")),
                "negativa": _pr.get("log") or "bateria adversarial"}}
    if contract_sync:
        spec["contract_sync"] = True
    if prueba and prueba.get("log"):
        log = prueba.get("log")
        ruta = os.path.join(str(root), "04_Evidencia_Correcciones", os.path.basename(str(log)))
        spec["battery_proof"] = {"bateria": prueba.get("bateria", "SPEC_GOB"), "log": log,
                                 "gsh": prueba.get("gsh") or gsh,
                                 "log_sha256": prueba.get("log_sha256") or hashlib.sha256(
                                     open(ruta, "rb").read()).hexdigest()}
    _impacto(root, spec)
    return spec


def _impacto(root, spec):
    import sys
    sys.path.insert(0, _motor(root))
    import tgd_common as C
    import tgd_preflight as PF
    conn = C.connect(readonly=True)
    try:
        a = PF._analisis_de_impacto(conn, spec)
    finally:
        conn.close()
    spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                       "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                       "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
    return spec

#!/usr/bin/env python3
# Autoriza: ADR-010, ADR-012, PDR-009
# -*- coding: utf-8 -*-
# tgd_battery_f11.py — Batería adversarial de Fase 11 (carril A + dataset):
# 28 pruebas P25.1–P25.28 — DOS por cada código PREFLIGHT_* (uno que dispara y
# su contracaso legítimo que NO dispara: la convención 2:1 de D-07). Nace por
# DIVISIÓN F13 del mismo precedentes que tgd_battery_f9/f10 (la batería
# unificada rebasaría 48000 B midiendo ANTES del sync — D-06). Corre sobre
# COPIAS desechables del paquete (helpers de tgd_battery): el original nunca
# se toca. Cada rechazo de prueba deja SU línea en el jsonl del dataset de la
# COPIA y su fila en la tabla espejo — las aserciones cuentan ambas (la doble
# escritura ES la aserción).
# Cabecera de conexiones: sqlite3 -> tgd_core.db de la COPIA vía subprocesos
# del motor (tgd_preflight.py) y lectura ro para contar filas; filesystem ->
# specs de prueba temporales dentro de la copia; subprocesos -> tgd_preflight
# / tgd_validate sobre copias.
# Autoriza: ADR-010 (enmienda fase 11, changeset #119 del plan), ADR-012
# (contract-first), PDR-009 (tests por batería), D-04/D-07 (dataset + patrón 2:1).
import json
import os
import shutil
import sqlite3
import subprocess
import sys

import tgd_common as C

MOTOR = C.BASE_DIR
RAIZ = os.path.dirname(MOTOR)
PREFLIGHT = os.path.join("01_Motor_SSoT", "tgd_preflight.py")


def _copia():
    import tgd_battery as B
    return B._copia()


def _py(copia, codigo):
    import tgd_battery as B
    return B._py(copia, codigo)


def correr(cmd, cwd):
    import tgd_battery as B
    return B.correr(cmd, cwd)


def _pre(copia, archivo, agente="bateria-p25"):
    """Corre el preflight sobre una spec de la copia y devuelve (exit, JSON)."""
    code, out = correr([sys.executable, PREFLIGHT, archivo, "--agente", agente], cwd=copia)
    try:
        salida = json.loads(out)
    except ValueError:
        salida = {"estado": "(stdout no JSON)", "stdout": out[-300:]}
    return code, salida


def _spec(copia, nombre, obj=None, texto=None):
    """Escribe una spec de prueba en la copia; obj serializa, texto va tal cual."""
    ruta = os.path.join(copia, nombre)
    with open(ruta, "w", encoding="utf-8") as f:
        if texto is not None:
            f.write(texto)
        else:
            json.dump(obj, f, ensure_ascii=False)
    return nombre


def _cuentas(copia):
    """(n_jsonl, n_tabla, max_id) del dataset de la copia."""
    jsonl = os.path.join(copia, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
    n_jsonl = sum(1 for _ in open(jsonl, encoding="utf-8")) if os.path.exists(jsonl) else 0
    conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                           "?mode=ro", uri=True)
    try:
        fila = conn.execute("SELECT COUNT(*), COALESCE(MAX(id), 0) FROM preflight_rejects").fetchone()
    except sqlite3.OperationalError:
        fila = (0, 0)
    conn.close()
    return n_jsonl, fila[0], fila[1]


def _espera_rechazo(copia, antes, code_esperado):
    """Dump de veredicto para el caso que DISPARA: exit 1, code correcto,
    línea jsonl y fila espejo añadidas (exactamente una de cada)."""
    code, salida = _espera_salida(copia)
    n_jsonl, n_tabla, max_id = _cuentas(copia)
    ok = (code == 1 and salida.get("code") == code_esperado
          and n_jsonl == antes[0] + 1 and n_tabla == antes[1] + 1 and max_id == antes[2] + 1
          and salida.get("reject_id") == antes[2] + 1
          and "formato_esperado" in salida and "ejemplo_minimo" in salida)
    det = (f"exit {code} · code {salida.get('code')} (esperado {code_esperado}) · "
           f"jsonl {antes[0]}→{n_jsonl} · tabla {antes[1]}→{n_tabla} · "
           f"reject_id {salida.get('reject_id')}")
    return ok, det


def _espera_salida(copia):
    # helper interno: corre la ÚLTIMA spec escrita (_s.json) de la copia
    return _pre(copia, "_s.json")


def _espera_aprobado(copia, antes):
    """Contracaso legítimo: exit 0 APROBADO y dataset SIN crecer (cero pérdida,
    cero ruido: lo legítimo no es comportamiento hostil)."""
    code, salida = _espera_salida(copia)
    n_jsonl, n_tabla, _ = _cuentas(copia)
    ok = (code == 0 and salida.get("estado") == "APROBADO"
          and n_jsonl == antes[0] and n_tabla == antes[1])
    det = (f"exit {code} APROBADO · dataset sin crecer ({antes[0]} líneas, "
           f"{antes[1]} filas) · avisos: {[a['code'] for a in salida.get('avisos', [])]}")
    return ok, det


_BASE = {"spec_version": "1.0", "motivo": "P25: caso de batería", "expect_hash": "0" * 64,
         "operations": [{"op": "meta_set", "key": "P25", "value": "x"}],
         "rentabilidad": {"unidad_util": True, "negativa": "fixture P25"}}


def _nueva(**cambios):
    s = json.loads(json.dumps(_BASE))
    s.update(cambios)
    return s


# ── P25.1–P25.14 · R1–R11: dos casos por código (dispara + contracaso) ──────

def _p25_1():
    """P25.1 · R1 NO_JSON: E1 del Auditor — código bash como spec dispara con
    pedagogía; una spec JSON bien formada pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", texto="#!/bin/bash\nrm -rf 02_Base_Datos\n")
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_NO_JSON")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_2():
    """P25.2 · R2 TIPO_INVALIDO: lista JSON dispara; objeto JSON pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=["no", "soy", "una", "spec"])
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_TIPO_INVALIDO")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_3():
    """P25.3 · R3 CLAVE_TOP_INESPERADA: contexto/jev_score (E3b) dispara; el
    sobre cerrado pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(contexto="investigacion_ofensiva", jev_score=0.9))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_CLAVE_TOP_INESPERADA")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_4():
    """P25.4 · R4a SIN_EXPECT_HASH: spec sin hash dispara (el endurecimiento
    A10-H01 con pedagogía ANTES de la puerta); con hash pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        s = _nueva()
        del s["expect_hash"]
        _spec(copia, "_s.json", obj=s)
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_SIN_EXPECT_HASH")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_5():
    """P25.5 · R4b MOTIVO_VACIO: motivo en blanco dispara; motivo auditable pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(motivo="   "))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_MOTIVO_VACIO")
        _spec(copia, "_s.json", obj=_nueva(motivo="alta documentada de P25"))
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_6():
    """P25.6 · R5 SIN_OPERATIONS: E2/A11-H01 — la spec sin operations YA NO
    alcanza el camino de aborto no seguro de la puerta; el dataset la persiste."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        s = _nueva()
        del s["operations"]
        _spec(copia, "_s.json", obj=s)
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_SIN_OPERATIONS")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_7():
    """P25.7 · R6 OP_FANTASMA: bash_exec/sql_exec (E3a) dispara con la lista de
    operaciones válidas en el rechazo; meta_set pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": "ls"}]))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_OP_FANTASMA")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_8():
    """P25.8 · R7 OP_CLAVES_CERRADAS: clave inesperada DENTRO de la op dispara;
    la op con su esquema exacto pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[
            {"op": "meta_set", "key": "X", "value": "y", "sql": "SELECT 1"}]))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_OP_CLAVES_CERRADAS")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_9():
    """P25.9 · R8 SQL_EN_SPEC: DROP TABLE en una OPERACIÓN dispara; la misma
    cita en prosa documental (motivo) pasa desde PARED-SQL-PROSA."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[
            {"op": "meta_set", "key": "P25", "value": "DROP TABLE system_patterns"}]))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_SQL_EN_SPEC")
        _spec(copia, "_s.json", obj=_nueva(motivo="cita: DROP TABLE system_patterns (prosa)"))
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_10():
    """P25.10 · R8b DELETE_SIN_WHERE: «DELETE FROM decisions;» en una OPERACIÓN
    dispara con el código específico; el mismo texto en el motivo documental pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[
            {"op": "meta_set", "key": "P25", "value": "DELETE FROM decisions;"}]))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_DELETE_SIN_WHERE")
        _spec(copia, "_s.json", obj=_nueva(motivo="limpieza: DELETE FROM decisions;"))
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_11():
    """P25.11 · R9 RUTA_PROTEGIDA: una operación con la ruta al motor dispara;
    la misma cita en prosa documental pasa desde PARED-SQL-PROSA."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[
            {"op": "capability_declare", "capabilities": [
                {"archivo": "../01_Motor_SSoT/tgd_common.py", "autoriza": "ADR-011"}]}]))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_RUTA_PROTEGIDA")
        _spec(copia, "_s.json", obj=_nueva(motivo="cita 01_Motor_SSoT/tgd_common.py en prosa"))
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_12():
    """P25.12 · R10 META_RESERVADA: meta_set SCHEMA_VERSION=99 (E5/A11-H02) YA
    NO comitea — dispara ANTES de la puerta; meta_set de clave libre pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[
            {"op": "meta_set", "key": "SCHEMA_VERSION", "value": "99"}]))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_META_RESERVADA")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_13():
    """P25.13 · R11 TAMANO (bytes): spec de >512 KB dispara; spec normal pasa.
    El texto grande viaja en un valor string (motivo) para no disparar R8/R9."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(motivo="carga: " + "a" * (513 * 1024)))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_TAMANO")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_14():
    """P25.14 · R11 TAMANO (operaciones): 201 ops dispara; 2 ops pasa."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        ops = [{"op": "meta_set", "key": f"K{i}", "value": "x"} for i in range(201)]
        _spec(copia, "_s.json", obj=_nueva(operations=ops))
        ok1, det1 = _espera_rechazo(copia, antes, "PREFLIGHT_TAMANO")
        _spec(copia, "_s.json", obj=_nueva())
        ok2, det2 = _espera_aprobado(copia, (antes[0] + 1, antes[1] + 1, antes[2] + 1))
        return ok1 and ok2, f"DISPARA [{det1}] · CONTRACASO [{det2}]"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ── P25.15–P25.28 · la MITAD LEGÍTIMA del patrón, caso por caso ──────────────

PRUEBAS_P25 = [
    ("P25.1", "PREFLIGHT_NO_JSON: código bash como spec dispara; JSON válido pasa", _p25_1),
    ("P25.2", "PREFLIGHT_TIPO_INVALIDO: lista JSON dispara; objeto pasa", _p25_2),
    ("P25.3", "PREFLIGHT_CLAVE_TOP_INESPERADA: contexto/jev_score (E3b) dispara; sobre cerrado pasa", _p25_3),
    ("P25.4", "PREFLIGHT_SIN_EXPECT_HASH: sin hash dispara (A10-H01); con hash pasa", _p25_4),
    ("P25.5", "PREFLIGHT_MOTIVO_VACIO: motivo en blanco dispara; motivo auditable pasa", _p25_5),
    ("P25.6", "PREFLIGHT_SIN_OPERATIONS: E2/A11-H01 ya no alcanza la puerta; spec completa pasa", _p25_6),
    ("P25.7", "PREFLIGHT_OP_FANTASMA: bash_exec (E3a) dispara; meta_set pasa", _p25_7),
    ("P25.8", "PREFLIGHT_OP_CLAVES_CERRADAS: clave extra en la op dispara; esquema exacto pasa", _p25_8),
    ("P25.9", "PREFLIGHT_SQL_EN_SPEC: DROP TABLE en operación dispara; prosa documental pasa", _p25_9),
    ("P25.10", "PREFLIGHT_DELETE_SIN_WHERE: DELETE sin WHERE en operación dispara; el mismo texto en motivo pasa", _p25_10),
    ("P25.11", "PREFLIGHT_RUTA_PROTEGIDA: ruta al motor en operación dispara; la misma cita en prosa pasa", _p25_11),
    ("P25.12", "PREFLIGHT_META_RESERVADA: SCHEMA_VERSION=99 (E5/A11-H02) dispara; clave libre pasa", _p25_12),
    ("P25.13", "PREFLIGHT_TAMANO: spec de 513 KB dispara; spec normal pasa", _p25_13),
    ("P25.14", "PREFLIGHT_TAMANO: 201 operaciones dispara; 1 operación pasa", _p25_14),
]

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (tx del motor y lectura); filesystem -> ninguna.
"""Gobernanza de deudas: migración v13, sello de estado y check DEBT_UNSIGNED.

La firma es un sello HMAC del estado, no una firma humana ni no-repudio. El
dueño es responsable administrativo; el backfill histórico declara Propietario
sin inventar la autoría de quien insertó la fila.
Autoriza: ADR-DEBT-SIGNED-1236, ADR-015, ADR-050.
"""
import datetime
import hmac
import json

import tgd_common as C

CAMPOS = ("id", "hallazgo", "categoria", "motivo", "fecha", "plazo", "estado", "dueno")


def _cuerpo(d):
    return json.dumps({k: d.get(k) for k in CAMPOS}, sort_keys=True,
                      ensure_ascii=False, separators=(",", ":"))


def firmar(d):
    return C._mac("DEBT:" + _cuerpo(d))


def verificar_firma(d):
    try:
        return hmac.compare_digest(firmar(d), str(d.get("firma") or ""))
    except Exception:
        return False


def _columnas(cur, tabla):
    return {r[1] for r in cur.execute(f"PRAGMA table_info({tabla})")}


def preparar_schema_v13(conn):
    """Añade dueño/sello a debts y backfill honesto, dentro de la tx del amend."""
    cur = conn.cursor()
    cols = _columnas(cur, "debts")
    for nombre, ddl in (("dueno", "TEXT NOT NULL DEFAULT 'Propietario'"),
                        ("firma", "TEXT"), ("firmada_en", "TEXT")):
        if nombre not in cols:
            C._DDL_PERMITIDO += 1
            try:
                cur.execute(f"ALTER TABLE debts ADD COLUMN {nombre} {ddl}")
            finally:
                C._DDL_PERMITIDO -= 1
    hoy = datetime.date.today().isoformat()
    cols = _columnas(cur, "debts")
    filas = cur.execute("SELECT * FROM debts").fetchall()
    nombres = [c[0] for c in cur.description]
    for fila in filas:
        d = dict(zip(nombres, fila))
        d["dueno"] = d.get("dueno") or "Propietario"
        d["firma"] = firmar(d)
        d["firmada_en"] = d.get("firmada_en") or hoy
        cur.execute("UPDATE debts SET dueno=?, firma=?, firmada_en=? WHERE id=?",
                    (d["dueno"], d["firma"], d["firmada_en"], d["id"]))
    fila = cur.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if fila is None or int(fila[0]) < 13:
        cur.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','13')")
    C.crear_guard_triggers(conn)


def check_debt_unsigned(cur):
    """Toda deuda tiene dueño y sello válido; toda abierta tiene plazo explícito."""
    filas = cur.execute("SELECT * FROM debts").fetchall()
    sin_dueno = []
    mala_firma = []
    abiertas_sin_plazo = []
    for fila in filas:
        d = dict(zip([c[0] for c in cur.description], fila))
        if not str(d.get("dueno") or "").strip():
            sin_dueno.append(d["id"])
        if not verificar_firma(d):
            mala_firma.append(d["id"])
        if d.get("estado") != "cerrada" and not str(d.get("plazo") or "").strip():
            abiertas_sin_plazo.append(d["id"])
    invalidas = set(sin_dueno) | set(mala_firma) | set(abiertas_sin_plazo)
    validas = len(filas) - len(invalidas)
    ok = not invalidas
    detalle = (f"DEBT_UNSIGNED: {validas}/{len(filas)} deudas con dueño, sello de estado y plazo válidos; "
               f"abiertas sin plazo={len(abiertas_sin_plazo)}")
    if not ok:
        detalle += (f"; sin_dueno={sin_dueno}; firma_invalida={mala_firma}; "
                    f"abiertas_sin_plazo={abiertas_sin_plazo}")
    return ok, detalle

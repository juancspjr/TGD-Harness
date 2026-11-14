# -*- coding: utf-8 -*-
# probe_reports.py — SOLO LECTURA. Datos para los 5 informes.
import sqlite3, sys, json, os

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taller", "02_Base_Datos", "tgd_core.db")
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

def rows(sql, p=()):
    return c.execute(sql, p).fetchall()

mode = sys.argv[1] if len(sys.argv) > 1 else "all"

if mode in ("all", "changesets"):
    print("== CHANGESETS por estado ==")
    for r in rows("SELECT estado, COUNT(*) FROM changesets GROUP BY estado ORDER BY 2 DESC"):
        print("  ", r)
    print("== ultimos 10 changesets ==")
    for r in rows("SELECT id, motivo, estado FROM changesets ORDER BY id DESC LIMIT 10"):
        print("  ", r)
    print("== rango de ids ==")
    print("  min/max:", rows("SELECT MIN(id), MAX(id) FROM changesets"))

if mode in ("all", "criteria"):
    print("== CRITERIA: cotejo nulo vs no nulo ==")
    for r in rows("SELECT CASE WHEN cotejo IS NULL OR TRIM(cotejo)='' THEN 'sin_cotejo' ELSE 'con_cotejo' END k, COUNT(*) FROM criteria GROUP BY k"):
        print("  ", r)
    print("== CRITERIA con cotejo LIKE prosa (sin SQL real) ==")
    for r in rows("SELECT code, substr(cotejo,1,70) FROM criteria WHERE cotejo IS NOT NULL AND TRIM(cotejo)<>'' AND upper(cotejo) NOT LIKE '%SELECT%' AND upper(cotejo) NOT LIKE '%COUNT%' ORDER BY code"):
        print("  ", r)
    print("== CRITERIA vacuos: LIKE '%' o COUNT sin comparador ==")
    for r in rows("SELECT code, substr(cotejo,1,90) FROM criteria WHERE cotejo IS NOT NULL AND (cotejo LIKE '%LIKE ''%''%' OR (upper(cotejo) LIKE '%COUNT%' AND cotejo NOT LIKE '%>%' AND cotejo NOT LIKE '%=%' AND cotejo NOT LIKE '%<%')) ORDER BY code"):
        print("  ", r)

if mode in ("all", "decisions"):
    print("== DECISIONS por estado ==")
    for r in rows("SELECT estado, COUNT(*) FROM decisions GROUP BY estado ORDER BY 2 DESC"):
        print("  ", r)
    print("== ultimos 10 decisions ==")
    for r in rows("SELECT id, title, estado, fecha FROM decisions ORDER BY fecha DESC, id DESC LIMIT 10"):
        print("  ", r)
    print("== ADR/PDR recientes ==")
    for r in rows("SELECT id, title, estado FROM decisions WHERE id LIKE 'ADR-%' OR id LIKE 'PDR-%' ORDER BY id DESC LIMIT 12"):
        print("  ", r)

if mode in ("all", "debts"):
    print("== DEBTS por estado ==")
    for r in rows("SELECT estado, COUNT(*) FROM debts GROUP BY estado ORDER BY 2 DESC"):
        print("  ", r)
    print("== DEBTS abiertas (estado <> cerrada) ==")
    for r in rows("SELECT id, categoria, estado, motivo FROM debts WHERE estado NOT IN ('cerrada','saldada') OR estado IS NULL ORDER BY id LIMIT 40"):
        print("  ", r)

if mode in ("all", "tasks"):
    print("== TASKS por estado ==")
    for r in rows("SELECT estado, COUNT(*) FROM tasks GROUP BY estado ORDER BY 2 DESC"):
        print("  ", r)
    print("== TASKS pendientes ==")
    for r in rows("SELECT id, fase, objetivo, prioridad FROM tasks WHERE estado='pendiente' OR estado LIKE 'pend%' ORDER BY prioridad, id LIMIT 30"):
        print("  ", r)

if mode in ("all", "meta"):
    print("== SSOT_META claves (sin valores) ==")
    for r in rows("SELECT key FROM ssot_meta ORDER BY key"):
        print("  ", r[0])
    print("== SSOT_META: longitud de valores (no valores) ==")
    for r in rows("SELECT key, length(value) FROM ssot_meta ORDER BY key"):
        print("  ", r)

if mode in ("all", "findings_r"):
    print("== FINDINGS R1-R7 ==")
    for r in rows("SELECT finding_id, fase, tipo, resultado, veredicto FROM audit_findings WHERE finding_id LIKE '%R1%' OR finding_id LIKE '%R2%' OR finding_id LIKE '%R3%' OR finding_id LIKE '%R4%' OR finding_id LIKE '%R5%' OR finding_id LIKE '%R6%' OR finding_id LIKE '%R7%' OR objetivo LIKE '%R1%' OR objetivo LIKE '%R2%' OR objetivo LIKE '%R3%' OR objetivo LIKE '%R4%' OR objetivo LIKE '%R5%' OR objetivo LIKE '%R6%' OR objetivo LIKE '%R7%' ORDER BY finding_id"):
        print("  ", r)

if mode in ("all", "sep"):
    print("== CONTRACTS: ruta con separador nativo ==")
    for r in rows("SELECT COUNT(*) FROM contracts WHERE ruta_archivo LIKE '%|%' OR ruta_archivo LIKE '%;%' OR ruta_archivo LIKE '%\\%'"):
        print("  contracts con | ; o backslash:", r[0])
    for r in rows("SELECT COUNT(*) FROM views WHERE ruta LIKE '%|%' OR ruta LIKE '%;%' OR ruta LIKE '%\\%'"):
        print("  views con | ; o backslash:", r[0])
    for r in rows("SELECT COUNT(*) FROM dependencies WHERE origen LIKE '%|%' OR destino LIKE '%|%' OR origen LIKE '%;%' OR destino LIKE '%;%' OR origen LIKE '%\\%' OR destino LIKE '%\\%'"):
        print("  dependencies con | ; o backslash:", r[0])
    print("== muestra rutas contracts (5) ==")
    for r in rows("SELECT ruta_archivo FROM contracts LIMIT 5"):
        print("  ", r)
    print("== muestra views (5) ==")
    for r in rows("SELECT id, ruta FROM views LIMIT 5"):
        print("  ", r)

if mode in ("all", "trig_journal"):
    print("== trigger_journal / journal ==")
    for r in rows("SELECT key, length(value) FROM ssot_meta WHERE key LIKE '%journal%' OR key LIKE '%trigger%' OR key LIKE '%JOURNAL%'"):
        print("  ", r)
    for r in rows("SELECT key, length(value) FROM ssot_meta WHERE key LIKE '%MANIFEST%' OR key LIKE '%ANCLA%' OR key LIKE '%NEW%'"):
        print("  META:", r)

if mode in ("all", "patterns"):
    print("== SYSTEM_PATTERNS por estado ==")
    for r in rows("SELECT estado, COUNT(*) FROM system_patterns GROUP BY estado"):
        print("  ", r)
    print("== PATTERN_PROPOSALS por estado ==")
    for r in rows("SELECT estado, COUNT(*) FROM pattern_proposals GROUP BY estado"):
        print("  ", r)

if mode in ("all", "specs"):
    print("== CHANGESET_SPEC: conteo y ultimos 5 ==")
    for r in rows("SELECT COUNT(*), MIN(changeset_id), MAX(changeset_id) FROM changeset_spec"):
        print("  ", r)
    for r in rows("SELECT changeset_id, ts FROM changeset_spec ORDER BY changeset_id DESC LIMIT 5"):
        print("  ", r)

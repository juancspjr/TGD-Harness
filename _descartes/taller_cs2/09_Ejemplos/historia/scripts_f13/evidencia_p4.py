#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# P4 (Diseñador 13, fase 13): evidencia para la primera sesión viva del diario
# de auditoría. Genera dos logs datados en 04_Evidencia_Correcciones/fase13/:
#   EAGER_nacimiento_v13.log  — criterio 5b de P2: las 3 tablas existen tras #159
#   RAG_queries_v13.log       — criterio 6 de P2: las 4 queries RAG de la
#                               propuesta §3.1 v13.1 ejecutadas 4/4 (D13-A06)
import json
import os
import sqlite3
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db")
LOGDIR = os.path.join(RAIZ, "04_Evidencia_Correcciones", "fase13")

EAGER = [
    ("consulta", "SELECT count(*) FROM sqlite_master WHERE name LIKE 'audit_%' AND type='table'"),
    ("esperado", "3 (nacimiento EAGER: las tablas existen sin esperar evaluación o sesión alguna)"),
    ("contexto", "inmediatamente tras el COMMIT del changeset #159 (SCHEMA_V7); regla adenda v13.1: NO lazy como jev_evaluations"),
    ("version", "SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'"),
]

# Las 4 queries RAG de AUDIT_SCHEMA_PROPOSAL.md §3.1 v13.1 — copiadas LITERALES
# del documento corregido (D13-A06: las formas v13.1 verificadas 4/4 en sandbox).
RAG_QUERIES = [
    ("RAG-1 ¿qué atacó el Auditor N a la deuda X y con qué salida antes/después?",
     "SELECT f.finding_id, f.comando, f.antes, f.despues, f.resultado "
     "FROM audit_findings f JOIN audit_sessions s ON f.session_id = s.session_id "
     "WHERE s.rol_emisor='auditor' AND s.fase=13 AND f.objetivo LIKE '%A11-H01%'"),
    ("RAG-2 ¿qué razonamiento descartó el cierre de Y en la fase N-1?",
     "SELECT r.contenido FROM audit_reasoning r JOIN audit_findings f ON r.finding_id=f.finding_id "
     "WHERE f.objetivo LIKE '%Y%' AND r.tipo_paso='descartada' AND f.fase=12"),
    ("RAG-3 ¿qué deudas son hijas de Z? (relación padre/hijo materializada en audit_reasoning.referencia)",
     "SELECT r.referencia AS deuda_padre, f.objetivo AS deuda_hija, r.contenido "
     "FROM audit_reasoning r JOIN audit_findings f ON r.finding_id = f.finding_id "
     "WHERE f.tipo='deuda' AND r.referencia LIKE 'DEUDA-%'"),
    ("RAG-4 ¿qué fase decidió qué sobre JSON.parse y con qué evidencia?",
     "SELECT f.fase, f.resultado, f.salida_hash FROM audit_findings f "
     "WHERE f.hipotesis LIKE '%JSON.parse%' OR f.objetivo LIKE '%validar_json%'"),
]


def main():
    os.makedirs(LOGDIR, exist_ok=True)
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

    # ── EAGER ──
    lineas = ["Evidencia EAGER (Diseñador 13, fase 13, P2 criterio 5b) — query sobre el taller v13"]
    for etiqueta, sql in [(EAGER[0][0], EAGER[0][1]), (EAGER[2][0], EAGER[3][1])]:
        pass
    n = conn.execute(EAGER[0][1]).fetchone()[0]
    v = conn.execute(EAGER[3][1]).fetchone()[0]
    lineas.append(f"$ {EAGER[0][1]}")
    lineas.append(f"{n}")
    lineas.append(f"$ {EAGER[3][1]}")
    lineas.append(f"{v}")
    lineas.append(f"esperado: {EAGER[1][1]} · real: {n} · veredicto: "
                  + ("CONFORME" if n == 3 else "NO CONFORME"))
    with open(os.path.join(LOGDIR, "EAGER_nacimiento_v13.log"), "w") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))
    eager_ok = n == 3 and v == "7"

    # ── RAG 4/4 ──
    lineas = ["Las 4 queries RAG de AUDIT_SCHEMA_PROPOSAL §3.1 v13.1 ejecutadas contra el "
              "taller v13 (Diseñador 13, fase 13 — regla D13-A06: ninguna query de ejemplo "
              "se publica sin haberse ejecutado)"]
    ok = 0
    for nombre, sql in RAG_QUERIES:
        try:
            filas = conn.execute(sql).fetchall()
            ok += 1
            lineas.append(f"[OK] {nombre}")
            lineas.append(f"     filas: {len(filas)}")
        except sqlite3.Error as exc:
            lineas.append(f"[ERROR] {nombre}: {type(exc).__name__}: {exc}")
    lineas.append(f"resultado: {ok}/4 ejecutables sin error de sintaxis ni de columna — "
                  + ("CONFORME" if ok == 4 else "NO CONFORME"))
    with open(os.path.join(LOGDIR, "RAG_queries_v13.log"), "w") as f:
        f.write("\n".join(lineas) + "\n")
    print()
    print("\n".join(lineas))
    conn.close()
    sys.exit(0 if (eager_ok and ok == 4) else 1)


if __name__ == "__main__":
    main()

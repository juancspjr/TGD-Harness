#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_init.py — Creación del schema SSoT y siembra del estado ORIGINAL (defectuoso).
# Cabecera de conexiones: sqlite3 -> tgd_core.db; importa tgd_seed_data (solo lectura).
# Autoriza: ADR-010 (SSoT), ADR-001 (plantilla canónica), ADR-009 (WAL + Repository).
# Implementa: P1 (Gobierno documental) en su fase de línea base (N0 del despliegue).
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_seed_data as S

SCHEMA = """
CREATE TABLE IF NOT EXISTS ssot_meta (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decisions (
  id             TEXT PRIMARY KEY,
  domain         TEXT NOT NULL CHECK (domain IN ('arquitectura','proceso','flujo de datos')),
  title          TEXT NOT NULL,
  estado         TEXT NOT NULL CHECK (estado IN ('draft','accepted','superseded','retired')),
  fecha          TEXT NOT NULL,
  decision_txt   TEXT NOT NULL,
  nota_enmienda  TEXT,
  supersedes     TEXT,
  replaced_by    TEXT
);
CREATE TABLE IF NOT EXISTS criteria (
  code        TEXT PRIMARY KEY,
  decision_id TEXT NOT NULL REFERENCES decisions(id),
  criterion   TEXT NOT NULL,
  severity    TEXT NOT NULL CHECK (severity IN ('bloqueante','advertencia')),
  cotejo      TEXT NOT NULL,
  superseded_by TEXT
);
CREATE TABLE IF NOT EXISTS processes (
  id          TEXT PRIMARY KEY,
  parent_id   TEXT REFERENCES processes(id),
  level       INTEGER NOT NULL,
  name        TEXT NOT NULL,
  description TEXT NOT NULL,
  rol         TEXT
);
CREATE TABLE IF NOT EXISTS stores (
  id          TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  writer      TEXT NOT NULL REFERENCES processes(id),
  tech        TEXT,
  description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS elements (
  id              TEXT PRIMARY KEY,
  formato_dominio TEXT NOT NULL,
  regla           TEXT NOT NULL,
  ref_decision    TEXT REFERENCES decisions(id),
  estado          TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired'))
);
CREATE TABLE IF NOT EXISTS store_records (
  store_id    TEXT NOT NULL REFERENCES stores(id),
  registro    TEXT NOT NULL,
  composicion TEXT NOT NULL,
  PRIMARY KEY (store_id, registro)
);
CREATE TABLE IF NOT EXISTS domain_literals (
  literal TEXT PRIMARY KEY,
  fuente  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS flows (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  nivel       INTEGER NOT NULL,
  etiqueta    TEXT NOT NULL,
  composicion TEXT NOT NULL,
  origen      TEXT NOT NULL,
  destino     TEXT NOT NULL,
  estado      TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired')),
  motivo      TEXT
);
CREATE TABLE IF NOT EXISTS figure_labels (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  nivel       INTEGER NOT NULL,
  etiqueta    TEXT NOT NULL,
  origen      TEXT NOT NULL,
  destino     TEXT NOT NULL,
  estado      TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired')),
  motivo      TEXT
);
CREATE TABLE IF NOT EXISTS dependencies (
  origen     TEXT NOT NULL,
  destino    TEXT NOT NULL,
  tipo_arista TEXT NOT NULL CHECK (tipo_arista IN ('autoriza','implementa','valida','afecta','deriva')),
  PRIMARY KEY (origen, destino, tipo_arista)
);
CREATE TABLE IF NOT EXISTS contracts (
  ruta_archivo  TEXT PRIMARY KEY,
  limite_tamano INTEGER NOT NULL,
  limite_exports INTEGER NOT NULL,
  limite_fanout INTEGER NOT NULL DEFAULT 8,
  simbolos      TEXT NOT NULL,
  conexiones    TEXT NOT NULL,
  refs_nivel1   TEXT NOT NULL,
  version       INTEGER NOT NULL,
  hash_codigo   TEXT NOT NULL,
  generador     TEXT NOT NULL DEFAULT 'ast',
  ts_sincronizado TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS changesets (
  id                 INTEGER PRIMARY KEY AUTOINCREMENT,
  ts                 TEXT NOT NULL,
  motivo             TEXT NOT NULL,
  state_hash_before  TEXT NOT NULL,
  state_hash_after   TEXT NOT NULL,
  cambios            INTEGER NOT NULL,
  estado             TEXT NOT NULL CHECK (estado IN ('aplicado','abortado'))
);
CREATE TABLE IF NOT EXISTS defect_log (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  ts      TEXT NOT NULL,
  fallo_id TEXT NOT NULL,
  code    TEXT NOT NULL,
  detalle TEXT NOT NULL,
  estado  TEXT NOT NULL CHECK (estado IN ('ROJO','VERDE','ABORTADO'))
);
CREATE TABLE IF NOT EXISTS views (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  ruta  TEXT NOT NULL,
  sha256 TEXT NOT NULL,
  ts    TEXT NOT NULL
);
-- NOTA (H06/H07/H08, ADR-012): las tablas v2 (entities, store_writers, debts)
-- NO se crean en la siembra: la siembra reproduce EXACTAMENTE el estado original
-- auditado (hash del changeset #1, 0577e559…) y la migración v2 la aplica
-- tgd_amend.py dentro de su transacción atómica (preparar_schema_v2), que es la
-- única puerta de escritura. Crearlas aquí rompería la reproducibilidad histórica.
CREATE INDEX IF NOT EXISTS idx_flows_nivel ON flows(nivel);
CREATE INDEX IF NOT EXISTS idx_labels_nivel ON figure_labels(nivel);
CREATE INDEX IF NOT EXISTS idx_defectlog_fallo ON defect_log(fallo_id);
"""


def main():
    if os.path.exists(C.DB_PATH):
        print(f"[ABORT] {C.DB_PATH} ya existe: el SSoT no se re-siembra encima "
              f"(event sourcing; usar tgd_apply_change.py para cambios).")
        sys.exit(2)
    conn = C.connect()
    # Fase 12 (A11-H05): ventana DDL para la siembra inicial del SSoT.
    C._DDL_PERMITIDO += 1
    try:
        conn.executescript(SCHEMA)
    finally:
        C._DDL_PERMITIDO -= 1
    cur = conn.cursor()
    cur.executemany("INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)", S.DECISIONS)
    cur.executemany("INSERT INTO criteria VALUES (?,?,?,?,?)", S.CRITERIA)
    cur.executemany("INSERT INTO processes VALUES (?,?,?,?,?,?)", S.PROCESSES)
    cur.executemany("INSERT INTO stores VALUES (?,?,?,?,?)", S.STORES)
    cur.executemany("INSERT INTO elements (id, formato_dominio, regla, ref_decision) VALUES (?,?,?,?)", S.ELEMENTS)
    cur.executemany("INSERT INTO store_records VALUES (?,?,?)", S.STORE_RECORDS)
    cur.executemany("INSERT INTO domain_literals VALUES (?,?)", S.LITERALS)
    cur.executemany("INSERT INTO flows (nivel, etiqueta, composicion, origen, destino) VALUES (?,?,?,?,?)", S.FLOWS)
    # Etiquetas de figura: una fila por (nivel, etiqueta) — "contratos" (nivel 2)
    # es UNA entrada del diccionario con doble ruta (D3 → P2.3 · P6.1), fiel a §8.
    etiquetas = {(n, e): (n, e, o, d) for (n, e, _, o, d) in S.FLOWS}
    labels = list(etiquetas.values()) + [x for x in S.LABELS_EXTRA]
    cur.executemany("INSERT INTO figure_labels (nivel, etiqueta, origen, destino) VALUES (?,?,?,?)", labels)
    cur.executemany("INSERT INTO dependencies VALUES (?,?,?)", S.DEPENDENCIES)
    h = C.state_hash(conn)
    # ssot_meta (fuera del hash de estado): hash publicado, versión y la fila
    # TX_OWNER que exige el guard de disparadores H02 desde la siembra.
    cur.execute("INSERT INTO ssot_meta VALUES ('GLOBAL_STATE_HASH', ?)", (h,))
    cur.execute("INSERT INTO ssot_meta VALUES ('SSOT_VERSION', '3.0')")
    cur.execute("INSERT INTO ssot_meta VALUES ('FUNDACION', ?)", (S.FUNDACION,))
    cur.execute("INSERT INTO ssot_meta VALUES ('TX_OWNER', '')")
    cur.execute("INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado) "
                "VALUES (datetime('now'), 'Siembra del estado original TGD 2.0 (pre-auditoría), transcrita de la tríada PDF', ?, ?, ?, 'aplicado')",
                (h, h, 0))
    conn.commit()
    # H02/ADR-015: el guard total se instala AL FINAL de la siembra, después de
    # que las tablas están pobladas — desde este instante ninguna escritura
    # externa a las sesiones del motor puede pasar. El sello de procedencia
    # (PRAGMA application_id) marca el archivo como producido por este motor.
    C.crear_guard_triggers(conn)
    C.sellar_app_id(conn)
    conn.commit()
    resumen = {
        "decisions": len(S.DECISIONS), "criteria": len(S.CRITERIA),
        "processes": len(S.PROCESSES), "stores": len(S.STORES),
        "elements": len(S.ELEMENTS), "store_records": len(S.STORE_RECORDS),
        "flows (rutas)": len(S.FLOWS), "flows (entradas únicas)": len(etiquetas),
        "figure_labels": len(labels),
        "dependencies": len(S.DEPENDENCIES),
    }
    print("[INIT] Schema SSoT creado y sembrado (estado ORIGINAL, pre-auditoría):")
    for k, v in resumen.items():
        print(f"       {k:24s} {v}")
    print(f"[INIT] figure_labels = {len(labels)} etiquetas vs {len(etiquetas)} entradas únicas  "
          f"(65 vs 64: la matemática del falso verde F01)")
    print(f"[INIT] GLOBAL_STATE_HASH (estado original): {h}")
    C.checkpoint_cerrado(conn)
    print(f"[INIT] WAL checkpoint ejecutado; base autocontenida en {C.DB_PATH}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
# probe_schema.py — SOLO LECTURA. Muestra columnas de tablas clave.
import sqlite3, sys, json, os

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taller", "02_Base_Datos", "tgd_core.db")
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
for t in ["changesets", "changeset_outcome", "criteria", "decisions", "debts", "tasks",
          "ssot_meta", "audit_findings", "contracts", "views", "dependencies", "changeset_spec",
          "system_patterns", "pattern_proposals", "preflight_rejects"]:
    cols = [r[1] for r in c.execute(f"PRAGMA table_info(\"{t}\")")]
    print(f"{t}: {json.dumps(cols, ensure_ascii=False)}")

# -*- coding: utf-8 -*-
import sqlite3
x = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
print("max:", x.execute("SELECT MAX(id) FROM changesets").fetchone()[0])
for r in x.execute("SELECT id, estado, substr(motivo,1,70) FROM changesets ORDER BY id DESC LIMIT 3"):
    print(" ", tuple(r))
for r in x.execute("SELECT id, fase, estado, changeset_id FROM tasks WHERE id LIKE 'MEM-TELEMETRIA-%' ORDER BY id DESC LIMIT 3"):
    print("  task:", tuple(r))
print("gsh:", x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0][:16])
x.close()

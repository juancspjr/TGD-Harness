# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
for r in c.execute("SELECT id, estado, substr(motivo,1,110), state_hash_after FROM changesets ORDER BY id DESC LIMIT 3"):
    print(tuple(r))
print("gsh", c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0])
print("capabilities table?", c.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='capabilities'").fetchone()[0])
print("criteria cols:", [r[1] for r in c.execute("PRAGMA table_info(criteria)")])
c.close()

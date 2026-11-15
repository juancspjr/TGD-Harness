# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
t = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'capab%' ORDER BY name")]
print("tablas:", t)
for x in t:
    print(" ", x, c.execute("SELECT COUNT(*) FROM " + x).fetchone()[0])
print("estados cap:", c.execute("SELECT estado, COUNT(*) FROM capabilities GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("estados crit:", c.execute("SELECT contraejemplo_estado, COUNT(*) FROM criteria GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("schema:", c.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone())
for k in ("TECHO_AMEND", "TECHO_AMEND_PROXIMO", "CAPACIDADES_SIN_NEGATIVA_DESDE"):
    print(" ", k, c.execute("SELECT value FROM ssot_meta WHERE key=?", (k,)).fetchone())
print("tasks 525:", c.execute("SELECT id, fase, estado, changeset_id FROM tasks WHERE changeset_id IN (525,526)").fetchall())
print("deuda:", c.execute("SELECT id, estado FROM debts WHERE id='DEUDA-DIVISION-AMEND'").fetchall())
c.close()

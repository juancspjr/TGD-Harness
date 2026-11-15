# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
for t in ("changeset_spec", "capabilities", "capability_modules"):
    print(t, [r[1] for r in c.execute(f"PRAGMA table_info({t})")])
print("cap ventana:", c.execute("SELECT id, estado, COALESCE(ventana,'(null)'), COALESCE(elements_ref,'') FROM capabilities ORDER BY id").fetchall())
print("ejecutados por cap:", c.execute("SELECT capability_id, COUNT(*) FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code WHERE cr.contraejemplo_estado='EJECUTADO' GROUP BY 1").fetchall())
c.close()

# -*- coding: utf-8 -*-
"""O7 · evidencia read-only: tareas huérfanas + estado de las deudas a registrar."""
import json, sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
q = ("SELECT t.id, t.changeset_id, c.estado FROM tasks t LEFT JOIN changesets c "
     "ON c.id=t.changeset_id WHERE t.changeset_id IS NOT NULL "
     "AND (c.id IS NULL OR c.estado!='aplicado') ORDER BY t.id")
rows = [list(r) for r in x.execute(q)]
total = x.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
deudas = {r[0]: {"estado": r[1], "motivo": (r[2] or "")[:80]} for r in x.execute(
    "SELECT id, estado, motivo FROM debts WHERE id IN ('O2-PRUEBA-DECISIVA', "
    "'HIJO-MANIFIESTO-VIEJO', 'CONSTRUCTOR-NID-ABORTO')")}
x.close()
res = {"tareas_total": total, "huerfanas": len(rows), "tareas": rows,
       "abortados": 81, "deudas": deudas,
       "regla": "una spec se construye DESPUES del rollback; el ancla de tarea se "
                "verifica contra el changeset aplicado (no el nid previo al aborto)"}
Path(r"C:\Users\juancarlos\TGD\estado\O7_HUERFANAS.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: res[k] for k in ("tareas_total", "huerfanas", "deudas")},
                 ensure_ascii=False, indent=1))

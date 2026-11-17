# -*- coding: utf-8 -*-
"""O7 · tareas huérfanas (changeset inexistente o abortado) + fila de capacidad f11c."""
import json, sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
print("CAPS:")
for r in x.execute("SELECT id, name, substr(descripcion,1,80), estado FROM capabilities"):
    if any(k in (r[0] + r[1]).lower() for k in ("f11c", "p26", "battery")):
        print(tuple(r))
q = ("SELECT t.id, t.changeset_id, c.estado FROM tasks t LEFT JOIN changesets c "
     "ON c.id=t.changeset_id WHERE t.changeset_id IS NOT NULL "
     "AND (c.id IS NULL OR c.estado!='aplicado')")
rows = list(x.execute(q))
print("HUERFANAS:", len(rows), "de", x.execute("SELECT COUNT(*) FROM tasks").fetchone()[0])
for r in rows:
    print(tuple(r))
print("ABORTADOS:", x.execute("SELECT COUNT(*) FROM changesets WHERE estado='abortado'").fetchone()[0])
x.close()

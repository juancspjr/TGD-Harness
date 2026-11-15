# -*- coding: utf-8 -*-
"""H1/B1 bis: la exigencia de proof rige desde #319; cuantos la incumplen DESPUES de #319."""
import json, sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
rows = x.execute("SELECT cs.changeset_id, cs.spec_json FROM changeset_spec cs "
                 "JOIN changesets c ON c.id=cs.changeset_id WHERE c.estado='aplicado' AND cs.changeset_id>319"
                 ).fetchall()
x.close()
malos = []
for i, s in rows:
    try:
        d = json.loads(s)
    except Exception:
        continue
    imp = d.get("impacto") or {}
    mods = len(imp.get("nodos", [])) + len(imp.get("no_visibles", []))
    bp = isinstance(d.get("battery_proof"), dict)
    if mods > 0 and not bp:
        malos.append(i)
print("post-319:", len(rows), "| con modulos y sin proof:", len(malos), malos[:20])
# y los que no declaran modulos: no exigen proof
sin_mods = 0
for i, s in rows:
    try:
        d = json.loads(s)
    except Exception:
        continue
    imp = d.get("impacto") or {}
    if len(imp.get("nodos", [])) + len(imp.get("no_visibles", [])) == 0:
        sin_mods += 1
print("post-319 sin modulos (proof no exigido):", sin_mods)
(Path(r"C:\Users\juancarlos\TGD") / "estado" / "B1_POST319.json").write_text(json.dumps(
    {"post319": len(rows), "con_modulos_sin_proof": len(malos), "ids": malos[:20],
     "sin_modulos": sin_mods}, ensure_ascii=False, indent=1), encoding="utf-8")

# -*- coding: utf-8 -*-
"""H1/B1 · la forma exige battery_proof: cuantos specs de la poblacion lo traen, por ventana.
Si solo faltan los pre-ley, la coherencia temporal tiene fecha medible."""
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
rows = x.execute("SELECT cs.changeset_id, cs.spec_json FROM changeset_spec cs "
                 "JOIN changesets c ON c.id=cs.changeset_id WHERE c.estado='aplicado' AND cs.changeset_id>176"
                 ).fetchall()
x.close()
def tiene_bp(sjs):
    try:
        d = json.loads(sjs)
    except Exception:
        return False
    return isinstance(d.get("battery_proof"), dict)
tot = len(rows)
con = sum(1 for _, s in rows if tiene_bp(s))
post319 = [(i, s) for i, s in rows if i > 319]
con319 = sum(1 for _, s in post319 if tiene_bp(s))
# cambiosets con modulos declarados (los que SI exigen proof)
def mods(sjs):
    try:
        d = json.loads(sjs)
    except Exception:
        return 0
    imp = d.get("impacto") or {}
    return len(imp.get("nodos", [])) + len(imp.get("no_visibles", []))
con_mods = [(i, s) for i, s in rows if mods(s) > 0]
con_mods_bp = sum(1 for _, s in con_mods if tiene_bp(s))
res = {"poblacion_gt176": tot, "con_battery_proof": con, "sin": tot - con,
       "poblacion_gt319": len(post319), "con_bp_gt319": con319, "sin_bp_gt319": len(post319) - con319,
       "con_modulos_declarados": len(con_mods), "de_esos_con_proof": con_mods_bp,
       "sin_proof_con_modulos": len(con_mods) - con_mods_bp,
       "lectura": ("si los sin_proof coinciden con los que NO declaran modulos, la exigencia es CONDICIONAL y la "
                   "forma la codifica como incondicional: defecto de comparacion, no violacion")}
(R / "estado" / "B1_PROOF_CONDICIONAL.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

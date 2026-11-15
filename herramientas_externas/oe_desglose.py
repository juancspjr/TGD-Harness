# -*- coding: utf-8 -*-
"""Cierre de medicion: (a) unidades 177..319 que la ventana excluye; (b) ADV completo de la copia."""
import json, re, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
# (a) unidades = sobre + ops por changeset aplicado
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
rows = x.execute("SELECT c.id, s.spec_json FROM changesets c JOIN changeset_spec s ON s.changeset_id=c.id "
                 "WHERE c.estado='aplicado' ORDER BY c.id").fetchall()
x.close()
def unidades(sj):
    try:
        d = json.loads(sj)
    except Exception:
        return 0
    return 1 + len([o for o in d.get("operations", []) if isinstance(o, dict)])
u176 = sum(unidades(s) for i, s in rows if i > 176)
u319 = sum(unidades(s) for i, s in rows if i > 319)
print("unidades >176:", u176, "| >319:", u319, "| excluidas por ventana:", u176 - u319)

# (b) ADV completo
D = R / "sandbox" / "OE_FIX"
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace")
ls = (r.stdout or "").splitlines()
adv = next((ls[i + 1].strip() for i, l in enumerate(ls) if l.startswith("[ROJO] ADV-POR-CHANGESET")), "")
print("ADV completo:", adv[:500])
ids = re.findall(r"#(\d+)", adv)
print("changesets citados por ADV:", ids)
json.dump({"unidades_gt176": u176, "unidades_gt319": u319, "excluidas": u176 - u319,
           "adv": adv[:600], "adv_ids": ids},
          open(R / "estado" / "OE_DESGLOSE.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

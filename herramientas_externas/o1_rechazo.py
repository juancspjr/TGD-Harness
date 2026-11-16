# -*- coding: utf-8 -*-
"""O1 · el codigo EXACTO del rechazo de la absorcion de f11c, con su reject_id."""
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B2_F11C_FINAL"
x = sqlite3.connect("file:" + (D / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
rows = x.execute("SELECT reject_id, substr(codigo,1,60), substr(detalle,1,200), substr(spec_sha256,1,12) "
                 "FROM preflight_rejects ORDER BY reject_id DESC LIMIT 5").fetchall()
x.close()
print("ultimos rechazos en la copia del intento:")
for r in rows:
    print(" ", tuple(r))
jl = D / "04_Evidencia_Correcciones" / "preflight_rejected.jsonl"
if jl.is_file():
    ult = jl.read_text(encoding="utf-8", errors="ignore").strip().splitlines()[-1]
    d = json.loads(ult)
    print("jsonl ultimo:", d.get("reject_id"), "|", d.get("code"), "|", str(d.get("detalle"))[:200])
(R / "estado").mkdir(exist_ok=True)
(R / "estado" / "O1_RECHAZO_F11C.json").write_text(json.dumps(
    {"filas": [tuple(r) for r in rows], "jsonl_ultimo": d if jl.is_file() else None},
    ensure_ascii=False, indent=1), encoding="utf-8")

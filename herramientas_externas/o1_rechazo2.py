# -*- coding: utf-8 -*-
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "B2_F11C_FINAL"
x = sqlite3.connect("file:" + (D / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
print("cols:", [r[1] for r in x.execute("PRAGMA table_info(preflight_rejects)")])
cols = [r[1] for r in x.execute("PRAGMA table_info(preflight_rejects)")]
sel = ", ".join(c if c in ("reject_id", "id", "code", "codigo") else f"substr({c},1,120)" for c in cols)
for r in x.execute(f"SELECT {sel} FROM preflight_rejects ORDER BY rowid DESC LIMIT 4"):
    print(tuple(r))
x.close()
jl = D / "04_Evidencia_Correcciones" / "preflight_rejected.jsonl"
if jl.is_file():
    d = json.loads(jl.read_text(encoding="utf-8", errors="ignore").strip().splitlines()[-1])
    print("jsonl:", d.get("reject_id"), "|", d.get("code"), "|", str(d.get("detalle"))[:220])

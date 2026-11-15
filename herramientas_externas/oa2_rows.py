# -*- coding: utf-8 -*-
"""O-A' · los 36 patrones operation: de donde saldria su op_type."""
import json, sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("proposals por estado:", x.execute("SELECT estado, COUNT(*) FROM pattern_proposals GROUP BY 1").fetchall())
filas = x.execute("SELECT patron_id, pattern_type, operation_type, disparador, solucion, origen "
                  "FROM system_patterns ORDER BY patron_id").fetchall()
x.close()
ops = [f for f in filas if f[1] == "operation"]
print("operation:", len(ops), "| procedure:", len(filas) - len(ops))
for f in ops[:8]:
    print(f"  {f[0]:24s} ot={f[2]} | disp={f[3][:50]} | sol={f[4][:60]} | orig={f[5][:30]}")

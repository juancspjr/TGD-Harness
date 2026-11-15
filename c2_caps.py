# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
for f in ("tgd_telemetry.py", "tgd_contract_scan.py", "tgd_preflight.py", "tgd_checks_v2.py",
          "tgd_diagnostic_check.py", "tgd_pattern_arbiter.py", "tgd_amend.py", "tgd_validate.py", "tgd_common.py"):
    r = c.execute("SELECT limite_tamano, limite_exports, limite_fanout FROM contracts WHERE ruta_archivo=?",
                  (f"../01_Motor_SSoT/{f}",)).fetchone()
    size = (T/"01_Motor_SSoT"/f).stat().st_size
    print(f"{f:26s} {size:6d} | cap {r[0]} | headroom {r[0]-size} | exports<= {r[1]} | fanout<= {r[2]}")
c.close()

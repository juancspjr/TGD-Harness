# -*- coding: utf-8 -*-
"""¿Están contratados los módulos que O1/O2 tocan? Solo lectura."""
import os, sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
rutas = [r[0] for r in x.execute("SELECT ruta_archivo FROM contracts")]
x.close()
want = ["tgd_manifest.py", "tgd_battery_f16.py", "tgd_memory.py", "tgd_battery.py",
        "tgd_battery_f8.py", "tgd_battery_f10.py", "tgd_battery_f11b.py",
        "tgd_battery_f11d.py", "tgd_orchestrator.py", "tgd_sanitize.py",
        "tgd_package.py", "tgd_evolve.py", "tgd_microtest_f11.py",
        "tgd_cierre_sesion.py"]
bases = {os.path.basename(r): r for r in rutas}
print({w: bases.get(w) for w in want})
print("contratos:", len(rutas))

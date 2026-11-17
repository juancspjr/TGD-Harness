# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
for r in x.execute("SELECT ruta_archivo, limite_exports, limite_fanout, simbolos, conexiones "
                   "FROM contracts WHERE ruta_archivo LIKE '%f11c%'"):
    print(tuple(r))
x.close()

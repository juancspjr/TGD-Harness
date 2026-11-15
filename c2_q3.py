# -*- coding: utf-8 -*-
import sqlite3, sys
from pathlib import Path
T = Path(r"C:\Users\juancarlos\TGD\taller")
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_common as C
from tgd_contract_scan import ast_sha256
p = T / "01_Motor_SSoT" / "tgd_generate_views.py"
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
h = c.execute("SELECT hash_codigo FROM contracts WHERE ruta_archivo LIKE '%generate_views%'").fetchone()[0]
print("ancla   :", h)
print("file_sha:", C.file_sha256(p))
print("ast_sha :", ast_sha256(p))
print("coincide ancla con file:", h == C.file_sha256(p), "| con ast:", h == ast_sha256(p))
c.close()

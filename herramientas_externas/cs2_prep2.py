# -*- coding: utf-8 -*-
"""CS2 · N-a/N-b con sesion del motor (el UPDATE directo esta bloqueado por el authorizer)."""
import json, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
S = R / "sandbox" / "CS2"
OUT = R / "estado" / "LOTE1_CS2_EVIDENCIA"
sys.path.insert(0, str(S / "01_Motor_SSoT"))
import os
os.chdir(S)
import tgd_common as C
conn = C.connect()
C.abrir_sesion_escritura(conn)
conn.execute("UPDATE changesets SET motivo=? WHERE id=(SELECT MAX(id) FROM changesets)",
             ("prueba CS2: eslabon auxiliar sin fase",))
C.cerrar_sesion_escritura(conn)
C.checkpoint_cerrado(conn)
os.chdir(R)
code = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_spec_gob as G; "
        "print('FASE', G.fase_heredada(r'" + str(S).replace("\\", "\\\\") + "'))")
r = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(S), capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
na = r.stdout.strip()
print("N-a:", na)
code2 = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_pattern_arbiter as A, tgd_spec_gob as G; "
         "G.fase_heredada=lambda r: 'SIN-FASE'; "
         "\ntry:\n A._por_puerta({'spec_version':'1.0','expect_hash':'x','motivo':'x','operations':[]})\n print('NO_ABORTA')\n"
         "except RuntimeError as e:\n print('ABORTA', 'ARBITER_SIN_FASE' in str(e), str(e)[:40])")
import sqlite3
x = sqlite3.connect(f"file:{(S/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
n0 = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]; x.close()
r2 = subprocess.run([sys.executable, "-B", "-c", code2], cwd=str(S), capture_output=True, text=True,
                    encoding="utf-8", errors="replace")
x = sqlite3.connect(f"file:{(S/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
n1 = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]; x.close()
nb = {"fired": r2.stdout.strip()[:70], "sin_eslabon": n0 == n1}
print("N-b:", nb)
res = {"N-a": {"expected": "FASE F22-Q-V8.5", "fired": na, "ok": na == "FASE F22-Q-V8.5"},
       "N-b": {"expected": "ARBITER_SIN_FASE", "fired": nb["fired"], "sin_eslabon": nb["sin_eslabon"],
               "ok": ("ABORTA True" in nb["fired"]) and nb["sin_eslabon"]}}
json.dump(res, open(OUT / "01_negativas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))

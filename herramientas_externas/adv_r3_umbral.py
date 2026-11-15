# -*- coding: utf-8 -*-
"""ADV · R3: atacar el cambio mismo — bajar el umbral a #319 debe dar ROJO retroactivo."""
import os, shutil, sqlite3, subprocess, sys, json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
BASE = R / "sandbox" / "ADV_fix"
D = R / "sandbox" / "ADV_R3_umbral"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(BASE, D)
src = sqlite3.connect(f"file:{(BASE/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_common as C
conn = C.connect()
C.abrir_sesion_escritura(conn)
conn.execute("UPDATE ssot_meta SET value='#319' WHERE key='ADV_UMBRAL'")
C.cerrar_sesion_escritura(conn)
C.checkpoint_cerrado(conn)
os.chdir(R)
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
n = x.execute("SELECT COUNT(*) FROM changeset_spec").fetchone()[0]
x.close()
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace")
lines = (r.stdout or "").splitlines()
det = next((lines[i + 1].strip() for i, l in enumerate(lines) if l.startswith("[ROJO] ADV-POR-CHANGESET")), "")
print("ADV_UMBRAL=#319 →", "ROJO" if det else "VERDE")
print(det[:400])
(R / "estado" / "ADV_R3_UMBRAL.json").write_text(json.dumps(
    {"ataque": "ADV_UMBRAL=#319 (retroactivo)", "resultado": "ROJO" if det else "VERDE",
     "detalle": det, "specs_en_el_diario": n}, ensure_ascii=False, indent=1), encoding="utf-8")

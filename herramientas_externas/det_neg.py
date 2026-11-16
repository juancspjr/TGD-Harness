# -*- coding: utf-8 -*-
"""OBJ 1 · negativa del criterio: base con WAL pendiente.
Copia vieja (archivo, sin WAL) pierde los commits; copia nueva (sqlite backup) los conserva."""
import json, os, shutil, sqlite3, sys, tempfile
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "DET"
DB = D / "02_Base_Datos" / "tgd_core.db"
# 1 · escritura que queda en el WAL (conexion abierta, sin checkpoint)
c = sqlite3.connect(str(DB))
c.execute("PRAGMA journal_mode=WAL")
n0 = c.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]
c.executemany("INSERT INTO defect_log (fallo_id, code, detalle, estado) VALUES (?,?,?,?)",
              [("DET-TEST", "AUDIT_OK", f"wal {i}", "VERDE") for i in range(5)])
c.commit()
n1 = c.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]
wal = Path(str(DB) + "-wal")
print("base defect_log:", n0, "->", n1, "| WAL bytes:", wal.stat().st_size if wal.exists() else 0)
# 2 · copia VIEJA (como el codigo actual: copytree ignora -wal)
viejo = Path(tempfile.mkdtemp(prefix="det_viejo_")) / "t"
shutil.copytree(D, viejo, ignore=lambda d, ns: [n for n in ns if n.endswith((".db-wal", ".db-shm", "__pycache__"))])
cv = sqlite3.connect("file:" + (viejo / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
nv = cv.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]; cv.close()
# 3 · copia NUEVA (sqlite backup)
nuevo = Path(tempfile.mkdtemp(prefix="det_nuevo_")) / "t"
shutil.copytree(D, nuevo, ignore=lambda d, ns: [n for n in ns if n.endswith((".db-wal", ".db-shm", "__pycache__"))])
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_battery as B
B._snapshot_db(str(D), str(nuevo))
cn = sqlite3.connect("file:" + (nuevo / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
nn = cn.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]; cn.close()
c.close()
res = {"base": n1, "copia_vieja": nv, "copia_nueva": nn,
       "vieja_pierde": nv < n1, "nueva_conserva": nn == n1,
       "criterio": "AISLAMIENTO-DEL-OBSERVADOR: la copia se toma con sqlite backup (WAL-safe)",
       "negativa_armada": nv < n1 and nn == n1}
(R / "estado" / "DET_NEGATIVA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

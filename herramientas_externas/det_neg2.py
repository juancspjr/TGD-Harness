# -*- coding: utf-8 -*-
"""OBJ 1 · negativa del criterio sobre base sintetica (sin triggers):
WAL pendiente -> copia vieja pierde filas, copia nueva (sqlite backup) las conserva."""
import json, shutil, sqlite3, sys, tempfile
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "DET"
base = Path(tempfile.mkdtemp(prefix="det_base_")) / "t"
(base / "02_Base_Datos").mkdir(parents=True)
db = base / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(str(db))
c.execute("PRAGMA journal_mode=WAL")
c.execute("CREATE TABLE t (x INTEGER)")
c.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(10)])
c.commit()
n1 = c.execute("SELECT COUNT(*) FROM t").fetchone()[0]
wal = Path(str(db) + "-wal")
print("base:", n1, "| WAL bytes:", wal.stat().st_size if wal.exists() else 0)
def copia_vieja(dst):
    shutil.copytree(base, dst, ignore=lambda d, ns: [n for n in ns if n.endswith(("-wal", "-shm"))])
def copia_nueva(dst):
    shutil.copytree(base, dst, ignore=lambda d, ns: [n for n in ns if n.endswith(("-wal", "-shm"))])
    sys.path.insert(0, str(D / "01_Motor_SSoT"))
    import tgd_battery as B
    B._snapshot_db(str(base), str(dst))
def contar(p):
    x = sqlite3.connect("file:" + (p / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
    try:
        return x.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    except Exception:
        return 0
    finally:
        x.close()
v = Path(tempfile.mkdtemp(prefix="det_v_")) / "t"; copia_vieja(v)
n = Path(tempfile.mkdtemp(prefix="det_n_")) / "t"; copia_nueva(n)
c.close()
res = {"base": n1, "copia_vieja": contar(v), "copia_nueva": contar(n)}
res["vieja_pierde"] = res["copia_vieja"] < n1
res["nueva_conserva"] = res["copia_nueva"] == n1
res["negativa_armada"] = res["vieja_pierde"] and res["nueva_conserva"]
res["criterio"] = "AISLAMIENTO-DEL-OBSERVADOR: la copia se toma con sqlite backup (WAL-safe), no copiando el archivo"
(R / "estado" / "DET_NEGATIVA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

# -*- coding: utf-8 -*-
"""O0-bis · determinismo sobre caf9ac5a: RUN1 vs RUN2, conjuntos de falla."""
import hashlib, json, re, shutil, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
log = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
dst = T / "04_Evidencia_Correcciones" / "OB_RUN2.log"
shutil.copy2(log, dst)
def fallas(p):
    t = Path(p).read_text(encoding="utf-8", errors="ignore")
    return set(re.findall(r"^\[FALLA\] (P\d+(?:\.\d+)?)", t, re.M))
a, b = fallas(T / "04_Evidencia_Correcciones" / "OB_RUN1.log"), fallas(dst)
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
g = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
mx = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
x.close()
res = {"gsh": g, "max": mx,
       "run1": {"n": len(a), "sha": hashlib.sha256((T / "04_Evidencia_Correcciones" / "OB_RUN1.log").read_bytes()).hexdigest()},
       "run2": {"n": len(b), "sha": hashlib.sha256(dst.read_bytes()).hexdigest()},
       "mismo_numero": len(a) == len(b), "conjuntos_identicos": a == b,
       "nuevas": sorted(b - a), "corregidas": sorted(a - b)}
(E / "OB_DETERMINISMO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

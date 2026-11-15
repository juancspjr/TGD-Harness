# -*- coding: utf-8 -*-
"""G0 de BAT-LIFECYCLE y BAT-JSON: medir el estado actual (read-only)."""
import json, re, sqlite3, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
M = T / "01_Motor_SSoT"

sys.path.insert(0, str(M))
import tgd_battery as B
n_pruebas = len(B.PRUEBAS)
mods = {}
for m in M.glob("tgd_battery*.py"):
    s = m.read_text(encoding="utf-8", errors="ignore")
    k = len(re.findall(r'^\s*\("P[0-9]', s, re.M))
    if k:
        mods[m.name] = k

c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
tablas = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%test%' OR name LIKE '%bater%' OR name LIKE '%prueba%')")]
c.close()

# parsers fragiles
frag = []
for m in M.glob("tgd_battery*.py"):
    for n, l in enumerate(m.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if "VEREDICTO" in l or "_linea_veredicto" in l or "_verde_total" in l:
            frag.append(f"{m.name}:{n}: {l.strip()[:110]}")

g0 = {"lifecycle": {"pruebas_registradas": n_pruebas, "por_modulo": mods,
                    "tablas_ciclo_vida": tablas,
                    "hallazgo": "no existe registro de ciclo de vida: PRUEBAS es una lista estatica y el denominador es len(PRUEBAS) fijo",
                    "propuesta": ("tabla battery_lifecycle(test_id PK, estado CHECK active|probation|dormant|retired, "
                                  "motivo, fecha, deuda_id, changeset_id) + op lifecycle_upsert; tgd_package calcula "
                                  "el denominador = COUNT(estado IN ('active','probation'))")},
       "json": {"parsers_de_texto": len(frag), "sitios": frag[:14],
                "hallazgo": ("los tests parsean la salida de validate por lineas ('VEREDICTO:', split, [-1]); "
                             "P25.23 toma el separador como conteo (tgd_battery_f11b.py:260)"),
                "propuesta": "tgd_validate --json {veredicto, n_conformes, n_total, rojos:[{code,detalle}]} y que los tests lean campos"}}
(R / "estado" / "BAT_LIFECYCLE_JSON_G0.json").write_text(json.dumps(g0, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(g0, ensure_ascii=False, indent=1)[:1500])

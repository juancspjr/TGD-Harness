# -*- coding: utf-8 -*-
"""O-A'' · denominador sin el observador + clasificacion D1-D5 de los ROJOS de la copia."""
import json, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "PAT_SEED"
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
desde = x.execute("SELECT value FROM ssot_meta WHERE key='FASE_16_PATTERNS_DESDE'").fetchone()[0]
extra = x.execute("SELECT id, substr(motivo,1,60) FROM changesets WHERE id>534 ORDER BY id").fetchall()
pob = x.execute("SELECT COUNT(*) FROM changesets WHERE estado='aplicado' AND id>?", (int(desde),)).fetchone()[0]
obs = [e[0] for e in extra]
pob_sin = x.execute("SELECT COUNT(*) FROM changesets WHERE estado='aplicado' AND id>? AND id NOT IN (%s)"
                    % ",".join("?" * len(obs)) if obs else
                    "SELECT COUNT(*) FROM changesets WHERE estado='aplicado' AND id>?", (int(desde),) + tuple(obs)).fetchone()[0]
x.close()
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace")
ls = (r.stdout or "").splitlines()
rojos = [(l.split()[1], ls[i + 1].strip()[:150]) for i, l in enumerate(ls) if l.startswith("[ROJO]")]
print("FASE_16_PATTERNS_DESDE:", desde, "| poblacion:", pob, "| observador:", obs, "| sin observador:", pob_sin)
for c, d in rojos:
    print(f"  ROJO {c:24s} {d[:120]}")
res = {"desde": desde, "poblacion": pob, "observador": extra, "poblacion_sin_observador": pob_sin,
       "rojos_copia": rojos,
       "clasificacion": {
           "PATTERN": "D1 defecto de comparacion (mapeo ABORT-002) + D5 anacronismo de la referencia",
           "TASKS": "D3 efecto del observador (tarea del eslabon de medicion sin evidencia suficiente)",
           "GATE-PLAN": "D3 efecto del observador (eslabon de escanar/revalidar sin fase heredada) -> O-E",
           "ADV-POR-CHANGESET": "D3 efecto del observador (mutacion de modulo por el arbitro sin proof enlazado) -> O-E",
           "H01/NEW-02/SPEC-ANCLA": "D4 ancla de publicacion (copia no re-firmada)"}}
(R / "estado" / "OA3_DENOMINADOR.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res["clasificacion"], ensure_ascii=False, indent=1))

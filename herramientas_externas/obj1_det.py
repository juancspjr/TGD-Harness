# -*- coding: utf-8 -*-
"""OBJ 1 · alcance real de DET: que test flipzo y por que mecanismo (WAL)."""
import json, re, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def fallas(p):
    t = Path(p).read_text(encoding="utf-8", errors="ignore")
    return set(re.findall(r"^\[FALLA\] (P\d+(?:\.\d+)?)", t, re.M))
a = fallas(T / "04_Evidencia_Correcciones" / "BATTERY_LOTE2_CS3.log")
b = fallas(T / "04_Evidencia_Correcciones" / "BATTERY_DET.log")
print("antes:", len(a), "| despues:", len(b))
print("corregidas:", sorted(a - b), "| nuevas:", sorted(b - a))
# WAL antes/despues: el log de DET cita el estado
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
wal = Path(str(T / "02_Base_Datos" / "tgd_core.db") + "-wal")
print("WAL actual:", wal.stat().st_size if wal.exists() else 0, "B")
print("jev_evaluations:", x.execute("SELECT COUNT(*), SUM(estado_jev='PASA'), SUM(estado_jev='jev_sin_configurar') FROM jev_evaluations").fetchone())
x.close()
det = json.loads((R / "estado" / "DET_NEGATIVA.json").read_text(encoding="utf-8"))
res = {"corregidas": sorted(a - b), "nuevas": sorted(b - a),
       "mecanismo": ("la copia vieja perdia los commits que vivian en el WAL; el fixture de P27.11 "
                     "comitea la config de JEV y luego copia: sin WAL, la copia nacia sin config -> "
                     "jev_sin_configurar. Con sqlite backup la config viaja -> jev_respuesta_malformada"),
       "wal_negativa": {"base": det["base"], "vieja": det["copia_vieja"], "nueva": det["copia_nueva"]},
       "conclusion": "DET cerro una fuga de estado en TODA copia, no un detalle de f11c"}
(R / "estado" / "DET_ALCANCE.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

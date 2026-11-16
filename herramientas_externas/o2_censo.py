# -*- coding: utf-8 -*-
"""O2 · reconciliar el censo del examen: por modulo vs PRUEBAS (read-only)."""
import json, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import os
os.chdir(T)
import tgd_battery as B
from collections import Counter
mods = Counter(fn.__module__ for _, _, fn in B.PRUEBAS
               if not getattr(fn, "__name__", "").startswith("<lambda>"))
lambdas = [pid for pid, _, fn in B.PRUEBAS if getattr(fn, "__name__", "").startswith("<lambda>")]
print("PRUEBAS:", len(B.PRUEBAS))
print("por modulo (funciones directas):", dict(mods))
print("lambdas (puentes de familia):", len(lambdas), lambdas)
# de las lambdas, cuantas corresponden a f15/f16
puentes = [pid for pid in lambdas if pid in ("P28", "P29", "P30", "P31", "P32")]
print("puentes familia:", puentes)
res = {"total": len(B.PRUEBAS), "por_modulo": dict(mods), "lambdas": len(lambdas),
       "puentes": puentes,
       "nota": ("las lambdas de puente (P28/P29-P32) NO son pruebas propias: delegan en los modulos "
                "de familia, cuyas sub-pruebas ya no se cuentan aparte en PRUEBAS; el censo por modulo "
                "suma sub-pruebas internas que el registro agrupa como 5 entradas")}
(R / "estado" / "CENSO_O2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:700])

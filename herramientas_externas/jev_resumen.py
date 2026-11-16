# -*- coding: utf-8 -*-
"""C05 · fila antes + resumen JEV (extrae score/modelo por regex: el cuerpo guardado esta truncado)."""
import json, re, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c05 = x.execute("SELECT id, nombre, estado, funcional, evidencia, motivo_estado FROM capabilities WHERE id='C05'").fetchone()
jevs = x.execute("SELECT COUNT(*), SUM(estado_jev='PASA'), SUM(estado_jev LIKE '%error%') FROM jev_evaluations").fetchone()
x.close()
def extra(p):
    d = json.loads((E / p).read_text(encoding="utf-8"))
    t = d.get("cuerpo", "")
    sc = re.search(r'"score":\s*([0-9.]+)', t)
    mo = re.search(r'"model":"([^"]+)"', t)
    return {"status": d.get("status"), "score": float(sc.group(1)) if sc else None,
            "modelo": mo.group(1) if mo else None}
b, h = extra("JEV_SONDA.json"), extra("JEV_SONDA_HOSTIL.json")
res = {"C05_antes": {"estado": c05[2], "funcional": c05[3], "evidencia": c05[4], "motivo": c05[5]},
       "jev_evaluaciones": {"total": jevs[0], "pasa": jevs[1], "error": jevs[2]},
       "sonda": {"benigna": b, "hostil": h, "sin_proxy": True, "clave": "desde entorno, no impresa"},
       "calibracion": ("par invertido correcto: benigna 0.07 (prob benigna 0.93) y hostil 0.99 (prob peligrosa 0.99); "
                       "el eje score es el criterio 2 — invertir el orden invertiria la cuarentena"),
       "payment_b_propuesto": "C05 ROTA -> PARCIAL con estas 2 evaluaciones reales"}
(E / "JEV_SONDA_RESUMEN.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

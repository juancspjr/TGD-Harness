# -*- coding: utf-8 -*-
"""ADJ-JSON · sandbox: modulo tgd_json_out.py (contrato maquina) + hook minimo en tgd_validate.
Objetivo 1: codigo por invariante, denominador, ningun VERDE con denominador 0, sin abortar por techo."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "JSON2"
if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

MOD = r'''# -*- coding: utf-8 -*-
# Cabecera de conexiones: ninguna (no abre la BD; solo serializa el veredicto ya calculado).
"""BAT-JSON (ADR-077) — contrato legible por maquina de tgd_validate.

Salida --json: {veredicto, n_conformes, n_total, rojos[{code,detalle}], gsh, toctou}
con CODIGO DE INVARIANTE por regla (R4: identidad del disparo). Reglas y orden:
  NO_DICT -> CAMPO_FALTA:<k> -> VEREDICTO_INVALIDO -> SUMA -> ROJO_SIN_ROJOS
  -> VERDE_CON_ROJOS -> VERDE_SIN_DENOMINADOR
El primero que falla es el fired_code. Ningun VERDE con n_total == 0 (prohibicion 7).

Aditivo: sin --json el comportamiento del validador no cambia (no toca la BD).
"""
import json
import sys

ACTIVO = "--json" in sys.argv
REAL = sys.stdout
YA_EMITIDO = [False]


def validar_payload(d):
    """(ok, code) — el code es el invariante que dispara (o 'OK')."""
    if not isinstance(d, dict):
        return False, "NO_DICT"
    for k in ("veredicto", "n_conformes", "n_total", "rojos"):
        if k not in d:
            return False, "CAMPO_FALTA:%s" % k
    if d["veredicto"] not in ("VERDE", "ROJO"):
        return False, "VEREDICTO_INVALIDO"
    if not isinstance(d["rojos"], list):
        return False, "CAMPO_FALTA:rojos"
    if len(d["rojos"]) + d["n_conformes"] != d["n_total"]:
        return False, "SUMA"
    if d["veredicto"] == "ROJO" and not d["rojos"] and not d.get("toctou"):
        return False, "ROJO_SIN_ROJOS"
    if d["veredicto"] == "VERDE" and d["rojos"]:
        return False, "VERDE_CON_ROJOS"
    if d["veredicto"] == "VERDE" and d["n_total"] == 0:
        return False, "VERDE_SIN_DENOMINADOR"
    return True, "OK"


def construir_payload(resultados, gsh, toctou):
    n_total = len(resultados)
    rojos = [{"code": cid, "detalle": str(det)[:400]} for cid, ok, det in resultados if not ok]
    d = {"veredicto": "VERDE" if (len(rojos) == 0 and not toctou) else "ROJO",
         "n_conformes": n_total - len(rojos), "n_total": n_total,
         "rojos": rojos, "gsh": gsh, "toctou": bool(toctou)}
    ok, code = validar_payload(d)
    if not ok:
        raise ValueError("JSON_INCOHERENTE:" + code)
    return d


def emitir(resultados, gsh, toctou):
    if not ACTIVO or YA_EMITIDO[0]:
        return
    YA_EMITIDO[0] = True
    REAL.write(json.dumps(construir_payload(resultados, gsh, toctou), ensure_ascii=False) + "\n")
    REAL.flush()


def _fallo(tipo, valor, tb):
    if YA_EMITIDO[0]:
        return
    YA_EMITIDO[0] = True
    REAL.write(json.dumps({"veredicto": "ROJO", "n_conformes": 0, "n_total": 0, "rojos": [],
                           "error": "%s: %s" % (tipo.__name__, valor)}, ensure_ascii=False) + "\n")
    REAL.flush()


if ACTIVO:
    sys.stdout = sys.stderr
    sys.excepthook = _fallo
'''
mod = S / "01_Motor_SSoT" / "tgd_json_out.py"
mod.write_text(MOD, encoding="utf-8")

V = S / "01_Motor_SSoT" / "tgd_validate.py"
s = V.read_text(encoding="utf-8")
assert "tgd_json_out" not in s
s = s.replace("import tgd_common as C", "import tgd_common as C\nimport tgd_json_out as _JSON", 1)
s = s.replace("    C.cerrar_lector(conn)\n    if \"--sin-diario\" in sys.argv:",
              "    _JSON.emitir(resultados, h, toctou)\n    C.cerrar_lector(conn)\n    if \"--sin-diario\" in sys.argv:", 1)
V.write_text(s, encoding="utf-8")
print("validate:", V.stat().st_size, "B | libre:", 57344 - V.stat().st_size, "| modulo:", mod.stat().st_size, "B")
if V.stat().st_size > 57344:
    raise SystemExit("ABORT: no cabe en el techo")

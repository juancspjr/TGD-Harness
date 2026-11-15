# -*- coding: utf-8 -*-
"""P1 · reconstruye el sandbox desde el taller (no se confia en el artefacto de 12:32),
aplica v1 (sin codigos) y mide; luego v2 (R4 + denominador) y compara."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "BAT_JSON_P1"
if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

V1 = '''

_JSON_OUT = None


def validar_payload(d):
    if not isinstance(d, dict):
        return False, "no es dict"
    for k in ("veredicto", "n_conformes", "n_total", "rojos"):
        if k not in d:
            return False, f"falta {k}"
    if d["veredicto"] not in ("VERDE", "ROJO"):
        return False, "veredicto invalido"
    if len(d["rojos"]) + d["n_conformes"] != d["n_total"]:
        return False, "n_conformes + len(rojos) != n_total"
    if d["veredicto"] == "ROJO" and not d["rojos"] and not d.get("toctou"):
        return False, "ROJO sin rojos[]"
    if d["veredicto"] == "VERDE" and d["rojos"]:
        return False, "VERDE con rojos[]"
    return True, ""
'''
V2 = '''

_JSON_OUT = None


def validar_payload(d):
    """Coherencia del contrato CON CODIGO DE INVARIANTE (R4).
    Orden: forma -> campos -> veredicto -> suma -> ROJO sin rojos ->
    VERDE con rojos -> VERDE sin denominador."""
    if not isinstance(d, dict):
        return False, "NO_DICT"
    for k in ("veredicto", "n_conformes", "n_total", "rojos"):
        if k not in d:
            return False, f"CAMPO_FALTA:{k}"
    if d["veredicto"] not in ("VERDE", "ROJO"):
        return False, "VEREDICTO_INVALIDO"
    if len(d["rojos"]) + d["n_conformes"] != d["n_total"]:
        return False, "SUMA"
    if d["veredicto"] == "ROJO" and not d["rojos"] and not d.get("toctou"):
        return False, "ROJO_SIN_ROJOS"
    if d["veredicto"] == "VERDE" and d["rojos"]:
        return False, "VERDE_CON_ROJOS"
    if d["veredicto"] == "VERDE" and d["n_total"] == 0:
        return False, "VERDE_SIN_DENOMINADOR"
    return True, "OK"
'''
CASOS = [
    ("J2-a", {"veredicto": "ROJO", "n_conformes": 61, "n_total": 61, "rojos": []}, "ROJO_SIN_ROJOS"),
    ("J2-b", {"veredicto": "ROJO", "n_conformes": 0, "n_total": 0, "rojos": []}, "ROJO_SIN_ROJOS"),
    ("J3", {"veredicto": "ROJO", "n_conformes": 55, "n_total": 61, "rojos": [{"code": "X"}]}, "SUMA"),
    ("J5", {"veredicto": "VERDE", "n_conformes": 60, "n_total": 61, "rojos": [{"code": "X"}]}, "VERDE_CON_ROJOS"),
    ("J6", {"veredicto": "VERDE", "n_conformes": 0, "n_total": 0, "rojos": []}, "VERDE_SIN_DENOMINADOR"),
]

V = S / "01_Motor_SSoT" / "tgd_validate.py"
base = V.read_text(encoding="utf-8")

def medir(impl, etiqueta):
    V.write_text(base.replace("\n\ndef main():", impl + "\n\ndef main():", 1), encoding="utf-8")
    salida = {}
    for nombre, p, esperado in CASOS:
        code = ("import json,sys; sys.path.insert(0,'01_Motor_SSoT'); "
                "import tgd_validate as V; d=json.loads(sys.argv[1]); "
                "ok,msg=V.validar_payload(d); print(ok, msg)")
        r = subprocess.run([sys.executable, "-B", "-c", code, json.dumps(p)], cwd=str(S),
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok, _, msg = (r.stdout.strip().partition(" "))
        salida[nombre] = {"esperado": esperado, "fired": msg.strip(), "aceptado": ok.strip() == "True",
                          "armada": (ok.strip() == "False" and msg.strip() == esperado)}
    return salida

a = medir(V1, "v1")
b = medir(V2, "v2")
res = {"fase_A_v1_sin_codigos": a, "fase_B_v2_con_codigos": b,
       "hueco_J6_en_v1": a["J6"]["aceptado"],
       "hueco_J6_en_v2": b["J6"]["aceptado"],
       "nota": ("v1 acepta VERDE 0/0 sin rojos (VERDE sin denominador, prohibicion 7); v2 lo rechaza. "
                "El orden de reglas deja armables J2-a/J2-b (SUMA pasa) y J3 (SUMA dispara).")}
(R / "estado" / "BAT_JSON_P1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for fase, d in (("A v1", a), ("B v2", b)):
    print(fase)
    for k, v in d.items():
        print(f"   {k:5s} esperado={v['esperado']:22s} fired={v['fired']:22s} armada={v['armada']} aceptado={v['aceptado']}")
print("hueco J6 v1:", res["hueco_J6_en_v1"], "| v2:", res["hueco_J6_en_v2"])

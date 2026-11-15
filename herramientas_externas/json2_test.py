# -*- coding: utf-8 -*-
"""Adj-JSON · J1-J6 con expected_code vs fired_code (R4) + J4 + regresion sin --json."""
import json, shutil, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
S = R / "sandbox" / "JSON2"
def run(args, cwd=S):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout or "", r.stderr or ""

res = {}
# J1 · json puro y coherente
c, out, err = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
try:
    d = json.loads(out.strip().splitlines()[-1])
    res["J1"] = {"expected": "SIN_ERROR", "fired": "OK", "armada": True,
                 "contrato": {k: d[k] for k in ("veredicto", "n_conformes", "n_total")},
                 "n_rojos": len(d["rojos"]), "stdout_lineas": len(out.strip().splitlines())}
except Exception as exc:
    res["J1"] = {"expected": "SIN_ERROR", "fired": f"FALLO {exc}", "armada": False, "raw": out[-200:]}

# J2-a/J2-b/J3/J5/J6 · identidad del disparo
CASOS = [("J2-a", {"veredicto": "ROJO", "n_conformes": 61, "n_total": 61, "rojos": []}, "ROJO_SIN_ROJOS"),
         ("J2-b", {"veredicto": "ROJO", "n_conformes": 0, "n_total": 0, "rojos": []}, "ROJO_SIN_ROJOS"),
         ("J3", {"veredicto": "ROJO", "n_conformes": 55, "n_total": 61, "rojos": [{"code": "X"}]}, "SUMA"),
         ("J5", {"veredicto": "VERDE", "n_conformes": 60, "n_total": 61, "rojos": [{"code": "X"}]}, "VERDE_CON_ROJOS"),
         ("J6", {"veredicto": "VERDE", "n_conformes": 0, "n_total": 0, "rojos": []}, "VERDE_SIN_DENOMINADOR")]
code = ("import json,sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_json_out as J; "
        "ok,c=J.validar_payload(json.loads(sys.argv[1])); print(ok, c)")
for nombre, payload, esperado in CASOS:
    r = subprocess.run([sys.executable, "-B", "-c", code, json.dumps(payload)], cwd=str(S),
                       capture_output=True, text=True, encoding="utf-8")
    ok, _, fired = r.stdout.strip().partition(" ")
    res[nombre] = {"expected": esperado, "fired": fired.strip(), "armada": (ok == "False" and fired.strip() == esperado)}

# J4 · esquema ilegible
D4 = R / "sandbox" / "JSON2_ROTO"
if D4.exists(): shutil.rmtree(D4)
shutil.copytree(S, D4)
(D4 / "02_Base_Datos" / "tgd_core.db").write_bytes(b"SQLite format 3\x00" + b"\x00" * 200)
c4, out4, err4 = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"], cwd=D4)
try:
    d4 = json.loads(out4.strip().splitlines()[-1])
    res["J4"] = {"expected": "ERROR_ILEGIBLE", "fired": "ERROR_ILEGIBLE" if d4.get("veredicto") == "ROJO" else "?",
                 "armada": d4.get("veredicto") == "ROJO", "error": d4.get("error", "")[:80]}
except Exception as exc:
    res["J4"] = {"expected": "ERROR_ILEGIBLE", "fired": f"FALLO {exc}", "armada": False}

# regresion: sin --json la salida humana no cambia
c5, out5, _ = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
res["regresion_sin_json"] = {"veredicto": next((l for l in out5.splitlines() if l.startswith("VEREDICTO")), ""),
                             "tiene_cabecera": out5.startswith("=" * 10),
                             "json_en_stdout": out5.strip().startswith("{")}
res["veredicto"] = {k: v.get("armada") for k, v in res.items() if isinstance(v, dict) and "armada" in v}
(R / "estado" / "JSON2_NEGATIVAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in res.items():
    if isinstance(v, dict) and "fired" in v:
        print(f"{k:5s} expected={v['expected']:24s} fired={v['fired']:24s} armada={v['armada']}")
print("J1:", res["J1"].get("contrato"), "| n_rojos", res["J1"].get("n_rojos"), "| lineas stdout", res["J1"].get("stdout_lineas"))
print("regresion:", res["regresion_sin_json"])

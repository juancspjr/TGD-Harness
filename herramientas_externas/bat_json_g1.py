# -*- coding: utf-8 -*-
"""BAT-JSON · G1: sandbox con validate --json (aditivo) + J1-J4 + auditoria de lectores."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "BAT_JSON"
if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

V = S / "01_Motor_SSoT" / "tgd_validate.py"
s = V.read_text(encoding="utf-8")

HELP = '''

_JSON_OUT = None


def construir_payload(resultados, gsh, toctou):
    """Contrato BAT-JSON: campos estables, contables y coherentes (ADR-077)."""
    n_total = len(resultados)
    rojos = [{"code": cid, "detalle": str(det)[:400]}
             for cid, ok, det in resultados if not ok]
    n_conf = n_total - len(rojos)
    veredicto = "VERDE" if (n_conf == n_total and not toctou) else "ROJO"
    d = {"veredicto": veredicto, "n_conformes": n_conf, "n_total": n_total,
         "rojos": rojos, "gsh": gsh, "toctou": bool(toctou)}
    ok, motivo = validar_payload(d)
    if not ok:
        raise ValueError(f"JSON_INCOHERENTE: {motivo}")
    return d


def validar_payload(d):
    """Coherencia del contrato: sumas, ROJO con rojos, VERDE sin rojos."""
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
s = s.replace("\n\ndef main():", HELP + "\n\ndef main():", 1)
s = s.replace("import os\nimport sys", "import json\nimport os\nimport sys", 1)
assert "import json" in s

s = s.replace(
    'def main():\n    # Cotejo: conexión de SOLO LECTURA',
    'def main():\n'
    '    global _JSON_OUT\n'
    '    _JSON = "--json" in sys.argv\n'
    '    if _JSON:\n'
    '        _JSON_OUT = sys.stdout\n'
    '        sys.stdout = sys.stderr\n'
    '    # Cotejo: conexión de SOLO LECTURA', 1)

s = s.replace(
    '    C.cerrar_lector(conn)\n    if "--sin-diario" in sys.argv:',
    '    _payload = construir_payload(resultados, h, toctou) if _JSON else None\n'
    '    C.cerrar_lector(conn)\n    if "--sin-diario" in sys.argv:\n'
    '        if _JSON:\n'
    '            _JSON_OUT.write(json.dumps(_payload, ensure_ascii=False) + "\\n")\n'
    '            _JSON_OUT.flush()', 1)

s = s.replace(
    '        C.checkpoint_cerrado(conn_w)\n    sys.exit(0 if veredicto == "VERDE" else 1)',
    '        C.checkpoint_cerrado(conn_w)\n'
    '    if _JSON:\n'
    '        _JSON_OUT.write(json.dumps(_payload, ensure_ascii=False) + "\\n")\n'
    '        _JSON_OUT.flush()\n'
    '    sys.exit(0 if veredicto == "VERDE" else 1)', 1)

s = s.replace(
    '    except Exception as exc:\n        print(f"VEREDICTO: ROJO — esquema ilegible: {type(exc).__name__}: {exc}")\n        sys.exit(1)',
    '    except Exception as exc:\n'
    '        if "--json" in sys.argv and _JSON_OUT is not None:\n'
    '            _JSON_OUT.write(json.dumps({"veredicto": "ROJO", "n_conformes": 0, "n_total": 0,\n'
    '                                        "rojos": [], "error": f"{type(exc).__name__}: {exc}"},\n'
    '                                       ensure_ascii=False) + "\\n")\n'
    '            _JSON_OUT.flush()\n'
    '        else:\n'
    '            print(f"VEREDICTO: ROJO — esquema ilegible: {type(exc).__name__}: {exc}")\n'
    '        sys.exit(1)', 1)
V.write_text(s, encoding="utf-8")
print("validate parcheado:", V.stat().st_size, "B")

def run(args, cwd=S):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout or "", r.stderr or ""

# J1 · separadores no se confunden con conteo
c, out, err = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
j1 = {"exit": c, "stdout_es_json": True, "parse": None}
try:
    d = json.loads(out.strip().splitlines()[-1])
    j1["parse"] = {k: d.get(k) for k in ("veredicto", "n_conformes", "n_total")}
    j1["rojos"] = [r["code"] for r in d.get("rojos", [])]
    j1["ok"] = (isinstance(d.get("n_conformes"), int) and isinstance(d.get("n_total"), int)
                and d["n_conformes"] + len(d["rojos"]) == d["n_total"]
                and not any("=" in str(v) for v in (d["n_conformes"], d["n_total"])))
except Exception as exc:
    j1["ok"] = False; j1["error"] = str(exc)
print("J1:", j1)

# J2/J3 · coherencia del contrato (forjados)
sys.path.insert(0, str(S / "01_Motor_SSoT"))
for m in ("tgd_validate",):
    sys.modules.pop(m, None)
import tgd_validate as Vm
j2 = Vm.validar_payload({"veredicto": "ROJO", "n_conformes": 60, "n_total": 61, "rojos": []})
j3 = Vm.validar_payload({"veredicto": "VERDE", "n_conformes": 60, "n_total": 61, "rojos": []})
print("J2:", j2, "| J3:", j3)

# J4 · esquema ilegible → JSON ROJO, no traceback
D4 = R / "sandbox" / "BAT_JSON_ROTO"
if D4.exists(): shutil.rmtree(D4)
shutil.copytree(S, D4)
x = sqlite3.connect(str(D4 / "02_Base_Datos" / "tgd_core.db"))
x.execute("DROP TABLE criteria"); x.commit(); x.close()
(D4 / "02_Base_Datos" / "tgd_core.db").write_bytes(b"SQLite format 3\x00" + b"\x00" * 200)
c4, out4, err4 = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"], cwd=D4)
try:
    d4 = json.loads(out4.strip().splitlines()[-1]); j4 = {"exit": c4, "json": d4.get("veredicto"),
                                                          "error": d4.get("error", "")[:80], "ok": True}
except Exception as exc:
    j4 = {"exit": c4, "ok": False, "error": str(exc), "stderr": err4[-200:]}
print("J4:", j4)

res = {"J1": j1, "J2_PASS": j2, "J3_PASS": j3, "J4": j4,
       "veredicto": {"J1": j1.get("ok"), "J2": j2[0] is False, "J3": j3[0] is False, "J4": j4.get("ok")}}
(R / "estado" / "BAT_JSON_NEGATIVAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO:", json.dumps(res["veredicto"], ensure_ascii=False))

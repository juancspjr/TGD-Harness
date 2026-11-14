# -*- coding: utf-8 -*-
"""P09 · view_progreso cuenta sagas con JOIN tasks (doble-cuenta) vs gate por motivo.
Aplica el metodo del gate (PATRON_FASE sobre changesets.motivo) en copia y compara.
"""
import subprocess, shutil, re, json
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P09"; EV.mkdir(parents=True, exist_ok=True)

def fresh(name):
    dst = SB / name
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(TALLER, dst)
    return dst

def run(copy):
    r = subprocess.run(["python", "-B", "06_Herramientas_Auditor/tgd_view_progreso.py"],
                       cwd=str(copy), capture_output=True, text=True, timeout=120,
                       encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    line = [l for l in out.splitlines() if "sagas V" in l]
    return r.returncode, (line[0] if line else ""), out

res = {}
copy = fresh("P09")
code, linea_antes, _ = run(copy)
res["G0_antes"] = {"exit": code, "sagas_line": linea_antes}
print("ANTES:", linea_antes)

# parche: mismo metodo del gate (PATRON_FASE sobre motivo)
p = copy / "06_Herramientas_Auditor" / "tgd_view_progreso.py"
s = p.read_text(encoding="utf-8")
old = '''    sagas = {}
    for r in con.execute("SELECT t.fase fase, COUNT(*) n FROM changesets c "
                          "LEFT JOIN tasks t ON t.changeset_id = c.id "
                          "GROUP BY t.fase"):
        if r["fase"] and r["fase"].startswith("F22-Q-V"):
            sagas[r["fase"]] = r["n"]'''
new = '''    sagas = {}
    import re as _re
    _patron = _re.compile(r"(F\\d2[A-Z0-9]*(?:-[A-Z0-9]+)*(?:\\.\\d+)?)", _re.ASCII)
    for r in con.execute("SELECT motivo FROM changesets"):
        _m = _patron.search(r["motivo"] or "")
        if _m and _m.group(1).startswith("F22-Q-V"):
            sagas[_m.group(1)] = sagas.get(_m.group(1), 0) + 1'''
assert old in s, "bloque sagas no encontrado"
p.write_text(s.replace(old, new, 1), encoding="utf-8")
code2, linea_despues, _ = run(copy)
res["G1_despues"] = {"exit": code2, "sagas_line": linea_despues}
print("DESPUES:", linea_despues)

def parse(linea):
    return dict(re.findall(r"([A-Z0-9.\-]+)=(\d+)", linea))
a, b = parse(linea_antes), parse(linea_despues)
res["comparacion"] = {"antes": a, "despues": b,
                      "V8_antes": a.get("F22-Q-V8"), "V8_despues": b.get("F22-Q-V8")}
print("V8 antes:", a.get("F22-Q-V8"), "| V8 despues:", b.get("F22-Q-V8"))
res["veredicto"] = "VERDE" if b.get("F22-Q-V8") == "73" else "ROJO"
(EV/"P09_sagas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P09:", res["veredicto"])

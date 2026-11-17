# -*- coding: utf-8 -*-
"""T3 · medición en copia: inventario del 54, detector ampliado en vivo y pre-#557.
No toca el taller vivo."""
import ast, json, os, re, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
MOTOR = T / "01_Motor_SSoT"
sys.path.insert(0, str(MOTOR))
os.chdir(T)
import tgd_common as C

gobernadas = {t for t, _ in C.TABLES}
inv_delete, inv_posix = [], []
COPIA = re.compile(r"DELETE\s+FROM\s+([A-Za-z_][A-Za-z0-9_]*)", re.I)
POSIX = re.compile(r"'(grep|sed|chmod|tee|find|sha256sum)'")
for p in sorted(MOTOR.glob("*.py")):
    src = p.read_text(encoding="utf-8", errors="ignore")
    for m in COPIA.finditer(src):
        if m.group(1) in gobernadas:
            inv_delete.append({"archivo": p.name,
                               "linea": src[:m.start()].count("\n") + 1,
                               "tabla": m.group(1)})
    try:
        tree = ast.parse(src)
    except SyntaxError:
        continue
    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Call):
            d = ast.dump(nodo)
            if "subprocess" in d:
                mm = POSIX.search(d)
                if mm:
                    inv_posix.append({"archivo": p.name, "linea": nodo.lineno,
                                      "cmd": mm.group(1)})
                    break
inv = {"tablas_gobernadas": len(gobernadas), "delete_modulos": sorted({x["archivo"] for x in inv_delete}),
       "delete": inv_delete, "posix_modulos": sorted({x["archivo"] for x in inv_posix}),
       "posix": inv_posix,
       "denominador": len({x["archivo"] for x in inv_delete} | {x["archivo"] for x in inv_posix})}

PATCH_H9 = ("'(grep|sed|chmod|tee|find)'", "'(grep|sed|chmod|tee|find|sha256sum)'")
PATCH_H3 = ('or (("UPDATE " + t) in sql)',
            'or (("UPDATE " + t) in sql) or (("DELETE FROM " + t) in sql)')

def preparar(destino, pre=False):
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(T, destino)
    src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    dst = sqlite3.connect(str(destino / "02_Base_Datos" / "tgd_core.db"))
    src.backup(dst); dst.close(); src.close()
    if pre:
        for rel in ("01_Motor_SSoT/tgd_battery_f11c.py", "01_Motor_SSoT/tgd_telemetry.py",
                    "01_Motor_SSoT/tgd_broker.py"):
            shutil.copy2(R / "custodia" / "backup_o6" / rel, destino / rel)
    p = destino / "01_Motor_SSoT" / "tgd_check_54.py"
    s = p.read_text(encoding="utf-8")
    assert PATCH_H9[0] in s and PATCH_H3[0] in s
    s = s.replace(*PATCH_H9, 1).replace(*PATCH_H3, 1)
    s = s.replace("    if bloqueantes:\n",
                  "    print('BLOCKERS', json.dumps(bloqueantes, ensure_ascii=False))\n"
                  "    if bloqueantes:\n", 1)
    p.write_text(s, encoding="utf-8")
    return destino

def correr(destino):
    code = ("import json,sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C, "
            "tgd_check_54 as C54; c=C.connect(readonly=True); ok,det=C54.check_54(c); "
            "c.close(); print('RESULT', json.dumps({'ok':ok,'det':det}, ensure_ascii=False))")
    r = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(destino),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    blockers = []
    for line in (r.stdout or "").splitlines():
        if line.startswith("BLOCKERS "):
            blockers = json.loads(line[len("BLOCKERS "):])
        if line.startswith("RESULT "):
            res = json.loads(line[len("RESULT "):])
            return {"exit": r.returncode, "resultado": res, "blockers": blockers}
    return {"exit": r.returncode, "stdout": (r.stdout or "")[-800:], "stderr": (r.stderr or "")[-400:]}

live = preparar(R / "sandbox" / "T3_LIVE")
pre = preparar(R / "sandbox" / "T3_PRE", pre=True)
res_live, res_pre = correr(live), correr(pre)
clase = {"H3": "D1 (codigo: clave de BD sin canon)", "H9": "D5 (entorno: comando POSIX-only)"}
nuevos = [{"clase": b[0], "archivo": b[1], "linea": b[2], "valor": str(b[3])[:90],
           "D": clase.get(b[0], "sin_clasificar")} for b in res_live["blockers"]]
pre_clas = [{"clase": b[0], "archivo": b[1], "linea": b[2], "valor": str(b[3])[:90],
             "D": clase.get(b[0], "sin_clasificar")} for b in res_pre["blockers"]]
out = {"inventario": inv, "vivo": {"resultado": res_live["resultado"], "blockers": res_live["blockers"],
                                   "nuevos": nuevos},
       "pre_557": {"resultado": res_pre["resultado"], "blockers": res_pre["blockers"],
                   "clasificacion": pre_clas},
       "criterio": {"pre_ge_2": len(res_pre["blockers"]) >= 2,
                    "vivo_0_nuevos": len(res_live["blockers"]) == 0,
                    "vivo_0_sin_clasificar": all(b["D"] != "sin_clasificar" for b in nuevos)}}
(E / "T3_MEDICION.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])

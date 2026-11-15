# -*- coding: utf-8 -*-
"""C2-D2 · tras #526 aplicado: hallazgos del diario + cierre canonico + validate x2."""
import json, sqlite3, subprocess
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
OUT = E / "C2_FIX_EVIDENCIA"

def run(args, cwd, timeout=1800, extra_env=None):
    import os
    env = dict(os.environ)
    if extra_env:
        env.update(extra_env)
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace", env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

res = {}
c, out = run([str(R / "c2_audit_findings.py")], cwd=T)
(OUT / "03_audit_findings.txt").write_text(out[-4000:], encoding="utf-8")
print("AUDIT:", c, "|", out.strip().replace("\n", " · ")[-200:])
res["audit"] = {"exit": c}
if c != 0:
    raise SystemExit("ABORT: registro de hallazgos fallo")

cierre = {}
for args in (["01_Motor_SSoT/tgd_generate_views.py"],
             ["01_Motor_SSoT/tgd_connections_index.py"],
             ["01_Motor_SSoT/tgd_generate_estado.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args, cwd=T)
    nombre = args[0].split("/")[-1] + "".join("_" + a.strip("-") for a in args[1:])
    (OUT / ("04_" + nombre[:60] + ".txt")).write_text(out[-3000:], encoding="utf-8")
    tail = out.strip().splitlines()[-1][:130] if out.strip() else ""
    cierre[args[0] + str(args[1:])] = c
    print("CIERRE", args[0].split("/")[-1], args[1:], "->", c, "|", tail)
res["cierre"] = cierre

res["validate"] = []
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"], cwd=T)
    (OUT / f"05_validate{k}.txt").write_text(out, encoding="utf-8")
    lines = out.splitlines()
    rojos, det = [], {}
    for i, l in enumerate(lines):
        if l.startswith("[ROJO]"):
            rid = l.split()[1]
            rojos.append(rid)
            det[rid] = lines[i + 1].strip()[:220] if i + 1 < len(lines) else ""
    ver = next((l for l in lines if l.startswith("VEREDICTO")), "")
    res["validate"].append({"exit": c, "veredicto": ver, "rojos": rojos, "detalle": det})
    print(f"VALIDATE{k}:", ver, "| ROJOS:", rojos)
res["A_igual_B"] = res["validate"][0]["veredicto"] == res["validate"][1]["veredicto"]

x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
res["gsh_despues"] = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
res["changesets"] = [tuple(r) for r in x.execute(
    "SELECT id, estado, substr(motivo,1,110), state_hash_after FROM changesets ORDER BY id DESC LIMIT 3")]
res["deliverable"] = tuple(x.execute("SELECT id, nombre, gsh, changeset_id FROM deliverables ORDER BY id DESC LIMIT 1").fetchone())
res["tasks"] = [tuple(r) for r in x.execute("SELECT id, estado, changeset_id FROM tasks WHERE changeset_id IN (525,526)")]
x.close()
(E / "C2_FIX_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh_despues"])
print("changesets:", res["changesets"])
print("deliverable:", res["deliverable"])
print("A==B:", res["A_igual_B"], "| tareas:", res["tasks"])

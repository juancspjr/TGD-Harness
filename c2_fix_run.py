# -*- coding: utf-8 -*-
"""C2-D2 · aplica el fix por la puerta y corre el cierre canonico completo."""
import json, subprocess
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
OUT = E / "C2_FIX_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)
GSH = "bfc240d02ff5b4c5fd1ae9ca7d47fce7a4fea438319f426e07ab2f251d289a9a"

def run(args, timeout=1800, cwd=T):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True,
                       text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def guardar(nombre, texto):
    (OUT / (nombre[:70] + ".txt")).write_text(texto[-6000:], encoding="utf-8")

c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(R / "spec_c2_fix.json")])
guardar("01_preflight", out)
print("PREFLIGHT:", c, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
if c != 0:
    raise SystemExit("ABORT: preflight rechazo (leer como spec)")

c, out = run(["01_Motor_SSoT/tgd_amend.py", str(R / "spec_c2_fix.json"), "--expect-hash", GSH])
guardar("02_amend", out)
print("AMEND:", c, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
if c != 0:
    raise SystemExit("ABORT: amend fallo (leer como spec)")

c, out = run([str(R / "c2_audit_findings.py")], cwd=R)
guardar("03_audit_findings", out)
print("AUDIT:", c, "|", out.strip().replace("\n", " · ")[:160])
if c != 0:
    raise SystemExit("ABORT: registro de hallazgos fallo")

cierre = {}
for args in (["01_Motor_SSoT/tgd_generate_views.py"],
             ["01_Motor_SSoT/tgd_connections_index.py"],
             ["01_Motor_SSoT/tgd_generate_estado.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args)
    nombre = args[0].split("/")[-1] + "".join("_" + a.strip("-") for a in args[1:])
    guardar("04_" + nombre, out)
    tail = out.strip().splitlines()[-1][:130] if out.strip() else ""
    cierre[args[0].split("/")[-1] + str(args[1:])] = c
    print("CIERRE", args[0].split("/")[-1], args[1:], "->", c, "|", tail)

res = {"cierre": cierre, "validate": []}
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"])
    (OUT / f"05_validate{k}.txt").write_text(out, encoding="utf-8")
    lines = out.splitlines()
    rojos, det = [], {}
    for i, l in enumerate(lines):
        if l.startswith("[ROJO]"):
            rid = l.split()[1]
            rojos.append(rid)
            det[rid] = lines[i + 1].strip()[:200] if i + 1 < len(lines) else ""
    ver = next((l for l in lines if l.startswith("VEREDICTO")), "")
    res["validate"].append({"exit": c, "veredicto": ver, "rojos": rojos, "detalle": det})
    print(f"VALIDATE{k}:", ver, "| ROJOS:", rojos)

res["A_igual_B"] = res["validate"][0]["veredicto"] == res["validate"][1]["veredicto"]
import sqlite3
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
res["gsh_despues"] = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
res["changesets"] = [tuple(r) for r in x.execute(
    "SELECT id, estado, substr(motivo,1,110), state_hash_after FROM changesets ORDER BY id DESC LIMIT 3")]
res["deliverable"] = tuple(x.execute("SELECT id, nombre, gsh, changeset_id FROM deliverables ORDER BY id DESC LIMIT 1").fetchone())
x.close()
(E / "C2_FIX_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh_despues"])
print("changesets:", res["changesets"])
print("deliverable:", res["deliverable"])
print("A==B:", res["A_igual_B"])

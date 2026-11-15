# -*- coding: utf-8 -*-
"""M1-M3 · MEM-FASE en sandbox: fase heredada + ancla; sin fase → aborta; dos consultas sin colision."""
import json, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
S = R / "sandbox" / "JSON2"

def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(S), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def maxcs():
    import sqlite3
    x = sqlite3.connect(f"file:{(S/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    tarefas = x.execute("SELECT id, fase, changeset_id FROM tasks WHERE id LIKE 'MEM-TELEMETRIA-%' ORDER BY id").fetchall()
    x.close(); return v, tarefas

antes, _ = maxcs()
c1, out1 = run(["01_Motor_SSoT/tgd_memory.py", "--pre", str(R / "spec_borrador_batjson.json"), "--confirmar-consulta"])
print("M1 consulta 1 exit:", c1, "|", out1.strip()[:160])
d1 = json.loads(out1.splitlines()[0]) if out1.strip().startswith("{") else {}
n1, t1 = maxcs()
c1b, outv1 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
gp1 = [l for l in outv1.splitlines() if l.startswith("[ROJO] GATE-PLAN") or l.startswith("[VERDE] GATE-PLAN")]
c2, out2 = run(["01_Motor_SSoT/tgd_memory.py", "--pre", str(R / "spec_borrador_batjson.json"), "--confirmar-consulta"])
n2, t2 = maxcs()
c2b, outv2 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
gp2 = [l for l in outv2.splitlines() if l.startswith("[ROJO] GATE-PLAN") or l.startswith("[VERDE] GATE-PLAN")]

# M2 · sin fase heredable → SpecSinFase (unidad)
code = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_spec_gob as G; "
        "\ntry:\n G.construir(r'" + str(S).replace('\\', '\\\\') + "', 'x', [], fase='SIN-FASE')\n"
        " print('NO_ABORTA')\nexcept G.SpecSinFase as e:\n print('SPEC_SIN_FASE', str(e)[:40])")
r2 = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(S), capture_output=True, text=True, encoding="utf-8")

res = {"M1": {"exit": c1, "changeset_previsto": d1.get("telemetria", {}).get("changeset_previsto"),
              "max_antes": antes, "max_despues": n1, "tasks": t1, "gate_plan": gp1[:1]},
       "M2": {"fired": r2.stdout.strip()[:60], "armada": "SPEC_SIN_FASE" in r2.stdout},
       "M3": {"exit": c2, "max": n2, "tasks": t2, "gate_plan": gp2[:1],
              "sin_colision": len({t[0] for t in t2}) == len(t2)},
       "veredicto": {"M1_ancla": bool(t1) and "GATE-PLAN" not in (gp1[0] if gp1 else ""),
                     "M2_aborta": "SPEC_SIN_FASE" in r2.stdout,
                     "M3_dos_anclas": len(t2) >= 2 and len({t[0] for t in t2}) == len(t2)}}
(R / "estado" / "MEMFASE_NEGATIVAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))

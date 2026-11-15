# -*- coding: utf-8 -*-
"""O-E red MEMORIA: M1 (consulta con ancla) y M2 (sin fase aborta) sobre la copia OE_FIX."""
import json, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "OE_FIX"
def run(a):
    r = subprocess.run([sys.executable, "-B"] + a, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
antes = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
x.close()
c1, o1 = run(["01_Motor_SSoT/tgd_memory.py", "--pre", str(R / "spec_borrador_bat1.json"), "--confirmar-consulta"])
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
desp = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
m = x.execute("SELECT id, fase, changeset_id FROM tasks WHERE id LIKE 'MEM-TELEMETRIA-%' ORDER BY id DESC LIMIT 1").fetchone()
x.close()
c2, o2 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
gp = next((o2.splitlines()[i + 1].strip() for i, l in enumerate(o2.splitlines())
           if l.startswith("[ROJO] GATE-PLAN")), "VERDE")
code = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_spec_gob as G; "
        "\ntry:\n G.construir(r'" + str(D).replace("\\", "\\\\") + "', 'x', [], fase='SIN-FASE')\n print('NO_ABORTA')\n"
        "except G.SpecSinFase as e:\n print('SPEC_SIN_FASE')")
r = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
res = {"M1": {"antes": antes, "despues": desp, "task": m, "gate_plan": gp[:60],
              "ok": desp == antes + 1 and m is not None and m[1] == "F22-Q-V8.5"},
       "M2": {"fired": r.stdout.strip()[:30], "ok": "SPEC_SIN_FASE" in r.stdout}}
print(json.dumps(res, ensure_ascii=False, indent=1))
(R / "estado" / "OE_MEMORIA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

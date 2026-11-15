# -*- coding: utf-8 -*-
"""O-E · verificacion de las dos redes + integridad + negativa sin fase."""
import json, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "OE_FIX"
def run(a):
    r = subprocess.run([sys.executable, "-B"] + a, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
def q(sql):
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    try:
        return x.execute(sql).fetchall()
    finally:
        x.close()
antes = q("SELECT COALESCE(MAX(id),0) FROM changesets")[0][0]
gsh0 = q("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")[0][0]
c1, o1 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"])
c2, o2 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"])
nuevos = q("SELECT id, substr(motivo,1,60) FROM changesets WHERE id>%d" % antes)
tareas = q("SELECT id, fase, changeset_id FROM tasks WHERE id LIKE 'ARBITER-%'")
print("escanar:", c1, "| revalidar:", c2)
print("eslabones nuevos:", nuevos)
print("tareas ancla:", tareas)
c3, o3 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
ls = o3.splitlines()
rojos = [l.split()[1] for l in ls if l.startswith("[ROJO]")]
gp = next((ls[i + 1].strip() for i, l in enumerate(ls) if l.startswith("[ROJO] GATE-PLAN")), "GATE-PLAN VERDE")
adv = next((ls[i + 1].strip() for i, l in enumerate(ls) if l.startswith("[ROJO] ADV-POR-CHANGESET")), "ADV VERDE")
print("rojos:", rojos)
print("GATE-PLAN:", gp[:200])
print("ADV:", adv[:200])
# negativa sin fase: se monkeypatchea fase_heredada en un subproceso
code = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_pattern_arbiter as A, tgd_spec_gob as G; "
        "G.fase_heredada=lambda r: 'SIN-FASE'; "
        "\ntry:\n A._por_puerta({'spec_version':'1.0','expect_hash':'x','motivo':'x','operations':[]})\n"
        " print('NO_ABORTA')\nexcept RuntimeError as e:\n print('ABORTA', str(e)[:60])")
r = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
n_final = q("SELECT COALESCE(MAX(id),0) FROM changesets")[0][0]
gsh1 = q("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")[0][0]
res = {"escanar": c1, "revalidar": c2, "nuevos": nuevos, "tareas_ancla": tareas,
       "rojos": rojos, "gate_plan": gp[:250], "adv": adv[:250],
       "negativa_sin_fase": r.stdout.strip()[:80],
       "negativa_sin_fase_ok": "ABORTA" in r.stdout and n_final == (nuevos[-1][0] if nuevos else antes),
       "gsh_antes": gsh0[:16], "gsh_despues": gsh1[:16]}
res["criterio"] = {"red_arbitro_sin_gate_plan": "GATE-PLAN" not in rojos,
                   "red_arbitro_sin_adv": "ADV-POR-CHANGESET" not in rojos,
                   "anclas": len(tareas) >= 1,
                   "negativa": res["negativa_sin_fase_ok"]}
(R / "estado" / "OE_LADOS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("CRITERIO:", json.dumps(res["criterio"], ensure_ascii=False))

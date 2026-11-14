# -*- coding: utf-8 -*-
"""V86 · changeset #523: registra la deuda PATTERN_SIN_FORMAS con condicion de cierre.
Por la puerta: preflight -> amend -> cierre (vistas/tarjeta/manifiesto) -> validate x2.
"""
import subprocess, sqlite3, json, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"

def run(cwd, args, timeout=900):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
c.close()
nid = mx + 1
spec = {
  "spec_version": "1.0",
  "expect_hash": gsh,
  "motivo": "F22-Q-V8.5 r3: registra la deuda PATTERN_SIN_FORMAS con condicion de cierre (sembrar operation_type en los 36 patrones; 750 unidades post-umbral) — ROJO honesto declarado",
  "operations": [
    {"op": "debt_insert", "debts": [{
      "id": "DEUDA-PATTERN-SIN-FORMAS",
      "hallazgo": "PATTERN_CONFORMANCE: 0 formas (36 operation con operation_type NULL)",
      "categoria": "ley_motor",
      "motivo": ("El hardening P04 cierra el VERDE 0/0: ahora emite PATTERN_SIN_FORMAS (ROJO honesto). "
                 "Condicion de cierre: sembrar operation_type en los 36 patrones operation + canonical_shape/"
                 "semantic_rules por op; el check examinara 750 unidades post-umbral por primera vez. "
                 "Fase propia G0-G6 (arbitro + AST + semantic_rules)."),
      "fecha": "2026-11-14", "plazo": "fase propia (no en este lote)", "estado": "declarada"}]},
    {"op": "task_upsert", "tareas": [{
      "id": "F22QV85R3-DEUDA-PATTERN", "fase": "F22-Q-V8.5",
      "objetivo": "registrar DEUDA-PATTERN-SIN-FORMAS con condicion de cierre",
      "estado": "completada", "prioridad": 1, "changeset_id": nid,
      "criterio_completitud": "deuda registrada + changeset aplicado",
      "evidencia": "lote V8.5 r3"}]}
  ]
}
p = R / "spec_deuda_v86.json"
p.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", p, "| expect_hash:", gsh[:16], "| next:", nid)
for args in (["01_Motor_SSoT/tgd_preflight.py", str(p)],):
    c, o, e = run(T, args); print("PREFLIGHT", c, (o or e).strip()[:300])
    if c != 0: sys.exit(1)
c, o, e = run(T, ["01_Motor_SSoT/tgd_amend.py", str(p), "--expect-hash", gsh])
print("AMEND", c, (o or e).strip()[-400:])
if c != 0: sys.exit(1)
for args in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_connections_index.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, o, e = run(T, args)
    print("CIERRE", args[0].split("/")[-1], list(args[1:]), c, "|", (o or e).strip().splitlines()[-1][:140] if (o or e).strip() else "")
for k in (1, 2):
    c, o, e = run(T, ["01_Motor_SSoT/tgd_validate.py"])
    print(f"VALIDATE{k}:", [l for l in o.splitlines() if l.startswith("VEREDICTO")],
          "| ROJOs:", [l.split()[1] for l in o.splitlines() if l.startswith("[ROJO]")])

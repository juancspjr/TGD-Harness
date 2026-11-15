# -*- coding: utf-8 -*-
"""BAT · actualiza PLAN_VIGENTE con BAT-F aplicado y el estado de BAT-1..3."""
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
c = sqlite3.connect(f"file:{(R/'taller'/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
q1 = lambda s: c.execute(s).fetchone()[0]
plan = json.loads((E / "PLAN_VIGENTE.json").read_text(encoding="utf-8"))
bf = json.loads((E / "BAT_F_RESULTADO.json").read_text(encoding="utf-8"))
b0b = json.loads((E / "BAT_0B_CONFIRMACION.json").read_text(encoding="utf-8"))
g = json.loads((E / "BAT_G_ANCLAS.json").read_text(encoding="utf-8"))
lif = json.loads((E / "BAT_LIFECYCLE_JSON_G0.json").read_text(encoding="utf-8"))
plan["gsh"] = q1("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")
plan["fase"] = "F22-Q-V8.5 r3 · ADV #528 + BAT-F #529 aplicados; BAT-1 pendiente; BAT-2/3/G en espera"
plan["bat"] = {
    "bat_0": {"total": 21, "G-A": 16, "G-B": 0, "G-C": 1, "G-D": 1,
              "nota": "BAT-0b refuto G-B: 3 pasan a G-A (anclas/GATE-PLAN/ADV del escenario) y P25.23 a G-D (parser)"},
    "bat_f": {"changeset": 529, "gsh": plan["gsh"], "validate": bf["validate"],
              "frescura_desde": bf["frescura_desde"], "deuda_proof_frescura": bf["deuda"]},
    "bat_g": {"veredicto": g["veredicto"], "archivos": g["archivos"]},
    "bat_1": "NO iniciado: 16 tests en 6 modulos, un changeset por modulo + 16 negativas",
    "lifecycle_g0": lif["lifecycle"], "json_g0": {"parsers": lif["json"]["parsers_de_texto"]},
}
plan["actualizado"] = "2026-11-15"
(E / "PLAN_VIGENTE.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("PLAN ok | GSH", plan["gsh"][:16], "| BAT-F", bf["frescura_desde"], bf["deuda"])

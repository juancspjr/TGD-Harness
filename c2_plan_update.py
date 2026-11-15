# -*- coding: utf-8 -*-
"""C2 · actualiza PLAN_VIGENTE.json con el cierre real (sin inventar cifras: todo se mide)."""
import json, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
DB = R / "taller" / "02_Base_Datos" / "tgd_core.db"

def leer(p, default=None):
    p = E / p
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else default

g4 = leer("C2_G4_RESULTADO.json", {})
a10 = leer("C2_BATERIA_A1A10.json", {})
res = leer("C2_RESGUARDO.json", {})
plan = json.loads((E / "PLAN_VIGENTE.json").read_text(encoding="utf-8"))

c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
q1 = lambda s: c.execute(s).fetchone()[0]
datos = {
    "gsh_antes": plan.get("gsh"),
    "gsh": q1("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"),
    "eslabones": {"total": q1("SELECT COUNT(*) FROM changesets"),
                  "aplicados": q1("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"),
                  "abortados": q1("SELECT COUNT(*) FROM changesets WHERE estado='abortado'")},
    "contratos": q1("SELECT COUNT(*) FROM contracts"),
    "criteria": q1("SELECT COUNT(*) FROM criteria"),
    "decisiones": q1("SELECT COUNT(*) FROM decisions"),
    "capacidades": q1("SELECT COUNT(*) FROM capabilities"),
    "deudas_abiertas": q1("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'"),
    "tareas_pendientes": q1("SELECT COUNT(*) FROM tasks WHERE estado='pendiente'"),
    "schema": q1("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'"),
}
c.close()
plan["gsh"] = datos["gsh"]
plan["eslabones"] = datos["eslabones"]
plan["fase"] = "F22-Q-V8.5 r3 · C2 APLICADO (capabilities + CAP-01..05 + fix D2) y verificado"
plan["modo"] = "APLICADO POR LA PUERTA (autorizacion del Propietario, G3/G4)"
plan["c2"] = {
    "changesets": [{"id": 525, "nota": "lote C2 (ADR-074 + capabilities + CAP-01..05 + v12 + techo 61440)"},
                   {"id": 526, "nota": "fix D2: columnas explicitas de criteria en vistas/manifest + 3 deudas"},
                   {"id": 527, "nota": "deuda de bateria y de cobertura adversarial + tarea de cierre"},
                   {"id": 524, "nota": "ABORTADO: criteria de 7 columnas (consumio el id)"}],
    "gsh_antes": "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08",
    "gsh_despues": datos["gsh"],
    "validate": g4.get("validate"),
    "A_igual_B": g4.get("A_igual_B"),
    "a1a10": {"armados": a10.get("armados"), "total": a10.get("total"), "no_armables": a10.get("no_armables")},
    "resguardo": res,
    "datos": datos,
}
plan["actualizado"] = "2026-11-15"
(E / "PLAN_VIGENTE.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("PLAN_VIGENTE actualizado")
print(json.dumps({k: v for k, v in datos.items() if k != "eslabones"}, ensure_ascii=False))
print("eslabones:", datos["eslabones"])

# -*- coding: utf-8 -*-
"""C1.7 · valida la crítica del Propietario contra C1.6 (antes de reclasificar)."""
import json
from collections import Counter
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
d = json.loads((E / "C1_6_FORMAS.json").read_text(encoding="utf-8"))
crits = d["criterios"]

print("=== contraejemplos: distintos y multiplicidad ===")
c = Counter(x["contraejemplo_propuesto"] for x in crits)
print("distintos:", len(c))
for k, n in c.most_common():
    print(f"  {n:3d}  {k[:110]}")

print("\n=== los 6 casos + LEY9 ===")
for code in ("GRAPH_CYCLE", "CRIT-066-1", "CRIT-083-3", "ROOT_MISMATCH", "SIGNATURE_INVALID", "CRIT-065-1-V2", "LEY9-L1"):
    x = next((y for y in crits if y["code"] == code), None)
    if x:
        print(f"--- {code}")
        print("  forma:", x["forma_propuesta"], "| confianza:", x["confianza"])
        print("  contraejemplo:", x["contraejemplo_propuesto"])
        print("  cotejo:", (x["cotejo"] or "")[:220])
        print("  criterion:", (x["criterion"] or "")[:180])

print("\n=== ejecutados vs propuestos ===")
ejecutados = [x["code"] for x in crits if x["code"].endswith("-V2")]
print("V2 (CE1-CE5):", ejecutados, "->", len(ejecutados), "/", len(crits))

print("\n=== discrepancia 24/14 vs 23/15 ===")
plan = json.loads((E / "PLAN_VIGENTE.json").read_text(encoding="utf-8"))
print("PLAN_VIGENTE dice:", plan.get("c1_6_barrido", {}).get("formas"))
print("C1_6_FORMAS por_forma:", d.get("por_forma"))

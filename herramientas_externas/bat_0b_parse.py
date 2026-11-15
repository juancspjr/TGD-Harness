# -*- coding: utf-8 -*-
"""BAT-0b · parsea el volcado: por cada corrida de validate, sus ROJO con codigo."""
import json, re
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
t = (R / "estado" / "BAT_0B_VALIDATES.txt").read_text(encoding="utf-8", errors="ignore")
bloques = t.split("=== RUN ")
runs = []
for b in bloques[1:]:
    head, _, cuerpo = b.partition("===\n")
    rojos = re.findall(r"^\[ROJO\] (\S+)", cuerpo, re.M)
    ver = next((l.strip() for l in cuerpo.splitlines() if l.startswith("VEREDICTO:")), "")
    runs.append({"cwd": head.strip(), "rojos": rojos, "veredicto": ver})
print("corridas:", len(runs))
for i, r in enumerate(runs):
    print(f"{i:2d} {r['rojos']} | {r['veredicto'][:70]}")
(R / "estado" / "BAT_0B_RUNS.json").write_text(json.dumps(runs, ensure_ascii=False, indent=1), encoding="utf-8")

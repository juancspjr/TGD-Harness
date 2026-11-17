# -*- coding: utf-8 -*-
"""Cierre del lote: gobernador con pago (c)/(a), checkpoint veraz y resumen para el auditor."""
import json, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
res = json.loads((E / "O3_RESULTADO.json").read_text(encoding="utf-8"))
gov_p = E / "GOBERNADOR.json"
gov = json.loads(gov_p.read_text(encoding="utf-8"))
gov["fases"] = [f for f in gov["fases"] if f.get("fase") not in ("O1-O2-O4", "O3-REPUBLICACION")]
gov["fases"].append({"fase": "O1-O2-O4", "changeset": 554, "resultado": "c",
                     "nota": "--verificar/--help/sin-args no escriben; publicar explicito; "
                             "medicion fuera del set estable; od_estado lee antes de escribir + "
                             "sha del generador"})
gov["fases"].append({"fase": "O3-REPUBLICACION", "changeset": 555, "resultado": "a",
                     "nota": "NEW-02 cerrado; 61/61 x2; bateria RUN2/RUN3 con NEW-02 VERDE y "
                             "conjuntos de falla identicos"})
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
gov_p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")

# positiva de O4 sobre el checkpoint ya escrito
r = subprocess.run([sys.executable, "-B", str(R / "herramientas_externas" / "od_estado.py"),
                    "--dry-run"], capture_output=True, text=True, encoding="utf-8",
                   errors="replace")
pos = {"exit": r.returncode, "salida": (r.stdout or "")[-900:]}
(E / "O4_POSITIVO_FINAL.json").write_text(json.dumps(pos, ensure_ascii=False, indent=1),
                                         encoding="utf-8")

run2 = res.get("RUN2", {})
run3 = res.get("RUN3", {})
summary = {
    "gsh": json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))["gsh"],
    "max_changeset": json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))["max_changeset"],
    "manifest_sha": res.get("manifest_sha"),
    "validate": res.get("validate2"),
    "run2": {k: run2.get(k) for k in ("conformes", "total", "n_fallas", "sha",
                                      "manifest_sha_antes", "manifest_sha_despues",
                                      "verificar", "validate")},
    "run3": {k: run3.get(k) for k in ("conformes", "total", "n_fallas", "sha",
                                      "manifest_sha_antes", "manifest_sha_despues",
                                      "verificar", "validate")},
    "gobernador": {"sin_pago_consecutivos": gov["sin_pago_consecutivos"],
                   "dispara": gov["dispara"]},
    "o4_positivo": {"exit": pos["exit"]},
}
(E / "O3_RESUMEN.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1),
                                   encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=1))

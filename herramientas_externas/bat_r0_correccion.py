# -*- coding: utf-8 -*-
"""R0 · corrige la atribucion de BAT-0b: ADV-POR-CHANGESET fue artefacto del instrumento."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
d = json.loads((E / "BAT_0B_CONFIRMACION.json").read_text(encoding="utf-8"))

ARTEFACTO = "ADV-POR-CHANGESET"
for pid, t in d["tests"].items():
    reales = [c for c in t["rojos"] if c != ARTEFACTO]
    t["rojos_declarados_originalmente"] = t["rojos"]
    t["rojos_reales_del_escenario"] = reales
    t["artefacto_instrumento"] = [ARTEFACTO] if ARTEFACTO in t["rojos"] else []
    t["explicacion"] = [x for x in t["explicacion"] if not x.startswith(ARTEFACTO)]
    if pid == "P27.13":
        t["explicacion"].append(
            "OBS-1: el fixture del test registra el entregable 'BATERIA_COPIA' con sha256 placeholder y la "
            "regla anti-placeholder (V8.3) lo caza — causa GENUINA de ley posterior, no efecto de PATTERN")
    t["explicacion"].append(
        "ADV-POR-CHANGESET (si aparece): artefacto del instrumento — se instrumento tgd_validate.py en la copia "
        "y su AST dejo de coincidir con el ancla; el ROJO nombra ese archivo, no el escenario")

d["R0"] = {
    "regla": "PROHIBIDO instrumentar/mutar un modulo contratado para observar su salida; se captura por fuera",
    "defecto_medido": ("BAT-0b instrumento tgd_validate.py (Tee de stdout) y el check 60 lo leyo como drift: "
                       "'ADV_DRIFT_SIN_DECLARACION: tgd_validate.py difiere de su ancla AST'"),
    "evidencia": "estado/BAT_0B_VALIDATES.txt (la linea del ROJO nombra tgd_validate.py)",
    "efecto": "1 ROJO ajeno por corrida (5 en total), atribuido por error al escenario del test",
    "correccion": "se retira ADV-POR-CHANGESET de los ROJOs reales; la conclusion G-B=0 se mantiene",
    "ventana": ("clasificacion medida con 60 checks (#529 aun no existia): falta UTC-EXPLICITO en esos runs; "
                "re-confirmar a 61 en la proxima pasada"),
}
d["reclasificacion"]["P27.13"] = "G-A (incluye OBS-1 genuino: fixture con sha placeholder)"
d["G_B_tras_BAT_0b"] = 0
d["G_A"] = 19
d["G_D"] = 1
(E / "BAT_0B_CONFIRMACION.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
for pid, t in d["tests"].items():
    print(pid, "| reales:", t["rojos_reales_del_escenario"], "| artefacto:", t["artefacto_instrumento"])
print("G_A", d["G_A"], "G_B", d["G_B_tras_BAT_0b"], "G_C", d["G_C"], "G_D", d["G_D"])

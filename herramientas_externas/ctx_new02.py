# -*- coding: utf-8 -*-
"""RECUPERAR CONTEXTO · ¿qué archivo rompió NEW-02? firmado vs actual (solo lectura)."""
import hashlib, json, os
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
EV = T / "04_Evidencia_Correcciones"
VIVAS = ["tgd_logs_v6_fix", "tgd_logs_v7_5", "tgd_logs_v10",
         "preflight_rejected.jsonl", "microtest_scoreboard.json", "log_microtest_onboardeado.txt"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

actual = {}
for raiz, _d, archivos in os.walk(EV):
    comp = os.path.relpath(raiz, EV).split(os.sep)
    if any(v in comp for v in VIVAS):
        continue
    for n in sorted(archivos):
        if n in VIVAS:
            continue
        p = Path(raiz) / n
        actual[os.path.relpath(p, EV).replace(os.sep, "/")] = sha(p)

man = json.loads((T / "02_Base_Datos" / "STATE_MANIFEST.json").read_text(encoding="utf-8"))
firmado = man.get("anclajes", {}).get("evidencia", {}).get("archivos", {})
res = {
    "n_firmado": len(firmado), "n_actual": len(actual),
    "agregados_despues_de_firmar": sorted(set(actual) - set(firmado)),
    "borrados_despues_de_firmar": sorted(set(firmado) - set(actual)),
    "modificados": sorted(k for k in set(actual) & set(firmado) if actual[k] != firmado[k]),
    "iguales": actual == firmado,
    "firma_manifiesto": man.get("firma", {}).get("valor", "")[:24],
}
print(json.dumps(res, ensure_ascii=False, indent=1))
(R / "estado" / "CTX_NEW02.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

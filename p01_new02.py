# -*- coding: utf-8 -*-
"""P01 · causa REAL de NEW-02 EVIDENCIA_ANCLA_ROTA: diff _hash_evidencia_estable() vs manifiesto."""
import json, hashlib, os
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
EVID = T / "04_Evidencia_Correcciones"
EVID_VIVAS = ["tgd_logs_v6_fix", "tgd_logs_v7_5", "tgd_logs_v10",
              "preflight_rejected.jsonl", "microtest_scoreboard.json",
              "log_microtest_onboardeado.txt"]

def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()

out = {}
for raiz, _dirs, archivos in os.walk(EVID):
    comp = os.path.relpath(raiz, EVID).split(os.sep)
    if any(v in comp for v in EVID_VIVAS):
        continue
    for nombre in sorted(archivos):
        if nombre in EVID_VIVAS:
            continue
        ruta = Path(raiz) / nombre
        rel = os.path.relpath(ruta, EVID).replace(os.sep, "/")
        out[rel] = h(ruta)

man = json.loads((T/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
firm = man["anclajes"]["evidencia"]["archivos"]
print("actual calculado:", len(out), "| manifest firmado:", len(firm))
only_disk = sorted(set(out) - set(firm))
only_man = sorted(set(firm) - set(out))
diff_sha = sorted(k for k in set(out) & set(firm) if out[k] != firm[k])
print("solo en disco (nuevos no anclados):", len(only_disk))
for k in only_disk[:20]: print("  +", k)
print("solo en manifest (desaparecidos):", len(only_man))
for k in only_man[:20]: print("  -", k)
print("mismo nombre, sha distinto:", len(diff_sha))
for k in diff_sha[:20]: print("  ~", k, firm[k][:12], "->", out[k][:12])

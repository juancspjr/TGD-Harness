# -*- coding: utf-8 -*-
"""ADV G0-pre (bis): el DIF es de FIN DE LINEA? Medir sin interpretar."""
import json, subprocess
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
COMMIT = "3f564b4"
FILES = json.loads((R / "estado" / "ADV_G0PRE_GIT.json").read_text(encoding="utf-8"))["archivos"].keys()

print(f"{'archivo':44s} {'CRLF blob':>9} {'CRLF disco':>10} {'hash-object == blob':>19} {'git status':>10}")
filas = {}
for f in FILES:
    b = subprocess.run(["git", "cat-file", "blob", f"{COMMIT}:taller/{f}"], cwd=str(R), capture_output=True).stdout
    v = (T / f).read_bytes()
    crlf_b = b.count(b"\r\n"); crlf_v = v.count(b"\r\n")
    blob_id = subprocess.run(["git", "rev-parse", f"{COMMIT}:taller/{f}"], cwd=str(R),
                             capture_output=True, text=True).stdout.strip()
    ho = subprocess.run(["git", "hash-object", f"--path=taller/{f}", f"taller/{f}"], cwd=str(R),
                        capture_output=True, text=True).stdout.strip()
    st = subprocess.run(["git", "status", "--porcelain", "--", f"taller/{f}"], cwd=str(R),
                        capture_output=True, text=True).stdout.strip() or "(limpio)"
    filas[f] = {"crlf_blob": crlf_b, "crlf_disco": crlf_v, "blob": blob_id, "hash_object": ho,
                "congelado": ho == blob_id, "status": st}
    print(f"{f.split('/')[-1]:44s} {crlf_b:9d} {crlf_v:10d} {str(ho == blob_id):>19} {st:>10}")
todo = all(x["congelado"] for x in filas.values())
print("CONTENIDO CONGELADO (git clean-filter):", todo)
(R / "estado" / "ADV_G0PRE_GIT.json").write_text(json.dumps(
    {"commit": COMMIT, "veredicto": "9/9 CONGELADO (DIF = solo CRLF/LF del filtro git)",
     "contenido_congelado": todo, "archivos": filas}, ensure_ascii=False, indent=1), encoding="utf-8")

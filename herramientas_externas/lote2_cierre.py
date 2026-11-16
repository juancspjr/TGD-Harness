# -*- coding: utf-8 -*-
"""Cierre LOTE-2: gobernador (b/c/b), checkpoint veraz y resguardo."""
import hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
gov_p = E / "GOBERNADOR.json"
gov = json.loads(gov_p.read_text(encoding="utf-8"))
gov["fases"] = [f for f in gov["fases"] if not str(f.get("fase", "")).startswith("LOTE2")]
gov["fases"] += [
    {"fase": "LOTE2-B5", "changeset": 544, "resultado": "b",
     "nota": "C16/C17 ROTA->PARCIAL (evolve EXIT 0, nucleo 390864 B)"},
    {"fase": "LOTE2-PATTERN-NEG", "changeset": None, "resultado": "c",
     "nota": "negativa estructural dos lados (campo_fantasma / conforme)"},
    {"fase": "LOTE2-JEV", "changeset": 545, "resultado": "b",
     "nota": "C05 ROTA->PARCIAL (jev_ok 0.59 + par invertido 0.07/0.99)"}]
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
gov_p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")
print("gobernador:", sin, "|", [(f["fase"], f["resultado"]) for f in gov["fases"][-3:]])
r = subprocess.run([sys.executable, "-B", str(R / "herramientas_externas" / "od_estado.py")],
                   cwd=str(R), capture_output=True, text=True, encoding="utf-8", errors="replace")
print((r.stdout or "").strip().splitlines()[-1])
ZIP = R / "custodia" / "TGD_V90_LOTE2_RESGUARDO.zip"
VER = R / "sandbox" / "_verify_lote2"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
files = sorted(p for p in T.rglob("*") if p.is_file())
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        info = zipfile.ZipInfo(str(p.relative_to(T)).replace("\\", "/"), date_time=(2026, 11, 16, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, p.read_bytes())
if VER.exists():
    shutil.rmtree(VER)
VER.mkdir(parents=True)
with zipfile.ZipFile(ZIP) as z:
    z.extractall(VER)
def gsh_de(d):
    r = subprocess.run([sys.executable, "-B", "-c",
                        "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C; "
                        "c=C.connect(readonly=True); print(C.state_hash(c))"],
                       cwd=str(d), capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "").strip().splitlines()[-1] if r.returncode == 0 else "ERROR"
gz, gv = gsh_de(VER), gsh_de(T)
res = {"zip": str(ZIP.relative_to(R)), "bytes": ZIP.stat().st_size, "archivos": len(files),
       "sha256": sha(ZIP), "gsh_zip": gz, "gsh_vivo": gv, "iguales": gz == gv, "certificado": False,
       "nota": "resguardo LOTE-2; paquete certificado pendiente de B3"}
(E / "LOTE2_RESGUARDO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("resguardo:", res["sha256"][:16], "| GSH zip==vivo:", res["iguales"], gv[:16])

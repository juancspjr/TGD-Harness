# -*- coding: utf-8 -*-
"""Cierre: gobernador pagado (O-E c, B1 a) + checkpoint re-derivado + resguardo."""
import hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
gov_p = E / "GOBERNADOR.json"
gov = json.loads(gov_p.read_text(encoding="utf-8"))
gov["fases"] = [f for f in gov["fases"] if f.get("fase") not in ("LOTE1-OE", "LOTE1-B1")]
gov["fases"] += [
    {"fase": "LOTE1-OE", "changeset": 535, "resultado": "c",
     "nota": "criterio O-E con contraejemplos en dos redes (memoria M1/M2 y arbitro) + integridad"},
    {"fase": "LOTE1-B1", "changeset": 537, "resultado": "a",
     "nota": "PATTERN cerrado: gate 61/61 en vivo; FP 155/155 y FN armada"}]
sin = 0
for f in reversed(gov["fases"]):
    if f.get("resultado") in ("a", "b", "c"):
        break
    sin += 1
gov["sin_pago_consecutivos"] = sin
gov["dispara"] = sin >= 3
gov_p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")
print("gobernador:", sin, "| fases:", [(f["fase"], f["resultado"]) for f in gov["fases"][-3:]])

# checkpoint veraz (un solo generador)
r = subprocess.run([sys.executable, "-B", str(R / "herramientas_externas" / "od_estado.py")],
                   cwd=str(R), capture_output=True, text=True, encoding="utf-8", errors="replace")
print((r.stdout or "").strip().splitlines()[-2:])

# resguardo
ZIP = R / "custodia" / "TGD_V89_LOTE1_RESGUARDO.zip"
VER = R / "sandbox" / "_verify_lote1"
FECHA = (2026, 11, 15, 0, 0, 0)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
files = sorted(p for p in T.rglob("*") if p.is_file())
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        info = zipfile.ZipInfo(str(p.relative_to(T)).replace("\\", "/"), date_time=FECHA)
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
       "nota": "resguardo del LOTE-1; paquete certificado sigue pendiente de B3 (denominador derivado)"}
(E / "LOTE1_RESGUARDO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("resguardo:", res["sha256"][:16], "| GSH zip==vivo:", res["iguales"], "|", gv[:16])

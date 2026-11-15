# -*- coding: utf-8 -*-
"""ADV · resguardo del estado aplicado (#528): zip + GSH extraido == GSH vivo."""
import hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
ZIP = R / "custodia" / "TGD_V88_ADV_RESGUARDO.zip"
VER = R / "sandbox" / "_verify_adv"
FECHA = (2026, 11, 15, 0, 0, 0)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

files = sorted(p for p in T.rglob("*") if p.is_file())
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        info = zipfile.ZipInfo(str(p.relative_to(T)).replace("\\", "/"), date_time=FECHA)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, p.read_bytes())
print("zip:", ZIP.name, ZIP.stat().st_size, "B | archivos:", len(files), "| sha256:", sha(ZIP))
if VER.exists(): shutil.rmtree(VER)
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
       "nota": "resguardo; no es paquete certificado (bateria 74/95, 21 fallas pre-existentes)"}
print("GSH zip :", gz)
print("GSH vivo:", gv, "| iguales:", res["iguales"])
(R / "estado" / "ADV_RESGUARDO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

# -*- coding: utf-8 -*-
"""C2 · resguardo del estado (NO paquete certificado): zip determinista + GSH extraido == GSH vivo."""
import hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
ZIP = R / "custodia" / "TGD_V87_C2_RESGUARDO.zip"
VER = R / "sandbox" / "_verify_resguardo"
FECHA = (2026, 11, 15, 0, 0, 0)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

files = sorted(p for p in T.rglob("*") if p.is_file())
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        info = zipfile.ZipInfo(str(p.relative_to(T)).replace("\\", "/"), date_time=FECHA)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, p.read_bytes())
print("zip:", ZIP.name, ZIP.stat().st_size, "B | archivos:", len(files), "| sha256:", sha(ZIP))

if VER.exists():
    shutil.rmtree(VER)
VER.mkdir(parents=True)
with zipfile.ZipFile(ZIP) as z:
    z.extractall(VER)
r = subprocess.run([sys.executable, "-B", "-c",
                    "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C; "
                    "c=C.connect(readonly=True); print(C.state_hash(c))"],
                   cwd=str(VER), capture_output=True, text=True, encoding="utf-8")
gsh_zip = (r.stdout or "").strip().splitlines()[-1] if r.returncode == 0 else f"ERROR {r.stderr[-200:]}"
r2 = subprocess.run([sys.executable, "-B", "-c",
                     "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C; "
                     "c=C.connect(readonly=True); print(C.state_hash(c))"],
                    cwd=str(T), capture_output=True, text=True, encoding="utf-8")
gsh_vivo = (r2.stdout or "").strip().splitlines()[-1]
res = {"zip": str(ZIP.relative_to(R)), "bytes": ZIP.stat().st_size, "archivos": len(files),
       "sha256": sha(ZIP), "gsh_zip": gsh_zip, "gsh_vivo": gsh_vivo,
       "iguales": gsh_zip == gsh_vivo, "certificado": False,
       "nota": "resguardo de estado; NO es paquete certificado (bateria pre-publicacion 73/95, condicion pre-existente)"}
print("GSH zip :", gsh_zip)
print("GSH vivo:", gsh_vivo, "| iguales:", res["iguales"])
(R / "estado" / "C2_RESGUARDO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

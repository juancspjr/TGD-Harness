# -*- coding: utf-8 -*-
"""V86 · verifica el paquete extraido: sha256 del zip + GSH del zip == GSH vivo."""
import zipfile, hashlib, sqlite3, shutil
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
z = R / "custodia" / "TGD_V86_LOTE.zip"
print("zip_sha256:", hashlib.sha256(z.read_bytes()).hexdigest())
out = R / "sandbox" / "V86_zip_verify"
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
with zipfile.ZipFile(z) as f:
    f.extractall(out)
    print("miembros:", len(f.namelist()))
dbs = list(out.rglob("02_Base_Datos/tgd_core.db"))
print("db:", dbs[0].relative_to(out) if dbs else None)
if dbs:
    c = sqlite3.connect(f"file:{dbs[0].as_posix()}?mode=ro", uri=True)
    gsh_zip = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    n = c.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
    c.close()
    vivo = sqlite3.connect(f"file:{(R/'taller/02_Base_Datos/tgd_core.db').as_posix()}?mode=ro", uri=True)
    gsh_vivo = vivo.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    vivo.close()
    print("gsh_zip :", gsh_zip)
    print("gsh_vivo:", gsh_vivo)
    print("changesets_zip:", n)
    print("GSH_ZIP_IGUAL_VIVO:", gsh_zip == gsh_vivo)

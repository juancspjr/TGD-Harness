# -*- coding: utf-8 -*-
"""V01 · extrae el durable pre-lote desde el commit git (zip) y verifica sha256/GSH."""
import subprocess, zipfile, shutil, hashlib, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
out = R / "sandbox" / "baseline_bateria"
commit = "c809ecc"
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
z = R / "sandbox" / "baseline_bateria.zip"
if z.exists(): z.unlink()
r = subprocess.run(["git", "archive", "--format=zip", "-o", str(z), commit, "taller"],
                   cwd=str(R), capture_output=True, text=True)
print("git archive exit:", r.returncode, r.stderr[:200])
with zipfile.ZipFile(z) as f:
    f.extractall(out)
    print("miembros:", len(f.namelist()))
db = out / "taller" / "02_Base_Datos" / "tgd_core.db"
print("db:", db.is_file(), "| bytes:", db.stat().st_size if db.is_file() else 0)
if db.is_file():
    print("db_sha256:", hashlib.sha256(db.read_bytes()).hexdigest())
    c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    n = c.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
    c.close()
    print("gsh:", gsh)
    print("changesets:", n)
    print("BASELINE_OK:", hashlib.sha256(db.read_bytes()).hexdigest() == "fa4fee357bfdc13d98e1d910d47fa482f9bc871d0a36fff39033d229a70d9d7b"
          and gsh == "c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112")
# verificar los 9 archivos originales
ARCH = {"01_Motor_SSoT/tgd_contract_scan.py": "fa9d1bdf", "01_Motor_SSoT/tgd_validate.py": "5ddbe9e7",
        "01_Motor_SSoT/tgd_pattern_arbiter.py": "87100714",
        "06_Herramientas_Auditor/tgd_router_intencion.py": "b03ceeb0",
        "06_Herramientas_Auditor/tgd_agents_card.py": "ebe0a0cc",
        "06_Herramientas_Auditor/tgd_view_progreso.py": "0137260d",
        "06_Herramientas_Auditor/tgd_domain_runner.py": "e5ac2268",
        "07_Mecanismos_Dominio/tgd_domain_runner.py": "e5ac2268",
        "06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py": "e5ac2268"}
ok = True
for rel, pref in ARCH.items():
    h = hashlib.sha256((out/"taller"/rel).read_bytes()).hexdigest()
    if not h.startswith(pref):
        ok = False; print("NO ORIGINAL:", rel, h[:16], "esperado", pref)
print("9 archivos originales:", ok)

# -*- coding: utf-8 -*-
"""CS3 · sandbox: config point JEV (clave solo del entorno) y evaluacion real del endpoint."""
import json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "JEV"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
P = D / "01_Motor_SSoT" / "tgd_jev_api.py"
s = P.read_text(encoding="utf-8")
OLD = '    except OSError:\n        pass  # sin .env: defaults (endpoint público, key vacía → jev_unavailable)\n    return cfg'
NEW = ('    except OSError:\n'
       '        pass  # sin .env: defaults\n'
       '    # ADR-082 (config point): la clave SOLO desde el entorno; jamas del .env ni de\n'
       '    # artefactos. Cambiar proveedor/modelo = editar estos defaults, no el codigo.\n'
       '    cfg["TGD_JEV_API_KEY"] = (os.environ.get("TGD_JEV_API_KEY")\n'
       '                              or os.environ.get("OPENROUTER_API_KEY") or "")\n'
       '    return cfg')
assert OLD in s, "no se encontro el final de cargar_env"
P.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("jev parcheado:", P.stat().st_size, "B | env key:", "OPENROUTER_API_KEY" in s)
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_jev_api.py",
                    str(R / "spec_lote2_cs1.json"), "--api"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
print("EXIT:", r.returncode)
print((r.stdout or "").strip()[:600])
print((r.stderr or "").strip()[-200:])

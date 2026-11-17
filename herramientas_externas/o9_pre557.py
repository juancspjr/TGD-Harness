# -*- coding: utf-8 -*-
"""O9 · corre el check 54 (el MISMO detector) sobre el código PRE-#557 en copia.
Los 3 archivos pre-#557 están en custodia/backup_o6/ (sha previos al traspaso)."""
import json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
B = R / "custodia" / "backup_o6"
D = R / "sandbox" / "O9_PRE"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db"))
src.backup(dst)
dst.close(); src.close()
for rel in ("01_Motor_SSoT/tgd_battery_f11c.py", "01_Motor_SSoT/tgd_telemetry.py",
            "01_Motor_SSoT/tgd_broker.py"):
    shutil.copy2(B / rel, D / rel)
code = r'''
import json, sys
sys.path.insert(0, "01_Motor_SSoT")
import tgd_common as C
import tgd_check_54 as C54
conn = C.connect(readonly=True)
ok, det = C54.check_54(conn)
conn.close()
print(json.dumps({"ok": bool(ok), "detalle": det}, ensure_ascii=False))
'''
(D / "_o9.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_o9.py"], cwd=str(D), capture_output=True,
                   text=True, encoding="utf-8", errors="replace")
print("EXIT:", r.returncode)
print((r.stdout or "").strip()[-1200:])
print((r.stderr or "")[-500:])

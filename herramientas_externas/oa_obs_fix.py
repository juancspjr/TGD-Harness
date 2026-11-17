# -*- coding: utf-8 -*-
"""A · OBS-1: sha real del artefacto en el registro de deliverables de f11d."""
import hashlib, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
B = R / "custodia" / "backup_oa_obs"
p = T / "01_Motor_SSoT" / "tgd_battery_f11d.py"
s = p.read_text(encoding="utf-8")
old_imp = '                "import sys, sqlite3\\n"'
new_imp = '                "import hashlib, sys, sqlite3\\n"'
old_ins = ('                "conn.execute(\'INSERT INTO deliverables (nombre, sha256, gsh, "\n'
           '                "changeset_id) VALUES (?,?,?,?)\', (\'BATERIA_COPIA\', \'fixture\', g, cs))\\n"')
new_ins = ('                "sha = hashlib.sha256(open(\'_ok.json\', \'rb\').read()).hexdigest()\\n"\n'
           '                "conn.execute(\'INSERT INTO deliverables (nombre, sha256, gsh, "\n'
           '                "changeset_id) VALUES (?,?,?,?)\', (\'BATERIA_COPIA\', sha, g, cs))\\n"')
print("imp:", s.count(old_imp), "ins:", s.count(old_ins))
assert s.count(old_imp) == 1 and s.count(old_ins) == 1
B.mkdir(parents=True, exist_ok=True)
shutil.copy2(p, B / "tgd_battery_f11d.py")
p.write_text(s.replace(old_imp, new_imp, 1).replace(old_ins, new_ins, 1), encoding="utf-8")
print("sha:", hashlib.sha256(p.read_bytes()).hexdigest()[:16], "bytes:", p.stat().st_size)
c = subprocess.run([sys.executable, "-B", "-m", "py_compile", str(p)], capture_output=True, text=True)
print("COMPILA", c.returncode == 0)

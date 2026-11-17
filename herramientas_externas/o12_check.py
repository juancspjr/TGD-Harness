# -*- coding: utf-8 -*-
"""O3/O12 · cobertura del 54: H9 añade sha256sum; H3 añade la sentencia de borrado."""
import hashlib, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
B = R / "custodia" / "backup_o12"
p = T / "01_Motor_SSoT" / "tgd_check_54.py"
s = p.read_text(encoding="utf-8")
old_h9 = '''re.search(r"'(grep|sed|chmod|tee|find)'", d)'''
new_h9 = '''re.search(r"'(grep|sed|chmod|tee|find|sha256sum)'", d)'''
old_h3 = '''                toca = any((("INTO " + t) in sql) or (("UPDATE " + t) in sql)
                           for t in TABLAS_GOBERNADAS)'''
new_h3 = '''                toca = any((("INTO " + t) in sql) or (("UPDATE " + t) in sql)
                           or (("DELETE FROM " + t) in sql)
                           for t in TABLAS_GOBERNADAS)'''
print("H9:", s.count(old_h9), "H3:", s.count(old_h3))
assert s.count(old_h9) == 1 and s.count(old_h3) == 1
B.mkdir(parents=True, exist_ok=True)
shutil.copy2(p, B / "tgd_check_54.py")
s = s.replace(old_h9, new_h9, 1).replace(old_h3, new_h3, 1)
p.write_text(s, encoding="utf-8")
print("sha:", hashlib.sha256(p.read_bytes()).hexdigest()[:16], "bytes:", p.stat().st_size)
c = subprocess.run([sys.executable, "-B", "-m", "py_compile", str(p)], capture_output=True, text=True)
print("COMPILA", c.returncode == 0)

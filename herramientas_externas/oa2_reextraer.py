# -*- coding: utf-8 -*-
"""O-A' · tras sembrar operation_type: re-extraer la forma con el arbitro (drift stale) y re-medir."""
import json, subprocess, sys, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "PAT_SEED"
def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(D), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
c1, o1 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"])
print("escanar:", c1, "|", o1.strip().splitlines()[-1][:140] if o1.strip() else "")
c2, o2 = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"])
print("revalidar:", c2, "|", o2.strip().splitlines()[-1][:140] if o2.strip() else "")
x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("forms:", x.execute("SELECT patron_id, operation_type, substr(hash_codigo,1,12), requiere_revalidacion "
                          "FROM system_patterns WHERE operation_type IS NOT NULL").fetchall())
x.close()
c3, o3 = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
rojos = [l.split()[1] for l in o3.splitlines() if l.startswith("[ROJO]")]
det = next((o3.splitlines()[i + 1].strip() for i, l in enumerate(o3.splitlines())
            if l.startswith("[ROJO] PATTERN") or l.startswith("[VERDE] PATTERN")), "")
print("rojos:", rojos)
print("PATTERN:", det[:500])
(R / "estado" / "OA2_REEXTRAER.json").write_text(json.dumps(
    {"escanar": o1.strip()[-300:], "revalidar": o2.strip()[-300:], "rojos": rojos,
     "pattern": det[:600]}, ensure_ascii=False, indent=1), encoding="utf-8")

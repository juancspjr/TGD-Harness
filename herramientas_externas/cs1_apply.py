# -*- coding: utf-8 -*-
"""LOTE-2 CS1 · traspaso del detector B5 + preflight + amend."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "B5"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
rel = "01_Motor_SSoT/tgd_evolve.py"
b = R / "custodia" / "backup_lote2" / rel
b.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(T / rel, b)
shutil.copy2(S / rel, T / rel)
assert sha(T / rel) == sha(S / rel)
print("traspaso OK", rel, sha(T / rel)[:16], (T / rel).stat().st_size, "B")
c, o = run(["python", "-B", str(R / "herramientas_externas" / "cs1_spec.py")])
print("spec:", c, o.strip()[:120])
if c != 0:
    raise SystemExit(1)
spec = json.loads((R / "spec_lote2_cs1.json").read_text(encoding="utf-8"))
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(R / "spec_lote2_cs1.json")])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(R / "spec_lote2_cs1.json"), "--expect-hash", spec["expect_hash"]])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-700:]); raise SystemExit(1)

# -*- coding: utf-8 -*-
"""O4 · negativa (checkpoint previo falso) y positiva (checkpoint previo veraz)."""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
PY = sys.executable
TOOL = R / "herramientas_externas" / "od_estado.py"
TMP = R / "sandbox" / "O4_ESTADO"
if TMP.exists():
    shutil.rmtree(TMP)
TMP.mkdir(parents=True)
real = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))
falso = json.loads(json.dumps(real))
falso["max_changeset"] = 551
falso["validate"] = {"veredicto": "VERDE", "n_conformes": 61, "n_total": 61, "rojos": []}
(TMP / "CHECKPOINT_VERAZ.json").write_text(json.dumps(falso, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
p = TMP / "CHECKPOINT_VERAZ.json"
h0 = hashlib.sha256(p.read_bytes()).hexdigest()


def run(args):
    r = subprocess.run([PY, "-B", str(TOOL)] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


c, o = run(["--dry-run", "--estado-dir", str(TMP)])
h1 = hashlib.sha256(p.read_bytes()).hexdigest()
neg = {"exit": c, "sha_igual": h0 == h1, "salida": o.strip()[:1200]}
c2, o2 = run(["--dry-run", "--estado-dir", str(E)])
pos = {"exit": c2, "salida": o2.strip()[:800]}
res = {"negativa": neg, "positiva": pos}
print(json.dumps(res, ensure_ascii=False, indent=1))
(E / "O4_LADOS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

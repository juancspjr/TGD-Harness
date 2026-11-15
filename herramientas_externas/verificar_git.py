# -*- coding: utf-8 -*-
"""ADV · G0-pre: congela la confianza del traspaso comparando los 9 archivos del
taller contra los blobs de GIT (commit 3f564b4), NO contra sandboxes ya atacados.
Regla: el verificador compara contra GIT o sums persistidos."""
import hashlib, json, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
EST = R / "estado"
COMMIT = "3f564b4"

FILES = [
    "01_Motor_SSoT/tgd_capability_check.py",
    "01_Motor_SSoT/tgd_capability_registry.py",
    "01_Motor_SSoT/tgd_diagnostic_check.py",
    "01_Motor_SSoT/tgd_telemetry.py",
    "01_Motor_SSoT/tgd_amend.py",
    "01_Motor_SSoT/tgd_validate.py",
    "01_Motor_SSoT/tgd_common.py",
    "01_Motor_SSoT/tgd_contract_scan.py",
    "01_Motor_SSoT/tgd_generate_views.py",
]

def blob(ruta):
    r = subprocess.run(["git", "cat-file", "blob", f"{COMMIT}:taller/{ruta}"],
                       cwd=str(R), capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"ABORT: no hay blob {COMMIT}:taller/{ruta}")
    return r.stdout

head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(R),
                      capture_output=True, text=True).stdout.strip()
res = {"commit": COMMIT, "HEAD": head, "archivos": {}}
ok = 0
for f in FILES:
    b = blob(f)
    vivo = (T / f).read_bytes()
    hb = hashlib.sha256(b).hexdigest()
    hv = hashlib.sha256(vivo).hexdigest()
    igual = vivo == b
    igual_norm = vivo.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n")
    res["archivos"][f] = {"git_sha256": hb, "taller_sha256": hv, "bytes_git": len(b),
                          "bytes_taller": len(vivo), "iguales": igual,
                          "iguales_sin_crlf": igual_norm}
    ok += 1 if igual else 0
    print(f"{'OK ' if igual else 'DIF'} {f:46s} git {hb[:16]} taller {hv[:16]}"
          + ("" if igual else f"  (normalizado: {'igual' if igual_norm else 'DISTINTO'})"))
res["ok"] = ok
res["total"] = len(FILES)
res["veredicto"] = "9/9 CONGELADO" if ok == len(FILES) else f"DIF {len(FILES) - ok}"
(EST / "ADV_G0PRE_GIT.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO:", res["veredicto"], "| HEAD:", head)
sys.exit(0 if ok == len(FILES) else 2)

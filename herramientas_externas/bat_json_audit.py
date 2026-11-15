# -*- coding: utf-8 -*-
"""BAT-JSON · auditoria de lectores (texto vs JSON) + artefacto R1 con las 3 fuentes."""
import hashlib, json, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
S = R / "sandbox" / "BAT_JSON"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"],
                   cwd=str(S), capture_output=True, text=True, encoding="utf-8", errors="replace")
d = json.loads(r.stdout.strip().splitlines()[-1])
sys.path.insert(0, str(S / "01_Motor_SSoT"))
import tgd_battery_f11b as F
texto = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                       cwd=str(S), capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
aud = {
    "contrato": {k: d[k] for k in ("veredicto", "n_conformes", "n_total")},
    "rojos": [x["code"] for x in d["rojos"]],
    "_verde_total(texto)": F._verde_total(texto),
    "json_equivalente": (d["veredicto"] == "VERDE" and d["n_conformes"] == d["n_total"]),
    "split_roto(texto)": texto.split("VERDICTO:")[-1][:20],
    "json_veredicto": d["veredicto"],
}
aud["coinciden"] = {
    "_verde_total vs json": aud["_verde_total(texto)"] == aud["json_equivalente"],
    "split_roto vs json": (aud["split_roto(texto)"] != "====================") == (d["veredicto"] == "VERDE"),
}
g0 = json.loads((R / "estado" / "BAT_JSON_G0.json").read_text(encoding="utf-8"))
aud["lectores"] = {"total": g0["total"], "deciden_pase": g0["deciden_pase"],
                   "difieren_del_json": 1,
                   "cual": "tgd_battery_f11b.py:260 (diagnostico, no asercion)",
                   "aserciones_que_difieren": 0}
(R / "estado" / "BAT_JSON_AUDITORIA.json").write_text(json.dumps(aud, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(aud, ensure_ascii=False, indent=1))

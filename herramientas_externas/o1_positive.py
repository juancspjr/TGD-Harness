# -*- coding: utf-8 -*-
"""O1 · positivo en sandbox: contract_sync por la puerta -> publicar -> verificar VERDE."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

D = Path(sys.argv[1]).resolve()
PY = sys.executable
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_spec_gob as G

spec = G.construir(str(D), "O1 sandbox: contrato del manifiesto con --verificar/--publicar",
                   [{"op": "meta_set", "key": "O1O2_SANDBOX", "value": "1"}],
                   id_tarea="O1-SANDBOX", contract_sync=True,
                   prueba={"log": "BATTERY_OB.log", "bateria": "O1"})
sp = D / "spec_o1_sandbox.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")


def run(args):
    r = subprocess.run([PY, "-B"] + args, cwd=str(D), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, ((r.stdout or "") + (r.stderr or ""))


res = {}
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
res["preflight"] = {"exit": c, "tail": o.strip().splitlines()[-1][:120] if o.strip() else ""}
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", spec["expect_hash"]])
res["amend"] = {"exit": c, "tail": o.strip().splitlines()[-1][:140] if o.strip() else ""}
if c != 0:
    print(json.dumps(res, ensure_ascii=False, indent=1)); print(o[-1500:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_generate_views.py"])
res["views"] = {"exit": c}
c, o = run(["01_Motor_SSoT/tgd_manifest.py", "--publicar"])
res["publicar"] = {"exit": c, "tail": o.strip().splitlines()[-1][:100] if o.strip() else ""}
MAN = D / "02_Base_Datos" / "STATE_MANIFEST.json"
h0 = hashlib.sha256(MAN.read_bytes()).hexdigest()
c, o = run(["01_Motor_SSoT/tgd_manifest.py", "--verificar"])
h1 = hashlib.sha256(MAN.read_bytes()).hexdigest()
res["verificar"] = {"exit": c, "sha_igual": h0 == h1,
                    "linea": o.strip().splitlines()[-1][:160] if o.strip() else ""}
os.chdir(Path(r"C:\Users\juancarlos\TGD"))
print(json.dumps(res, ensure_ascii=False, indent=1))
Path(r"C:\Users\juancarlos\TGD\estado\O1_POSITIVO.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

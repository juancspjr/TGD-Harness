import os, sys, json, hashlib, sqlite3, subprocess, shutil
from pathlib import Path
TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
sys.path.insert(0, str(TGD / "estado" / "SPECS_V62"))
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
os.environ.setdefault("TGD_RAIZ", str(TALLER))
import govern_slice as G
import tgd_battery as B

cfg = json.loads((TGD / "estado/BATOPT_EXP/cfg_F6B.json").read_text(encoding="utf-8"))
cfg.pop("_key", None)
gsh, mx = G.live(); cid = mx + 1
snap = Path(B._snapshot_raiz())
_reg = snap.parent / "registro"
_reg.mkdir(parents=True, exist_ok=True)
shutil.copy2(TGD / "registro" / "VERIFICACIONES.jsonl", _reg / "VERIFICACIONES.jsonl")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    return subprocess.run([r"C:\Python315\python.exe", "-B"] + args, cwd=str(raiz), env=env,
                          capture_output=True, text=True)


logp = snap / "04_Evidencia_Correcciones" / "BATERIA_V62_F6B.log"
logp.write_text("[CONFORME] ensayo F6b en copia (veredicto al cierre)\n", encoding="utf-8")
cfg["proof_log"] = "BATERIA_V62_F6B.log"
# build_spec lee el log vivo para el sha: en el ensayo debe ser el de la copia;
# se monkeypatchea proof() apuntando a la copia para este proceso.
G.proof = lambda nombre: sha(snap / "04_Evidencia_Correcciones" / nombre)
spec = G.build_spec("F6B", cid, gsh, cfg)
sp = TGD / "estado/BATOPT_EXP/spec_f6b_ensayo.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
r = run(snap, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("copy preflight rc:", r.returncode)
if r.returncode != 0:
    import re as _re
    _t = r.stdout + r.stderr
    _m = _re.search(r'"code":\s*"([^"]+)"', _t); _d = _re.search(r'"detalle":\s*"([^"]+)"', _t)
    print("CODE:", _m.group(1) if _m else "?")
    print("DETALLE:", (_d.group(1)[:1100] if _d else _t[:1100]))
    raise SystemExit(1)
r = run(snap, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
print("copy amend rc:", r.returncode)
print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
if r.returncode != 0:
    print((r.stdout + r.stderr)[-1500:]); raise SystemExit(1)
for args in (["--escanar"], ["--revalidar"]):
    r = run(snap, ["01_Motor_SSoT/tgd_pattern_arbiter.py"] + args)
    print(args, "rc:", r.returncode)
r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "PATTERN"])
tail = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l]
print("copy PATTERN:", tail)
print("REHEARSAL_F6B_OK" if r.returncode == 0 else "REHEARSAL_F6B_FALLA")
raise SystemExit(0 if r.returncode == 0 else 1)

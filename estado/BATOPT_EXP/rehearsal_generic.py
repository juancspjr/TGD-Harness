"""Ensayo en snapshot para slices govern_generic: mismo spec que gobernara en vivo.
Uso: python rehearsal_generic.py <cfg.json>
cfg extras opcionales: _rehearsal_borrar (ruta relativa a taller/ a borrar en la copia),
_rehearsal_solo (checks para validate --solo en la copia).
Prepara en la copia el log de proof (placehold [CONFORME]) para que el sha cuadre alli.
"""
import hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
sys.path.insert(0, str(TGD / "estado" / "SPECS_V62"))
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
os.environ.setdefault("TGD_RAIZ", str(TALLER))
import govern_slice as G
import tgd_battery as B

cfg_path = Path(sys.argv[1])
cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
key = cfg.pop("_key", "X")
borrar = cfg.pop("_rehearsal_borrar", None)
solo = cfg.pop("_rehearsal_solo", "F09")
gsh, mx = G.live(); cid = mx + 1
snap = Path(B._snapshot_raiz())
_reg = snap.parent / "registro"
_reg.mkdir(parents=True, exist_ok=True)
shutil.copy2(TGD / "registro" / "VERIFICACIONES.jsonl", _reg / "VERIFICACIONES.jsonl")
if borrar:
    (snap / borrar).unlink(missing_ok=True)
    print("borrado en copia:", borrar)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    return subprocess.run([r"C:\Python315\python.exe", "-B"] + args, cwd=str(raiz), env=env,
                          capture_output=True, text=True)


logp = snap / "04_Evidencia_Correcciones" / cfg["proof_log"]
logp.parent.mkdir(parents=True, exist_ok=True)
_marca = cfg.pop("_prueba_marca", None)
logp.write_text((f"[CONFORME] {_marca}\n" if _marca else "") + "[CONFORME] ensayo en copia (veredicto al cierre)\n", encoding="utf-8")
G.proof = lambda nombre: sha(snap / "04_Evidencia_Correcciones" / nombre)
spec = G.build_spec(key, cid, gsh, cfg)
sp = TGD / f"estado/BATOPT_EXP/spec_{key}_ensayo.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
r = run(snap, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("copy preflight rc:", r.returncode)
if r.returncode != 0:
    t = r.stdout + r.stderr
    d = re.search(r'"detalle":\s*"([^"]+)"', t)
    print("DETALLE:", (d.group(1)[:1100] if d else t[:1100]))
    raise SystemExit(1)
r = run(snap, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
print("copy amend rc:", r.returncode)
print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
if r.returncode != 0:
    print((r.stdout + r.stderr)[-1500:])
    raise SystemExit(1)
r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", solo])
print(f"copy validate solo {solo} rc:", r.returncode)
print("REHEARSAL_OK" if r.returncode == 0 else "REHEARSAL_FALLA")
raise SystemExit(0 if r.returncode == 0 else 1)

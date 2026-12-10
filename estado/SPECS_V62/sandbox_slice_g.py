import os, sys, time, json, hashlib
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_contract_scan as S

motor = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
files = sorted(motor.glob('*.py'))
# calentar caches como hace validate (ast_sha256 primero, como en los checks)
for f in files:
    try: S.ast_sha256(str(f))
    except Exception: pass
t0 = time.time()
huellas = {}
for f in files:
    c = S.extraer_contrato(str(f))
    huellas[f.name] = hashlib.sha256(json.dumps(c, sort_keys=True, ensure_ascii=False, default=str).encode('utf-8')).hexdigest()
dt = time.time() - t0
out = Path(sys.argv[1])
out.write_text(json.dumps({"segundos": round(dt, 2), "n": len(files), "huellas": huellas}, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"extraer x{len(files)} en {dt:.2f}s -> {out}")

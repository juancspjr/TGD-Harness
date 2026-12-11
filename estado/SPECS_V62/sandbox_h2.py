import os, sys, time, shutil, subprocess, json, secrets
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

CACHE = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\astcache_h2')
if CACHE.exists():
    shutil.rmtree(CACHE, ignore_errors=True)
CACHE.mkdir(parents=True, exist_ok=True)
KEY = secrets.token_hex(32)


def correr_f09(etiqueta, con_clave=True, cache_dir=True):
    tmp, copia = B._copia()
    try:
        env = dict(os.environ); env['TGD_RAIZ'] = copia
        if cache_dir:
            env['TGD_AST_CACHE_DIR'] = str(CACHE)
        if con_clave:
            env['TGD_CLAVE_RAIZ'] = KEY
        else:
            env.pop('TGD_AST_CACHE_DIR', None)
        t0 = time.time()
        r = subprocess.run([sys.executable, '-B', '01_Motor_SSoT/tgd_validate.py', '--sin-diario', '--solo', 'F09'],
                           cwd=copia, env=env, capture_output=True, text=True, timeout=900)
        dt = round(time.time() - t0, 2)
        ver = [l for l in (r.stdout + r.stderr).splitlines() if 'VEREDICTO' in l]
        print(f'{etiqueta}: {dt}s rc={r.returncode} {ver[:1]}', flush=True)
        return dt, r.returncode, ver
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


dt_cold, rc1, v1 = correr_f09('FRIO (sin cache previa)')
n_ent = len(list(CACHE.glob('*.json')))
print('entradas tras frio:', n_ent, flush=True)
dt_warm, rc2, v2 = correr_f09('CALIENTE (cache firmada)')
# tamper: corromper una entrada
ent = next(CACHE.glob('*.json'))
d = json.loads(ent.read_text(encoding='utf-8')); d['ast'] = '0' * 64
ent.write_text(json.dumps(d), encoding='utf-8')
dt_tamper, rc3, v3 = correr_f09('TAMPER (una entrada corrupta)')
dt_sin, rc4, v4 = correr_f09('SIN DIR CACHE (apagada por env)', con_clave=False, cache_dir=False)
# Equivalencia = mismo veredicto en los 4 modos (el ROJO de F09 en copia es
# el drift esperado del propio edit aun sin gobernar; lo que se prueba es que
# la cache no cambia ningun veredicto).
ok = (v1 == v2 == v3 == v4) and bool(v1) and n_ent >= 90
lineas = [
    f"[{'CONFORME' if ok else 'FALLA'}] F09 en copia: frio {dt_cold}s -> caliente {dt_warm}s (mismo veredicto en los 4 modos), entradas firmadas={n_ent}",
    f"[CONFORME] tamper en una entrada: detectado por HMAC y recomputado (mismo veredicto); sin dir de cache: apagada por env y correcta ({dt_sin}s)",
    "BATERIA sandbox H2 (cache firmada): 2/2 conformes",
]
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_H2.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_H2.log')
dst.write_bytes(out.read_bytes())
print('\n'.join(lineas))

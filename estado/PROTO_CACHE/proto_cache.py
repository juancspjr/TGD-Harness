import os, sys, time, json, hashlib, hmac
from pathlib import Path

MOTOR = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
CACHE = Path(r'C:\Users\juancarlos\TGD\estado\PROTO_CACHE\cache_firmada.json')
KEY = os.environ['PROTO_CACHE_KEY'].encode()
sys.path.insert(0, str(MOTOR))
os.chdir(r'C:\Users\juancarlos\TGD\taller')


def firma(content_sha, ast):
    return hmac.new(KEY, f'{content_sha}:{ast}'.encode(), hashlib.sha256).hexdigest()


def poblar(modo):
    import tgd_contract_scan as S
    files = sorted(MOTOR.glob('*.py'))
    if modo == 'cold':
        t0 = time.time(); out = {}
        for f in files:
            csha = hashlib.sha256(f.read_bytes()).hexdigest()
            ast = S.ast_sha256(str(f))
            out[csha] = {'ast': ast, 'sig': firma(csha, ast)}
        dt = time.time() - t0
        CACHE.write_text(json.dumps({'entries': out}, ensure_ascii=False), encoding='utf-8')
        print(f'COLD {dt:.2f}s entradas={len(out)}')
        return
    cache = json.loads(CACHE.read_text(encoding='utf-8'))['entries']
    t0 = time.time(); hits = miss = bad_sig = 0; results = {}
    for f in files:
        csha = hashlib.sha256(f.read_bytes()).hexdigest()
        ent = cache.get(csha)
        if ent and hmac.compare_digest(ent.get('sig', ''), firma(csha, ent.get('ast', ''))):
            results[f.name] = ent['ast']; hits += 1
        else:
            if ent: bad_sig += 1
            results[f.name] = S.ast_sha256(str(f)); miss += 1
    dt = time.time() - t0
    ref = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\PROTO_CACHE\referencia.json').read_text(encoding='utf-8')) if Path(r'C:\Users\juancarlos\TGD\estado\PROTO_CACHE\referencia.json').exists() else None
    iguales = (results == ref) if ref else None
    print(f'{modo.upper()} {dt:.2f}s hits={hits} miss={miss} sig_rota={bad_sig} iguales_a_referencia={iguales}')


if __name__ == '__main__':
    modo = sys.argv[1]
    if modo == 'cold':
        poblar('cold')
        # guardar referencia de ast por nombre para comparar en warm/tamper
        import tgd_contract_scan as S
        ref = {f.name: S.ast_sha256(str(f)) for f in sorted(MOTOR.glob('*.py'))}
        Path(r'C:\Users\juancarlos\TGD\estado\PROTO_CACHE\referencia.json').write_text(json.dumps(ref, ensure_ascii=False), encoding='utf-8')
    else:
        poblar(modo)

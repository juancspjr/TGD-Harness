import os, sys, time
sys.path.insert(0, r'C:\Users\juancarlos\TGD\estado\PROTO_PAR')
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
TOP = ['F09', 'CHECKPOINTS', 'IMPACT-EVIDENCE', 'ANTI-HARDCODEO', 'NEW-02']


def correr_uno(cid):
    import os, sys, time
    sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
    os.chdir(r'C:\Users\juancarlos\TGD\taller')
    os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
    import tgd_common as C, tgd_validate as V
    conn = C.connect(readonly=True); cur = conn.cursor(); cur.execute("BEGIN")
    fn = [f for c, n, f in V.CHECKS if c == cid][0]
    t0 = time.time()
    try:
        ok, det = fn(cur)
    except Exception as e:
        ok, det = False, f'EXC {type(e).__name__}: {e}'
    dt = time.time() - t0
    C.cerrar_lector(conn)
    return cid, bool(ok), round(dt, 2)


if __name__ == '__main__':
    import tgd_common as C, tgd_validate as V
    # secuencial (misma conexion/snapshot, como validate real)
    conn = C.connect(readonly=True); cur = conn.cursor(); cur.execute("BEGIN")
    t0 = time.time(); res_sec = []
    for cid in TOP:
        fn = [f for c, n, f in V.CHECKS if c == cid][0]
        ts = time.time(); ok, det = fn(cur); res_sec.append((cid, bool(ok), round(time.time() - ts, 2)))
    wall_sec = time.time() - t0
    C.cerrar_lector(conn)
    print(f'SECUENCIAL top5: pared {wall_sec:.2f}s {res_sec}', flush=True)
    # paralelo: pool de procesos, cada worker su conexion+BEGIN
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res_par = list(ex.map(correr_uno, TOP))
    wall_par = time.time() - t0
    res_par.sort(key=lambda r: TOP.index(r[0]))
    print(f'PARALELO top5 (4 workers): pared {wall_par:.2f}s {res_par}', flush=True)
    iguales = all(a[1] == b[1] for a, b in zip(sorted(res_sec), sorted(res_par)))
    print('mismos veredictos:', iguales)
    print(f'RESUMEN secuencial={wall_sec:.2f}s paralelo={wall_par:.2f}s ahorro={wall_sec-wall_par:.2f}s ({100*(1-wall_par/wall_sec):.0f}%)')

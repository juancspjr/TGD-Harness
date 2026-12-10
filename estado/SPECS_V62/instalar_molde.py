import subprocess, sys, time, os, json, shutil
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
PY315 = r'C:\Python315'

def run(cmd, cwd, env, timeout=1800):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=timeout)
    return r, time.time() - t0

def escenario(nombre):
    inst = TGD / 'estado' / nombre / 'instalador'
    destino = TGD / 'estado' / nombre / 'hijo'
    if destino.exists():
        shutil.rmtree(destino)
    env = dict(os.environ)
    env['PATH'] = PY315 + os.pathsep + env.get('PATH', '')
    log = []
    print(f"== {nombre}: INSTALAR fresco -> {destino}", flush=True)
    r, dt = run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', str(inst / 'INSTALAR.ps1'),
                 '-Destino', str(destino)], cwd=TGD / 'estado' / nombre, env=env)
    out = r.stdout + r.stderr
    (TGD / 'estado' / nombre / 'install_fresco.log').write_text(out, encoding='utf-8')
    print(f"install rc={r.returncode} {dt:.0f}s")
    print('\n'.join(out.splitlines()[-12:]))
    log.append(f"install_rc={r.returncode} install_s={dt:.0f}")
    if r.returncode != 0 or not destino.exists():
        print(f"{nombre} INSTALACION_FALLA")
        return log
    # llave nacida en destino
    clave = None
    lt = destino / 'LLAVE_HIJO.txt'
    if lt.exists():
        for l in lt.read_text(encoding='utf-8', errors='ignore').splitlines():
            if 'TGD_CLAVE_RAIZ=' in l:
                clave = l.split('=', 1)[1].strip()
    venv_py = destino / 'venv_juez' / 'Scripts' / 'python.exe'
    py = str(venv_py) if venv_py.exists() else sys.executable
    env2 = dict(env); env2['TGD_RAIZ'] = str(destino)
    if clave: env2['TGD_CLAVE_RAIZ'] = clave
    for etiqueta, args in [('refuerzos', ['01_Motor_SSoT/tgd_refuerzos.py', '--arranque']),
                           ('microtest', ['01_Motor_SSoT/tgd_microtest_f11.py']),
                           ('validate', ['01_Motor_SSoT/tgd_validate.py', '--json', '--sin-diario'])]:
        rr, dtt = run([py, '-B'] + args, cwd=destino, env=env2, timeout=1200)
        o = rr.stdout + rr.stderr
        (destino / f'{etiqueta}_molde_{nombre}.log').write_text(o, encoding='utf-8')
        resumen = o.strip().splitlines()[-3:]
        print(f"{nombre}/{etiqueta} rc={rr.returncode} {dtt:.1f}s :: {resumen}")
        log.append(f"{etiqueta}_rc={rr.returncode} {etiqueta}_s={dtt:.1f} :: {resumen}")
        if etiqueta == 'validate':
            try:
                line = [l for l in rr.stdout.splitlines() if l.strip().startswith('{"veredicto"')][-1]
                d = json.loads(line)
                print(f"{nombre} VALIDATE {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={str(d['gsh'])[:12]} rojos={[x['code'] for x in d['rojos']][:12]}")
                log.append(f"VALIDATE {d['veredicto']} {d['n_conformes']}/{d['n_total']}")
            except Exception as e:
                print(f"{nombre} VALIDATE sin json: {e}")
    print(f"{nombre} FIN")
    return log

if __name__ == '__main__':
    cual = sys.argv[1] if len(sys.argv) > 1 else 'MOLDE_BASE'
    res = escenario(cual)
    Path(TGD / 'estado' / cual / 'resumen_molde.txt').write_text('\n'.join(res) + '\n', encoding='utf-8')

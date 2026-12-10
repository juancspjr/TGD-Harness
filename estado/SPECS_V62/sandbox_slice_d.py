import subprocess, sys, time, json, os
from pathlib import Path
TALLER = r'C:\Users\juancarlos\TGD\taller'
lineas = []
tot_c = tot = 0
for mod in ('tgd_battery_f15.py', 'tgd_battery_f16.py'):
    t0 = time.time()
    env = dict(os.environ); env['TGD_RAIZ'] = TALLER
    r = subprocess.run([sys.executable, '-B', f'01_Motor_SSoT/{mod}', '--json'],
                       cwd=TALLER, env=env, capture_output=True, text=True, timeout=1800)
    dt = time.time() - t0
    try:
        d = json.loads(r.stdout)
        for p in d.get('pruebas', []):
            tot += 1; tot_c += 1 if p.get('conforme') else 0
            lineas.append(f"[{'CONFORME' if p.get('conforme') else 'FALLA'}] {p.get('id')} ({mod}, {dt:.0f}s fam) :: {str(p.get('observado', ''))[:160]}")
        print(mod, 'rc', r.returncode, 'conformes', d.get('conformes'), '/', d.get('total'), f'{dt:.0f}s', flush=True)
    except Exception as e:
        lineas.append(f"[FALLA] {mod} sin JSON ({e}) rc={r.returncode}")
        print(mod, 'SIN JSON rc', r.returncode, (r.stdout + r.stderr)[-300:], flush=True)
lineas.append(f"BATERÍA sandbox slice D: {tot_c}/{tot} conformes")
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_D.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
print(lineas[-1])

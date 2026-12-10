"""Regeneración canónica tras un changeset: vistas + índice + estado +
tarjeta + firma AGENTS + manifiesto + mapa. Uso: python -B regen.py [solo_firma]"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

TALLER = Path(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = str(TALLER)
shim = r'C:\Users\juancarlos\AppData\Local\Temp\opencode\py3shim'
env = dict(os.environ)
env['PATH'] = shim + os.pathsep + env['PATH']


def run(args, cwd=TALLER):
    r = subprocess.run(args, cwd=str(cwd), env=env, capture_output=True, text=True)
    print(' '.join(args[-2:]), 'rc', r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:])
        raise SystemExit(r.returncode)
    return r


def firmar():
    p = TALLER / 'AGENTS.md'
    sin = ''.join(l for l in p.read_text(encoding='utf-8').splitlines(keepends=True)
                  if not l.startswith('> Firmada:'))
    sha = hashlib.sha256(sin.encode('utf-8')).hexdigest()
    p.write_text('> Firmada: ' + sha[:24] + '\n' + sin, encoding='utf-8', newline='')
    man = TALLER / '00_Instrucciones_Auditor' / 'MANIFEST.json'
    d = json.loads(man.read_text(encoding='utf-8'))
    d['agents_md'] = {'sha256': sha, 'bytes': p.stat().st_size,
                      'regla': d.get('agents_md', {}).get(
                          'regla', 'reescribir AGENTS.md sin re-firmar = ROJO (ADR-015 §7)'),
                      'fecha': time.strftime('%Y-%m-%d', time.gmtime())}
    man.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    print('firmada', sha[:12])


if __name__ == '__main__':
    PY = sys.executable
    if 'solo_firma' not in sys.argv:
        run([PY, '-B', '01_Motor_SSoT/tgd_generate_views.py'])
        run([PY, '-B', '01_Motor_SSoT/tgd_connections_index.py'])
        run([PY, '-B', '01_Motor_SSoT/tgd_generate_estado.py', '--salida',
             '05_Documentacion_Proyecto/TGD_ESTADO_CAPACIDADES.md'])
        run([PY, '-B', '06_Herramientas_Auditor/tgd_agents_card.py', '--generar'])
    firmar()
    run([PY, '-B', '01_Motor_SSoT/tgd_manifest.py', '--publicar'])
    run([r'C:\Python315\python.exe', '-B', r'herramientas_externas\mapa_min.py'],
        cwd=Path(r'C:\Users\juancarlos\TGD'))
    print('REGEN_OK')

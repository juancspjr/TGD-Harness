import subprocess, sys, os, shutil
from pathlib import Path

SRC = r'C:\Users\juancarlos\TGD'
DST = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\tgd_push_conv2')
REMOTE = 'https://github.com/juancspjr/TGD-Harness.git'

if DST.exists():
    shutil.rmtree(DST)
r = subprocess.run(['git', 'init', '--object-format=sha256', str(DST)], capture_output=True, text=True)
print('init rc', r.returncode, r.stdout.strip().splitlines()[-1:] )
exp = subprocess.Popen(['git', '-C', SRC, 'fast-export', 'master'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
imp = subprocess.Popen(['git', '-C', str(DST), 'fast-import', '--quiet'], stdin=exp.stdout,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
exp.stdout.close()
o, e = imp.communicate(timeout=2400)
exp.stderr.read(); exp.wait()
print('export rc', exp.returncode, 'import rc', imp.returncode)
head = subprocess.run(['git', '-C', str(DST), 'rev-parse', 'HEAD'], capture_output=True, text=True)
print('conv HEAD', head.stdout.strip())
subprocess.run(['git', '-C', str(DST), 'checkout', 'master'], capture_output=True, text=True)
subprocess.run(['git', '-C', str(DST), 'remote', 'add', 'harness', REMOTE], capture_output=True, text=True)
env = dict(os.environ); env['GIT_TERMINAL_PROMPT'] = '0'
p = subprocess.run(['git', '-C', str(DST), 'push', 'harness', 'master'], capture_output=True, text=True, timeout=1800, env=env)
print('push rc', p.returncode)
print((p.stdout + p.stderr)[-500:])
shutil.rmtree(DST, ignore_errors=True)  # limpieza tolerante: si un pack queda bloqueado, el dir temporal se ignora
print('conv borrada')

import subprocess, os, shutil
from pathlib import Path

SRC = r'C:\Users\juancarlos\TGD'
DST = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\tgd_push_conv10')
REMOTE = 'https://github.com/juancspjr/TGD-Harness.git'

if DST.exists():
    shutil.rmtree(DST, ignore_errors=True)
r = subprocess.run(['git', 'init', '--object-format=sha256', str(DST)], capture_output=True, text=True)
print('init rc', r.returncode, flush=True)
exp = subprocess.Popen(['git', '-C', SRC, 'fast-export', 'master'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
imp = subprocess.Popen(['git', '-C', str(DST), 'fast-import', '--quiet'], stdin=exp.stdout,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
exp.stdout.close()
o, e = imp.communicate(timeout=2400)
ee = exp.stderr.read(); exp.wait()
print('export rc', exp.returncode, 'import rc', imp.returncode, flush=True)
print('err:', ee[-300:], e[-300:], flush=True)
head = subprocess.run(['git', '-C', str(DST), 'rev-parse', 'HEAD'], capture_output=True, text=True)
print('conv HEAD', head.stdout.strip(), flush=True)
subprocess.run(['git', '-C', str(DST), 'checkout', 'master'], capture_output=True, text=True)
subprocess.run(['git', '-C', str(DST), 'remote', 'add', 'harness', REMOTE], capture_output=True, text=True)
env = dict(os.environ); env['GIT_TERMINAL_PROMPT'] = '0'
p = subprocess.run(['git', '-C', str(DST), 'push', 'harness', 'master'], capture_output=True, text=True, timeout=1800, env=env)
print('push rc', p.returncode, flush=True)
print((p.stdout + p.stderr)[-600:], flush=True)
# limpieza tolerante: si un pack queda bloqueado por el antivirus, el dir
# temporal se deja (Temp se limpia solo); jamas tapar un push ya hecho.
try:
    shutil.rmtree(DST)
    print('conv borrada', flush=True)
except Exception as ex:
    print('limpieza omitida (dir temporal):', type(ex).__name__, flush=True)

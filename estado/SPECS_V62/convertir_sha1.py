import subprocess, sys
SRC = r'C:\Users\juancarlos\TGD'
DST = r'C:\Users\juancarlos\TGD_SHA1_CONV'
exp = subprocess.Popen(['git', '-C', SRC, 'fast-export', 'master'],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
imp = subprocess.Popen(['git', '-C', DST, 'fast-import', '--quiet'],
                       stdin=exp.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
exp.stdout.close()
imp_out, imp_err = imp.communicate(timeout=2400)
exp_err = exp.stderr.read()
exp.wait()
print('export rc', exp.returncode, 'import rc', imp.returncode)
print('export err tail:', exp_err.decode('utf-8', 'replace')[-600:])
print('import err tail:', imp_err.decode('utf-8', 'replace')[-600:])
print('import out tail:', imp_out.decode('utf-8', 'replace')[-300:])

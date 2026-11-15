import subprocess, sys, pathlib, re
R = pathlib.Path(r"C:\Users\juancarlos\TGD\taller")
salidas = []
for _ in (1, 2):
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py"],
                       cwd=R, capture_output=True, text=True)
    salidas.append(r.stdout)

def normalizar(s):
    """quita timestamps, ids de sesión, paths absolutos"""
    s = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}', '<TS>', s)
    s = re.sub(r'session[_-]?id[=: ]+["\']?[A-Za-z0-9_-]+', 'session=<ID>', s, flags=re.I)
    s = re.sub(r'[A-Fa-f0-9]{64}', '<HASH>', s)
    s = re.sub(r'#[0-9]+', '#<N>', s)
    return set(s.splitlines())

A, B = normalizar(salidas[0]), normalizar(salidas[1])
solo_A = sorted(A - B)
solo_B = sorted(B - A)
print(f"Líneas normalizadas A: {len(A)} · B: {len(B)}")
print(f"Solo en A: {len(solo_A)} · Solo en B: {len(solo_B)}")
for l in solo_A[:5]: print("A:", l)
for l in solo_B[:5]: print("B:", l)
print("A==B sustancial:", A == B)
import shutil
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
SRC_INST = TGD / 'taller' / 'instalador'
VIVO = TGD / 'taller'

for name in ('MOLDE_BASE', 'MOLDE_REF'):
    dst = TGD / 'estado' / name / 'instalador'
    if dst.exists():
        shutil.rmtree(TGD / 'estado' / name)
    shutil.copytree(SRC_INST, dst)
    print(name, 'copiado')

# Refresco SOLO en el staging REF: motor vivo + frontend vivo sobre el nucleo.
ref_nuc = TGD / 'estado' / 'MOLDE_REF' / 'instalador' / 'nucleo'
n_py = 0
for p in (VIVO / '01_Motor_SSoT').glob('*.py'):
    shutil.copy2(p, ref_nuc / '01_Motor_SSoT' / p.name)
    n_py += 1
n_fe = 0
for p in (VIVO / '10_Frontend').rglob('*'):
    if p.is_file() and '__pycache__' not in str(p) and 'node_modules' not in str(p):
        rel = p.relative_to(VIVO / '10_Frontend')
        d = ref_nuc / '10_Frontend' / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, d)
        n_fe += 1
print('REF overlay motor_py', n_py, 'frontend', n_fe)
print('REF nucleo motor py total', len(list((ref_nuc / '01_Motor_SSoT').glob('*.py'))))

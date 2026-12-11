import os, sys, json, time
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'

t0 = time.time()
import tgd_preflight as PF
t_imp = round(time.time() - t0, 2)
import tgd_diagnostic_check as D
import tgd_pattern_arbiter as PA

res = {
    't_import_preflight': t_imp,
    'formas_preflight': {k: dict(v) for k, v in PF.FORMAS_POR_OP.items()},
    'rutas_preflight': {k: sorted([sorted(x) if isinstance(x, (set, frozenset)) else x for x in v]) if isinstance(v, (list, tuple)) else str(v) for k, v in PF.RUTAS_POR_OP.items()},
    'operaciones_validas': sorted(PF.OPERACIONES_VALIDAS) if not isinstance(PF.OPERACIONES_VALIDAS, dict) else {k: sorted([str(x) for x in v]) for k, v in PF.OPERACIONES_VALIDAS.items()},
    'formas_diag': {k: dict(v) for k, v in D._derivar_formas().items()},
    'rutas_diag': {k: str(v) for k, v in D._derivar_rutas().items()},
}
# arbiter: forma extraida de un par de ops representativas (si la API existe)
muestras = {}
for op in ('meta_set', 'decision_upsert', 'task_upsert'):
    try:
        f = PA.extraer_forma(op)
        muestras[op] = str(f)
    except Exception as e:
        muestras[op] = f'EXC {type(e).__name__}: {e}'
res['arbiter_formas'] = muestras
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1, sort_keys=True, default=str), encoding='utf-8')
print('import preflight', t_imp, 's · ops validas:', len(res['operaciones_validas']) if isinstance(res['operaciones_validas'], dict) else len(res['operaciones_validas']))

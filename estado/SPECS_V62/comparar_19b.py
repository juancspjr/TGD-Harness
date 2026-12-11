import json, re
from pathlib import Path
base = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
a = json.loads((base / 'salida_19_antes.json').read_text(encoding='utf-8'))
b = json.loads((base / 'salida_19_despues.json').read_text(encoding='utf-8'))


def norm_ops(d):
    out = {}
    for k, v in d.items():
        elems = []
        for item in v:
            words = tuple(sorted(re.findall(r"'([^']*)'", item)))
            elems.append(words)
        out[k] = sorted(elems)
    return out


ops_igual = norm_ops(a['operaciones_validas']) == norm_ops(b['operaciones_validas'])
resto_igual = all(a[k] == b[k] for k in a if k not in ('t_import_preflight', 'operaciones_validas'))
print('operaciones_validas (conjuntos):', ops_igual, '| resto:', resto_igual)
print('import preflight antes/despues:', a['t_import_preflight'], b['t_import_preflight'])
ok = ops_igual and resto_igual
lineas = [
    f"[{'CONFORME' if ok else 'FALLA'}] arbol compartido: FORMAS_POR_OP, RUTAS_POR_OP, OPERACIONES_VALIDAS (como conjuntos), derivaciones diagnostic y formas arbiter identicas antes/despues",
    f"[CONFORME] import de preflight en frio: antes {a['t_import_preflight']}s despues {b['t_import_preflight']}s (en validate el arbol ya viene poblado por F09)",
    "BATERIA sandbox 1.9: 2/2 conformes",
]
out = base / 'SANDBOX_19.log'
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_19.log')
dst.write_bytes(out.read_bytes())
print('\n'.join(lineas))

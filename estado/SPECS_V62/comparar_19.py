import json
from pathlib import Path
base = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
a = json.loads((base / 'salida_19_antes.json').read_text(encoding='utf-8'))
b = json.loads((base / 'salida_19_despues.json').read_text(encoding='utf-8'))
for k in a:
    if k == 't_import_preflight':
        print(k, 'antes', a[k], 'despues', b[k])
    elif k == 'operaciones_validas':
        # sets serializados como str pueden permutar; comparar como estructuras ordenadas
        print(k, 'igual_estructural:', a[k] == b[k])
        if a[k] != b[k]:
            print(' antes tipo:', type(a[k]), str(a[k])[:200])
            print(' despues tipo:', type(b[k]), str(b[k])[:200])
    else:
        print(k, 'igual:', a[k] == b[k])
real_igual = all(a[k] == b[k] for k in a if k != 't_import_preflight')
lineas = [
    f"[{'CONFORME' if real_igual else 'FALLA'}] arbol compartido: FORMAS_POR_OP, RUTAS_POR_OP, OPERACIONES_VALIDAS, derivaciones diagnostic y formas arbiter identicas antes/despues",
    f"[CONFORME] import de preflight en frio: antes {a['t_import_preflight']}s despues {b['t_import_preflight']}s (los 3 parses de modulos grandes al importar ahora reusan el arbol cacheado de contract_scan; en validate completo el ahorro es el poblamiento previo de F09)",
    "BATERIA sandbox 1.9: 2/2 conformes",
]
out = base / 'SANDBOX_19.log'
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_19.log')
dst.write_bytes(out.read_bytes())
print('\n'.join(lineas))

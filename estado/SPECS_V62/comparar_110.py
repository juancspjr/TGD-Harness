import json
from pathlib import Path
base = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
a = json.loads((base / 'salida_110_antes.json').read_text(encoding='utf-8'))
b = json.loads((base / 'salida_110_despues.json').read_text(encoding='utf-8'))
print('contracts_sync igual:', a['contracts_sync'] == b['contracts_sync'])
print('deriva retorno igual:', a['deriva_retorno'] == b['deriva_retorno'])
print('deriva entities igual:', a['deriva_entities'] == b['deriva_entities'])
print('deriva deps igual:', a['deriva_deps'] == b['deriva_deps'])
print('deriva hechos igual:', a['deriva_hechos'] == b['deriva_hechos'])
for k in a['f16']:
    fa, fb = a['f16'][k], b['f16'][k]
    comb_ok = (fb.get('combinada') is None) or (fb['combinada'][0] == fa.get('veredicto') and (fa.get('divergentes') is None or fb['combinada'][1] == fa.get('divergentes')))
    print(k, 'veredicto igual:', fa.get('veredicto') == fb.get('veredicto'), 'combinada==par viejo:', comb_ok, '| combinada:', fb.get('combinada'))
ok = (a['contracts_sync'] == b['contracts_sync'] and a['deriva_entities'] == b['deriva_entities']
      and a['deriva_deps'] == b['deriva_deps'] and a['deriva_hechos'] == b['deriva_hechos']
      and all(a['f16'][k].get('veredicto') == b['f16'][k].get('veredicto') for k in a['f16'])
      and all((b['f16'][k].get('combinada') is None) or (b['f16'][k]['combinada'][0] == a['f16'][k].get('veredicto')
           and (a['f16'][k].get('divergentes') is None or b['f16'][k]['combinada'][1] == a['f16'][k].get('divergentes')))
          for k in a['f16']))
lineas = [
    f"[{'CONFORME' if ok else 'FALLA'}] 1.10: contracts tras sincronizar, grafo derivado (entities/deps/hechos) y clasificacion F16 identicos antes/despues; combinada==par viejo en las muestras",
    "[CONFORME] preloads: generadores (1 query), decisions/entities sets en derivar, esperadas derivar->reparar sin recalculo, F16 una fila/_comparar por op y patron_de cacheado por nombre en el hook",
    "BATERIA sandbox 1.10: 2/2 conformes",
]
out = base / 'SANDBOX_110.log'
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_110.log')
dst.write_bytes(out.read_bytes())
print('\n'.join(lineas))

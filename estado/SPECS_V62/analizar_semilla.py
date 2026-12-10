import json
from pathlib import Path
sem = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\instalador\nucleo\SEMILLA_V3.json').read_text(encoding='utf-8'))
seen = {}
for sname, spec in sem.items():
    for op in spec.get('operations', []):
        if op.get('op') == 'decision_upsert':
            did = op.get('id'); txt = op.get('decision_txt', '')
            prop = op.get('proponente_id'); eva = op.get('evaluador_id')
            if did in seen:
                prev = seen[did]
                same_txt = prev[1] == txt
                print(f"DUP {did}: antes en {prev[0]} (prop={prev[2]} eva={prev[3]}) ahora en {sname} (prop={prop} eva={eva}) mismo_texto={same_txt} estado={op.get('estado')}")
                if not same_txt:
                    print('  txt_antes[:110]:', prev[1][:110].replace('\n', ' '))
                    print('  txt_ahora[:110]:', txt[:110].replace('\n', ' '))
            else:
                seen[did] = (sname, txt, prop, eva)
print('decisiones totales distintas:', len(seen))

# -*- coding: utf-8 -*-
import json
d = json.loads(open(r"C:\Users\juancarlos\TGD\estado\C0_5_COMPLEMENTO.json", encoding="utf-8").read())
print("FALLABLES:")
for x in d["criterios_fallables"]:
    print(f"  {x['code']:16s} {x['decision_id']:8s} umbral={x['umbral']} valor={x['valor_actual']} | {x['cotejo'][:110]}")
print("DENOMINADORES:")
for x in d["checks_con_denominador"]:
    print(f"  {x['cid']:16s} {x['modulo']:38s} [{x['denominador_texto']}] {x['detalle'][:90]}")
print("PATRONES:", d["patrones_por_pattern_type"])
print("VENTANA:", d["ventana_denominador"])

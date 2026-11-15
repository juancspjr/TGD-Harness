# -*- coding: utf-8 -*-
import json
d = json.loads(open(r"C:\Users\juancarlos\TGD\estado\C0_ELEMENTOS.json", encoding="utf-8").read())
for e in d["elementos"]:
    if not e["en_sistema"]: continue
    print(f"{e['ruta']:60s} ops={len(e.get('ops',[]))} checks={len(e.get('checks',[]))} "
          f"flags={len(e.get('flags',[]))} refs_c={e['refs_codigo']} refs_db={e['refs_bd']} "
          f"contratado={e['contratado']}")

# -*- coding: utf-8 -*-
"""C0 · resumen legible del inventario (para el informe)."""
import json
from collections import Counter
from pathlib import Path

E = Path(r"C:\Users\juancarlos\TGD\estado")
d = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
print("META:", d["meta"])
print("ALCANCE:", json.dumps(d["alcance"], ensure_ascii=False, indent=1))
el = d["elementos"]
sis = [x for x in el if x["en_sistema"]]
print("\nELEMENTOS sistema:", len(sis))
print("  contratados:", sum(1 for x in sis if x["contratado"]))
print("  con flags:", sum(1 for x in sis if x.get("flags")))
print("  con __main__:", sum(1 for x in sis if x.get("main")))
print("  con ops:", sum(1 for x in sis if x.get("ops")), "| ops distintas:", len({o for x in sis for o in x.get("ops", [])}))
print("  con checks:", sum(1 for x in sis if x.get("checks")))
print("  refs_codigo=0:", sum(1 for x in sis if x["refs_codigo"] == 0), [x["ruta"] for x in sis if x["refs_codigo"] == 0][:8])
print("  refs_bd=0:", sum(1 for x in sis if x["refs_bd"] == 0))
print("  sin checks que lo citen:", sum(1 for x in sis if not x["checks_que_lo_citan"]))
print("  comportamiento no verificado:", sum(1 for x in sis if x["comportamiento"].get("clasificacion","").startswith("NO_VERIFICADO")))
print("\nADRs:", len(d["adrs_pdrs"]), "| con criterios:", sum(1 for a in d["adrs_pdrs"] if a["n_criterios"]),
      "| sin criterios:", sum(1 for a in d["adrs_pdrs"] if not a["n_criterios"]))
print("  criterios fallables:", sum(a["n_criterios_fallables"] for a in d["adrs_pdrs"]),
      "| vacuos:", sum(a["n_criterios_vacuos"] for a in d["adrs_pdrs"]),
      "| prosa:", sum(a["n_criterios_prosa"] for a in d["adrs_pdrs"]))
for aid in ("ADR-071", "ADR-072", "ADR-073"):
    a = next((x for x in d["adrs_pdrs"] if x["id"] == aid), None)
    print(" ", aid, "->", {"n_criterios": a["n_criterios"], "fallables": a["n_criterios_fallables"], "vacuos": a["n_criterios_vacuos"], "prosa": a["n_criterios_prosa"], "refs_codigo": a["n_refs_codigo"]} if a else None)
print("\nCHECKS:", len(d["checks_gate"]))
print("  veredictos:", Counter(c["veredicto_sandbox"] for c in d["checks_gate"]))
print("  con denominador:", sum(1 for c in d["checks_gate"] if c["denominador_declarado"]))
print("  sin denominador:", sum(1 for c in d["checks_gate"] if not c["denominador_declarado"]),
      [c["cid"] for c in d["checks_gate"] if not c["denominador_declarado"]][:10])
print("  modulos:", Counter(c["modulo"] for c in d["checks_gate"]))
print("\nCRUCES:", json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk not in ("bindings","abiertas","pendientes")}) for k, v in d["cruces"].items()}, ensure_ascii=False)[:1200])
print("\nNO_VERIFICADO:", len(d["no_verificado"]))
print("  por hueco:", Counter(x["hueco"] for x in d["no_verificado"]))
print("\nVALIDACION SANDBOX:", d["validacion_sandbox"])

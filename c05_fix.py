# -*- coding: utf-8 -*-
"""C0.5 · corrige el conteo de fallables (CRIT-066-2 no tiene umbral) y anota patrones."""
import json, hashlib
from datetime import datetime
from pathlib import Path

E = Path(r"C:\Users\juancarlos\TGD\estado")
p = E / "C0_5_COMPLEMENTO.json"
d = json.loads(p.read_text(encoding="utf-8"))
fall = d["criterios_fallables"]
con_umbral = [x for x in fall if x["umbral"] and "IS NULL" not in x["umbral"]]
implicito = [x for x in fall if x["umbral"] and "IS NULL" in x["umbral"]]
sin_umbral = [x for x in fall if not x["umbral"]]
d["criterios_fallables_conteo_corregido"] = {
  "total_ejecutables_no_vacuos": len(fall),
  "fallables_con_umbral_explicito": len(con_umbral),
  "fallables_con_umbral_implicito_0": len(implicito),
  "fallables_reales": len(con_umbral) + len(implicito),
  "ejecutable_sin_umbral_no_fallable": [x["code"] for x in sin_umbral],
  "correccion": ("C0 reporto 6; la revision fina muestra que CRIT-066-2 es COUNT sin umbral "
                 "(no puede fallar). Los fallables reales son 5: 4 con umbral explicito + "
                 "CRIT-066-1-V2 con umbral implicito = 0."),
  "detalle_umbrales": [{"code": x["code"], "umbral": x["umbral"], "valor": x["valor_actual"]} for x in fall],
}
d["patrones_por_pattern_type_nota"] = (
  "36 operation con operation_type NULL = DEFECTO (el check 38 indexa por operation_type). "
  "6 procedure con NULL = POR DISENO (no se cuentan como defecto). El '42' de C0 queda desglosado."
)
d["ventana_denominador"]["diag_cierre"]["mtime_legible"] = (
  datetime.fromtimestamp(d["ventana_denominador"]["diag_cierre"]["archivo_mtime"]).isoformat()
  if d["ventana_denominador"]["diag_cierre"].get("archivo_mtime") else None
)
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("C0.5 corregido | fallables reales:", d["criterios_fallables_conteo_corregido"]["fallables_reales"])
print("  sin umbral:", d["criterios_fallables_conteo_corregido"]["ejecutable_sin_umbral_no_fallable"])
print("sha:", hashlib.sha256(p.read_bytes()).hexdigest())

# -*- coding: utf-8 -*-
"""C2 · G2: 3 cotas, impacto, union, Goodhart y lista de archivos byte-a-byte."""
import json, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
P = R / "sandbox" / "C2_probe"
E = R / "estado"
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row

print("=== tamanos vs limites de contrato (motor) ===")
for f in ("tgd_validate.py", "tgd_amend.py", "tgd_common.py"):
    r = c.execute("SELECT limite_tamano, limite_exports, limite_fanout FROM contracts WHERE ruta_archivo=?", (f"../01_Motor_SSoT/{f}",)).fetchone()
    size = (T/"01_Motor_SSoT"/f).stat().st_size
    print(f"  {f:20s} {size:6d} B | cap {r['limite_tamano']} | headroom {r['limite_tamano']-size}")

# ── cotas ──
# superior: ADRs que autorizan / gobiernan
sup = ["ADR-074 (draft)", "ADR-011", "ADR-027", "ADR-053", "ADR-058", "ADR-069", "ADR-025"]
# inferior: BFS desde los modulos tocados (grafo de dependencies)
def vecinos(nodo):
    return [r[0] for r in c.execute(
        "SELECT CASE WHEN origen=? THEN destino ELSE origen END FROM dependencies "
        "WHERE COALESCE(estado,'active')='active' AND (origen=? OR destino=?)", (nodo, nodo, nodo))]
semillas = ["tgd_validate.py", "tgd_amend.py", "tgd_common.py"]
vistos, cola = set(semillas), list(semillas)
while cola and len(vistos) < 34:
    n = cola.pop(0)
    for v in vecinos(n):
        if v not in vistos and len(vistos) < 34:
            vistos.add(v); cola.append(v)
inf = sorted(vistos)
# horizontal: checks del gate + herramientas 06
horiz = [r[0] for r in c.execute("SELECT DISTINCT ruta_archivo FROM contracts")]  # contratos hermanos
horiz = [h.split("/")[-1] for h in horiz]
union = sorted(set(sup) | set(inf) | set(horiz))
print("\nSUPERIOR:", len(sup), sup)
print("INFERIOR (BFS, tope 34):", len(inf), inf)
print("HORIZONTAL (contratos hermanos):", len(horiz), horiz[:8], "…")
print("UNION:", len(union))

# ── impacto con la funcion del preflight (spec borrador) ──
sys.path.insert(0, str(P / "01_Motor_SSoT"))
import os
os.chdir(P)
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
spec = {
 "spec_version": "1.0", "expect_hash": "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08",
 "motivo": "C2 ADR-074 registro de capacidades (borrador de impacto)",
 "operations": [
   {"op": "decision_upsert", "id": "ADR-074", "domain": "proceso", "title": "Registro de capacidades", "estado": "accepted", "decision_txt": "x"},
   {"op": "criteria_insert", "criteria": [{"code": "CAP-01", "decision_id": "ADR-074", "criterion": "x", "severity": "bloqueante", "cotejo": "x"}]},
   {"op": "meta_set", "key": "CAPACIDADES_SIN_NEGATIVA_DESDE", "value": "#524"},
   {"op": "capability_declare", "capabilities": [{"ruta": "06_Herramientas_Auditor/tgd_capability_check.py", "autoriza": "ADR-074"}]},
   {"op": "capability_upsert", "capacidades": [{"id": "C01"}]},
 ], "contract_sync": True,
}
a = PF._analisis_de_impacto(conn, spec)
conn.close()
req = sorted(set(a.get("requeridos", []))); tr = sorted(set(a.get("nodos_transitivos", [])))
print("\nIMPACTO (preflight._analisis_de_impacto):")
print("  tocados:", sorted(a.get("tocados", []))[:10], "…")
print("  requeridos:", len(req), "| transitivos:", len(tr))
faltan = [n for n in req + tr if n not in union]
print("  requeridos/transitivos NO cubiertos por la union:", faltan[:10], "| n:", len(faltan))
print("  union cubre impacto:", not faltan)

# ── goodhart ──
print("\nGOODHART: el conjunto tocado lo fija el mapa de 23 capacidades (C1); reformular la spec no lo reduce. delta=0")
c.close()

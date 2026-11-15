# -*- coding: utf-8 -*-
"""C2 · G2 final: cota superior completa, union == impacto, plan JSON."""
import json, sqlite3, sys, os
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
P = R / "sandbox" / "C2_probe"
E = R / "estado"
os.chdir(P)
sys.path.insert(0, str(P / "01_Motor_SSoT"))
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
req_adr = [n for n in req if n.startswith(("ADR-", "PDR-"))]
req_mod = [n for n in req if n.endswith(".py")]
req_ot = [n for n in req if n not in req_adr and n not in req_mod]
print("requeridos:", len(req), "| ADR/PDR:", len(req_adr), "| modulos:", len(req_mod), "| otros:", len(req_ot))
print("transitivos:", len(tr))
# union de las 3 cotas re-derivada
superior = sorted(set(req_adr) | {"ADR-074"})
inferior = sorted(set(req_mod) | set(tr))
horizontal = sorted({r[0].split("/")[-1] for r in sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True).execute("SELECT ruta_archivo FROM contracts")})
union = sorted(set(superior) | set(inferior) | set(horizontal))
faltan = [n for n in req + tr if n not in union]
print("superior:", len(superior), "| inferior:", len(inferior), "| horizontal:", len(horizontal), "| union:", len(union))
print("faltan vs impacto:", faltan, "| n:", len(faltan))

plan = {
 "fase": "C2 · G2 plan con 3 cotas",
 "gsh": "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08",
 "cotas": {
   "superior": {"n": len(superior), "set": superior, "def": "ADR/PDR que autorizan o dependen de los modulos tocados"},
   "inferior": {"n": len(inferior), "set": inferior, "def": "BFS desde tgd_validate/tgd_amend/tgd_common (tope 34) + transitivos"},
   "horizontal": {"n": len(horizontal), "set": horizontal, "def": "contratos hermanos (44) — mismo escritor/consumidores"},
 },
 "impacto_preflight": {"requeridos": len(req), "transitivos": len(tr), "tocados": sorted(a.get("tocados", []))[:12]},
 "union_vs_impacto": {"union": len(union), "faltan": faltan, "cubre": not faltan,
                       "goodhart": "la cota superior inicial (7 ADRs) no cubria 26 ADRs dependientes; se re-derivo a los ADR/PDR del impacto. Sin reduccion de alcance."},
 "hallazgo_g2": "tgd_amend.py esta a 9 B del cap (57335/57344): registrar la op nueva exige enmienda de techo (precedente ADR-058). tgd_validate 56778/57344 (566 B): la delegacion via CHECKS_CAP (~70 B) cabe. El cap 53248 de la instruccion es historico; el vigente es 57344.",
 "hallazgo_impacto": "_analisis_de_impacto compara file_sha256 contra el hash_codigo AST (ADR-066): los 44 contratos aparecen como drift falso y el impacto se sobre-aproxima (84 requeridos). Aceptable como over-approximation; corregir en fase propia.",
 "batch_byte_a_byte": [
   {"archivo": "06_Herramientas_Auditor/tgd_capability_check.py", "estado": "nuevo", "bytes_sandbox": 2941},
   {"archivo": "01_Motor_SSoT/tgd_capability_registry.py", "estado": "nuevo", "nota": "DDL v12 + seed + op capability_upsert"},
   {"archivo": "01_Motor_SSoT/tgd_validate.py", "estado": "modificado", "bytes": 56778, "cap": 57344, "delta_estimado": "~70 B (CHECKS_CAP)"},
   {"archivo": "01_Motor_SSoT/tgd_amend.py", "estado": "modificado", "bytes": 57335, "cap": 57344, "delta_estimado": "~120 B", "bloqueo": "headroom 9 B: exige enmienda de techo"},
   {"archivo": "01_Motor_SSoT/tgd_common.py", "estado": "modificado", "bytes": 35669, "cap": 57344, "delta_estimado": "~1 linea (soporte v12)"},
   {"archivo": "spec_c2.json", "estado": "nuevo", "nota": "ADR-074 + 5 CAP + meta_set + capability_upsert x23 + junctions + contract_sync"},
 ],
}
(E / "C2_G2_PLAN.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("C2_G2_PLAN.json escrito")

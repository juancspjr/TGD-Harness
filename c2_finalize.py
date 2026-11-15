# -*- coding: utf-8 -*-
"""C2 · finaliza G0/G1/G2: JSON de G0, batch, sums, plan."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
T = R / "taller"

g0 = {
 "fase": "C2 · G0 medir antes",
 "hipotesis_declarada_antes": [
   "H1: elements = (id, formato_dominio, regla, ref_decision, estado)",
   "H2: capability_declare escribe contracts (generador='capability_declare'), NO elements",
   "H3: las 3 CAP:EXTRACTOR_* viven en elements (active, ADR-071) y nacieron por element_insert (#499)",
   "H4: no existe tabla capabilities",
 ],
 "medido": {
   "elements_columnas": ["id", "formato_dominio", "regla", "ref_decision", "estado"],
   "cap_extractor": [
     {"id": "CAP:EXTRACTOR_JSON_STDLIB", "estado": "active", "ref_decision": "ADR-071"},
     {"id": "CAP:EXTRACTOR_MARKDOWN_STDLIB", "estado": "active", "ref_decision": "ADR-071"},
     {"id": "CAP:EXTRACTOR_CSV_STDLIB", "estado": "active", "ref_decision": "ADR-071"},
   ],
   "changeset_499_ops": ["element_insert"],
   "capability_declare_target": "contracts",
   "capability_declare_filas": ["tgd_diagnostic_check.py", "tgd_jev_api.py", "tgd_microtest_f11.py"],
   "existe_capabilities": False,
   "tamanos": {
     "tgd_validate": {"bytes": 56778, "cap": 57344, "headroom": 566},
     "tgd_amend": {"bytes": 57335, "cap": 57344, "headroom": 9},
     "tgd_common": {"bytes": 35669, "cap": 57344, "headroom": 21675},
   },
 },
 "correcciones_al_plan": [
   "capability_declare NO escribe elements: escribe contracts. Las 3 CAP:EXTRACTOR_* nacieron por element_insert (#499).",
   "El seed de las 23 capacidades no puede ser 'capability_declare x23' (eso crearia 23 contratos de herramientas): exige una op nueva capability_upsert (nuevo modulo registry).",
   "El cap vigente es 57344 (ADR-058), no 53248. tgd_validate 56778 (566 B libres); tgd_amend 57335 (9 B libres) -> registrar la op nueva exige enmienda de techo (precedente ADR-058).",
   "CAP-02/CAP-05 exigen conocer el contraejemplo_estado por criterio: el DDL agrega 2 columnas a criteria (contraejemplo_estado, contraejemplo_fuente) y las siembra desde C1.7 (212 filas).",
 ],
 "g1": json.loads((E / "C2_G1_RESULTADO.json").read_text(encoding="utf-8")),
 "g2": json.loads((E / "C2_G2_PLAN.json").read_text(encoding="utf-8")),
}
(E / "C2_G0_ESQUEMA.json").write_text(json.dumps(g0, ensure_ascii=False, indent=1), encoding="utf-8")

files = [E / "C2_G0_ESQUEMA.json", E / "C2_G1_RESULTADO.json", E / "C2_G2_PLAN.json",
         E / "C2_G1_EVIDENCIA" / "00_positiva.txt", E / "C2_G1_EVIDENCIA" / "99_limpia.txt"]
files += sorted((E / "C2_G1_EVIDENCIA").glob("N*.txt"))
files += [R / "c2_g0.py", R / "c2_g1_setup.py", R / "c2_g1_test.py", R / "c2_g2.py", R / "c2_g2_final.py",
          T / ".." / "sandbox" / "C2_probe" / "06_Herramientas_Auditor" / "tgd_capability_check.py"]
lines = []
for f in files:
    if not f.is_file(): print("FALTA", f); continue
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    lines.append(f"{h}  {f.stat().st_size}  {f.relative_to(R).as_posix()}")
    print(f"{f.relative_to(R).as_posix():58s} {f.stat().st_size:7d}  {h}")
(E / "C2_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("C2_SHA256SUMS:", len(lines))

# plan
p = E / "PLAN_VIGENTE.json"
plan = json.loads(p.read_text(encoding="utf-8"))
plan["c2_g0_g2"] = {
 "estado": "G0/G1/G2 COMPLETADOS en sandbox; G3 PENDIENTE DE AUTORIZACION",
 "g0": "elements 5 cols · capability_declare->contracts (correccion) · 3 CAP activas · cap real 57344 (tgd_amend 9 B libres)",
 "g1": "sandbox C2_probe: 7 tablas + 2 columnas criteria; 23 capacidades (0 COMPLETA/2 PARCIAL/1 DECLARADA/2 DUPLICADA/3 ROTA/15 SIN_JUEZ); CAP-01..05 VERDE con 5 negativas armadas + limpia; A==B",
 "g2": "3 cotas: superior 44, inferior 47, horizontal 44, union 88; impacto 84+6 cubierto; Goodhart: cota superior inicial incompleta (26 ADRs) re-derivada",
 "bloqueo_g3": "tgd_amend 57335/57344 (9 B): la op capability_upsert y la migracion v12 exigen enmienda de techo ADR-074 (precedente ADR-058) o rediseno",
 "batch": "ver estado/C2_G2_PLAN.json · 5 archivos + spec_c2.json",
 "siguiente": "presentar el lote y esperar la linea de autorizacion del Propietario",
}
p.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("plan actualizado")

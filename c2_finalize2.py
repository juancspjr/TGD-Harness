# -*- coding: utf-8 -*-
"""C2 · finaliza G0-b/G1b: dispatch, rediseno fanout, batch final, sums, plan."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
P = R / "sandbox" / "C2_lote"

g0 = json.loads((E / "C2_G0_ESQUEMA.json").read_text(encoding="utf-8"))
g0["g0b_dispatch"] = {
  "registro": "OPERACIONES = {nombre[3:]: fn ...} + 5 asignaciones de tgd_telemetry (lineas 370-384)",
  "alta_capability_upsert": "una linea: OPERACIONES['capability_upsert'] = tgd_telemetry.op_capability_upsert",
  "dispatch_central": "generico (if tipo not in OPERACIONES / OPERACIONES[tipo](cur, op)): NO requiere cambios",
  "preflight": "OPERACIONES_VALIDAS y FORMAS se derivan por AST de tgd_amend.py + tgd_telemetry.py: la op debe vivir en uno de esos dos; se elige tgd_telemetry (4.135 B libres) por precedente #84/#97",
  "fanout": "tgd_validate ya tiene 8/8 conexiones; importar el modulo nuevo daba 9>8 (CONTRACT_FANOUT_EXCEEDED medido). REDISENO: los CAP se exponen via tgd_diagnostic_check (ya importado, 6/8); el validador hace CHECKS.extend(tgd_diagnostic_check.CHECKS_CAP) sin import nuevo",
  "modulo_06": "la ruta 06_Herramientas_Auditor del plan se corrige a 01_Motor_SSoT: el validador solo importa 01; los contratos capability_declare son de archivos 01; un contrato de 06 lo retiraria contract_sync",
}
g0["g1b"] = json.loads((E / "C2_G1B_RESULTADO.json").read_text(encoding="utf-8"))
(E / "C2_G0_ESQUEMA.json").write_text(json.dumps(g0, ensure_ascii=False, indent=1), encoding="utf-8")

# batch final
batch = [
 {"archivo": "01_Motor_SSoT/tgd_capability_check.py", "estado": "nuevo", "bytes": 5052, "cap": 57344, "cabe": True, "nota": "CAP-01..05 + CHECKS_CAP"},
 {"archivo": "01_Motor_SSoT/tgd_capability_registry.py", "estado": "nuevo", "bytes": 3722, "cap": 57344, "cabe": True, "nota": "DDL v12 + upsert + sembrar_criterios"},
 {"archivo": "01_Motor_SSoT/tgd_diagnostic_check.py", "estado": "mod", "bytes": 36482, "cap": 57344, "cabe": True, "nota": "importa capability_check y expone CHECKS_CAP (fanout 6/8)"},
 {"archivo": "01_Motor_SSoT/tgd_telemetry.py", "estado": "mod", "bytes": 54614, "cap": 57344, "cabe": True, "nota": "op_capability_upsert (4.135 B libres)"},
 {"archivo": "01_Motor_SSoT/tgd_amend.py", "estado": "mod", "bytes": 58577, "cap": 61440, "cabe": True, "nota": "registro de op + migracion v12 (techo ADR-074)"},
 {"archivo": "01_Motor_SSoT/tgd_validate.py", "estado": "mod", "bytes": 56828, "cap": 57344, "cabe": True, "nota": "CHECKS.extend(diagnostic_check.CHECKS_CAP); sin import nuevo (fanout 8/8)"},
 {"archivo": "01_Motor_SSoT/tgd_common.py", "estado": "mod", "bytes": 36353, "cap": 57344, "cabe": True, "nota": "SCHEMA_VERSION_SOPORTADA=12"},
 {"archivo": "01_Motor_SSoT/tgd_contract_scan.py", "estado": "mod", "bytes": 13485, "cap": 57344, "cabe": True, "nota": "LIMITES_POR_ARCHIVO={tgd_amend.py:61440}"},
 {"archivo": "spec_c2.json", "estado": "nuevo", "nota": "ADR-074 + techo + DEUDA-DIVISION-AMEND + meta_set umbrales/ventana + 5 CAP + 23 capability_upsert + junctions + 212 estados + task_upsert #524 + contract_sync + impacto + battery_proof"},
]
g2 = json.loads((E / "C2_G2_PLAN.json").read_text(encoding="utf-8"))
g2["batch_byte_a_byte"] = batch
g2["g1b"] = {
  "veredicto": "VERDE (CAP-01..05 positivos + 5 negativas + limpia)",
  "sync": "46 contratos · GSH 78ae5c85 -> 37cc4d6f · verify 0 drifts",
  "validate": "51/59; CAP-01..05 VERDE; ROJOs esperados pre-publicacion: H01, H02, NEW-02, OBS-1, OBS-2, PATTERN, CONN-DECLARED, GATE-PLAN(#524 sync standalone)",
  "shas_negativas": {"N1": "394a03f2", "N2": "5bd1eb31", "N3": "0751c362", "N4": "f78010c1", "N5": "3e53edad", "positiva_limpia": "384e2499"},
}
(E / "C2_G2_PLAN.json").write_text(json.dumps(g2, ensure_ascii=False, indent=1), encoding="utf-8")

files = [E / "C2_G0_ESQUEMA.json", E / "C2_G1_RESULTADO.json", E / "C2_G1B_RESULTADO.json", E / "C2_G2_PLAN.json"]
files += sorted((E / "C2_G1B_EVIDENCIA").glob("*.txt"))
files += sorted((E / "C2_G1_EVIDENCIA").glob("*.txt"))
files += [R / "c2_tgd_capability_check.py", R / "c2_tgd_capability_registry.py",
          R / "c2_g0.py", R / "c2_g1_setup.py", R / "c2_g1_test.py", R / "c2_g1b.py",
          R / "c2_g1b_fix.py", R / "c2_g1b_redesign.py", R / "c2_g2.py", R / "c2_g2_final.py"]
lines = []
for f in files:
    if not f.is_file(): continue
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    lines.append(f"{h}  {f.stat().st_size}  {f.relative_to(R).as_posix()}")
(E / "C2_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("C2_SHA256SUMS:", len(lines))
print("batch:", [(b["archivo"].split("/")[-1], b.get("bytes"), b.get("cap"), b.get("cabe")) for b in batch])

# -*- coding: utf-8 -*-
"""C1.5 · correcciones finales: fallables por sustancia, A/B, asignaciones, cadenas, mapa v2."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
C = json.loads((E / "C1_CAPACIDADES.json").read_text(encoding="utf-8"))
c0 = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))

A = ["H01", "H02", "NEW-01", "NEW-03", "NEW-04", "OBS-2", "OBS-3", "CONN-DECLARED",
     "HIJO-VERIFIED", "GATE-PLAN", "CERTEZA-SIN-NULL", "HONESTY", "ANTI-HARDCODEO",
     "PATTERN", "TASKS", "NEW-06"]
B = ["F09", "H07", "CICLO-7-PUERTAS", "DIAG-VERIFIED"]

fallables = [
 {"code": "CRIT-064-1-V2", "adr": "ADR-064",
  "propiedad": "biyeccion 16=16=16 (publicadas == regenerables == disco)",
  "cotejo": "SELECT CASE WHEN COUNT(DISTINCT ruta) >= 16 THEN 0 ELSE 1 END FROM views",
  "verifica_propiedad": False, "clase": "UMBRAL_INERCIAL", "contraejemplo": "CE2_CRIT-064-1-V2.txt"},
 {"code": "CRIT-064-2-V2", "adr": "ADR-064",
  "propiedad": "los 6 MMD nuevos existen y se derivan por codigo",
  "cotejo": "SELECT CASE WHEN COUNT(*) >= 6 THEN 0 ELSE 1 END FROM graph_derivations",
  "verifica_propiedad": False, "clase": "UMBRAL_INERCIAL", "contraejemplo": "CE3_CRIT-064-2-V2.txt"},
 {"code": "CRIT-065-1-V2", "adr": "ADR-065",
  "propiedad": "conectores JEV/broker con techo y 0 lectores de gate (JEV operativo)",
  "cotejo": "SELECT CASE WHEN COUNT(*) >= 13 THEN 0 ELSE 1 END FROM jev_evaluations",
  "verifica_propiedad": False, "clase": "UMBRAL_INERCIAL", "contraejemplo": "CE1_CRIT-065-1-V2.txt",
  "hecho": "13 filas = 6 analogo_ok + 3 http_error + 4 sin_configurar; 0 exito real; JEV_CALIBRACION.json ausente"},
 {"code": "CRIT-066-1-V2", "adr": "ADR-066",
  "propiedad": "hash_codigo = ast_sha256 y battery_proof con gsh == state_hash_before",
  "cotejo": "SELECT COUNT(*) FROM contracts WHERE hash_codigo IS NULL OR TRIM(hash_codigo)=''",
  "verifica_propiedad": False, "clase": "UMBRAL_INERCIAL", "contraejemplo": "CE4_CRIT-066-1-V2.txt",
  "hecho": "un hash 'x' (no ast_sha256) pasa el cotejo"},
 {"code": "CRIT-067-1-V2", "adr": "ADR-067",
  "propiedad": "los 5 manuales viajan en DOCUMENTACION/ y sus comandos fueron ejecutados",
  "cotejo": "SELECT CASE WHEN COUNT(*) >= 3 THEN 0 ELSE 1 END FROM deliverables",
  "verifica_propiedad": False, "clase": "UMBRAL_INERCIAL", "contraejemplo": "CE5_CRIT-067-1-V2.txt",
  "hecho": "3 zips historicos pasan; ninguno de los 5 manuales existe en taller ni en el zip"},
]

# actualizar fichas
for t in C["top_down"]:
    t["fallables_sustantivos"] = 0
    t["checks_reales"] = [x for x in t["checks"] if x in A]
    t["n_checks_reales"] = len(t["checks_reales"])
    t["estado_anterior_c15"] = t["estado"]
    if t["id"] == "C11":
        t["estado"] = "SIN_JUEZ"
        t["hueco"] = "los 3 criterios V2 son inerciales; H01 (16=16=16) es el juez real de la biyeccion"
    elif t["id"] == "C12":
        t["adrs"] = sorted(set(t["adrs"] + ["ADR-067"]))
        t["criterios"] = sorted(set(t["criterios"] + ["CRIT-067-1", "CRIT-067-1-V2"]))
        t["n_criterios"] = len(t["criterios"]); t["n_fallables"] = 1
        t["estado"] = "SIN_JUEZ"
        t["hueco"] = "CRIT-067-1-V2 reasignado desde C20, pero es inercial; instalador Windows no existe"
    elif t["id"] == "C13":
        t["estado"] = "PARCIAL"
        t["funcional"] = "CANARY (json/md/csv 251/251 + 3 negativas; sin activacion)"
        t["hueco"] = "extractores CAP:EXTRACTOR_* en probacion (elements); falta activacion por la puerta y extractores de lenguajes de codigo"
    elif t["id"] == "C20":
        t["adrs"] = [x for x in t["adrs"] if x != "ADR-067"]
        t["criterios"] = [x for x in t["criterios"] if not x.startswith("CRIT-067")]
        t["n_criterios"] = len(t["criterios"]); t["n_fallables"] = 0
        t["hueco"] = "CRIT-067-1-V2 se reasigno a C12 (pertenece a manuales/paquete, no al harness)"

# sin juez: todos los ADRs con criterios (los 5 V2 son inerciales)
adrs_sin_juez = [a["id"] for a in c0["adrs_pdrs"] if a["n_criterios"] > 0]
C["huecos"]["sin_juez_adrs"] = adrs_sin_juez
C["huecos"]["sin_juez_adrs_n"] = len(adrs_sin_juez)
C["huecos"]["fallables_sustantivos"] = 0

corr = {
 "fase": "C1.5 · correcciones antes de C2",
 "fallables_por_sustancia": fallables,
 "resumen_fallables": {"total": 5, "propiedad_real": 0, "umbral_inercial": 5,
                        "conclusion": "los 5 criterios V2 de #522 son conteos con umbral, no propiedades; el gate no tiene criterios sustantivos"},
 "checks_A_comparacion": [{"cid": cid, "linea": next((x["detalle"] for x in c0["checks_gate"] if x["cid"] == cid), "")[:180]} for cid in A],
 "checks_B_solo_conteo": [{"cid": cid, "linea": next((x["detalle"] for x in c0["checks_gate"] if x["cid"] == cid), "")[:180]} for cid in B],
 "denominador_real_gate": {"A_comparacion": 16, "B_solo_conteo": 4, "sin_denominador": 34, "total": 54,
                            "lectura": "solo 16/54 checks comparan de verdad; 4/54 solo cuentan; 34/54 no declaran ventana"},
 "obs2": {"linea": "95 conexiones de contracts = 97 aristas usa activas",
          "veredicto": "VERDE", "por_que": "el check verifica CONTENCION (cada conexion declarada tiene arista usa), no igualdad",
          "aristas_extra": [["p_modulos", "d_modulos"], ["p_multimedia_usb_fuentes", "d_multimedia_usb_fuentes"]],
          "consulta": "97 aristas usa activas; 95 tokens en contracts.conexiones; anti-join declaradas-reales = 0",
          "defecto": "redaccion: el '=' sugiere igualdad; la logica es contencion"},
 "asignaciones": {
   "C20": {"fallable_medido": "CRIT-067-1-V2 (deliverables>=3, ADR-067) — NO CRIT-066-1-V2",
            "correccion": "ADR-067 y su criterio se reasignan a C12 (manuales/paquete); C20 queda con 0 fallables",
            "estado": "DUPLICADA (sin cambio)"},
   "C12": {"fallable_asignado": "CRIT-067-1-V2", "clase": "UMBRAL_INERCIAL", "estado": "SIN_JUEZ (el criterio reasignado es inercial)"},
   "C13": {"hallazgo": "3 elementos CAP:EXTRACTOR_{JSON,MARKDOWN,CSV}_STDLIB en elements (estado active, ref ADR-071, regla 'estado probacion')",
            "no_contadas": "C0 no consulto elements para capacidades; no estaban en C09 ni en C13",
            "estado": "PARCIAL (CANARY)"}
 },
 "cadenas": [
   {"cadena": "C17 automejora -> C16 autoregeneracion -> evolve", "evidencia": "evolve_help exit 1: NEW-E rastro del taller en tgd_check_54.py: 'ADR-069'", "efecto": "la automejora no puede re-ejecutarse sobre este arbol"},
   {"cadena": "C03 suficiencia -> C05 JEV", "evidencia": "13 evaluaciones: 6 analogo_ok + 3 http_error + 4 sin_configurar; 0 exito real; JEV_CALIBRACION.json ausente; PDR-041 0 lectores", "efecto": "sin JEV no hay medicion de suficiencia por residual"},
   {"cadena": "C13 multi-lenguaje -> extractores no-Python", "evidencia": "CAP:EXTRACTOR_* en probacion (190/190, 60/60, 1/1 + 3 negativas); contracts 44 Python; 0 extractores de lenguajes de codigo", "efecto": "multi-lenguaje de codigo sigue en 0"}
 ],
 "estados_corregidos": {
   "C11": "COMPLETA -> SIN_JUEZ (3 V2 inerciales; H01 es el juez real)",
   "C12": "SIN_JUEZ (criterio reasignado inercial)",
   "C13": "DECLARADA -> PARCIAL (CANARY)",
   "C20": "DUPLICADA (1 -> 0 fallables)",
   "distribucion": {s: sum(1 for t in C["top_down"] if t["estado"] == s) for s in sorted({t["estado"] for t in C["top_down"]})}
 },
 "contraejemplos": sorted(p.name for p in (E / "C1_5_CONTRAEJEMPLOS").glob("*.txt")),
}
(E / "C1_5_CORRECCIONES.json").write_text(json.dumps(corr, ensure_ascii=False, indent=1), encoding="utf-8")
(E / "C1_CAPACIDADES.json").write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")

# mapa v2
L = ["# C1 · MAPA DE CAPACIDADES — v2 (corregido por C1.5)", "",
     f"GSH `{c0['meta']['gsh']}` · C0 `{C['meta']['c0_sha256'][:12]}…` · C0.5 `{C['meta']['c05_sha256'][:12]}…`", "",
     "`estado` = gobernanza (taxonomía 8 estados). `funcional` = si el código opera, medido. `checks reales` = checks de la lista A (comparación real).", "",
     "| ID | Capacidad | Capa | Estado gob. | Funcional | Fallables sustantivos | Checks reales | Evidencia | Hueco |",
     "|---|---|---|---|---|---:|---|---|---|"]
for t in C["top_down"]:
    L.append(f"| {t['id']} | {t['nombre']} | {t['capa']} | **{t['estado']}** | {t['funcional']} | {t['fallables_sustantivos']} | {t['n_checks_reales']} | {', '.join(t['evidencia']) or '—'} | {(t['hueco'] or '')[:70]} |")
L += ["", "## Fallables por sustancia (los 5 V2)", "",
      "| Criterio | ADR | Propiedad declarada | ¿Verifica? | Clase | Contraejemplo |", "|---|---|---|---|---|---|"]
for f in fallables:
    L.append(f"| {f['code']} | {f['adr']} | {f['propiedad'][:60]} | **NO** | {f['clase']} | {f['contraejemplo']} |")
L += ["", "## Checks: comparación real vs solo conteo", "",
      f"**A · comparación real ({len(A)}/54)**: " + ", ".join(A), "",
      f"**B · solo conteo ({len(B)}/54)**: " + ", ".join(B), "",
      f"**Sin denominador (34/54)**: los demás. Denominador real del gate: **16/54** con comparación; 4/54 solo conteo.", "",
      "## OBS-2 · por qué 95 ≠ 97 pasa", "",
      "El check verifica **contención** (cada conexión declarada tiene arista `usa`), no igualdad. Las 2 aristas extra son legítimas del dominio Multimedia USB (`p_modulos→d_modulos`, `p_multimedia_usb_fuentes→d_multimedia_usb_fuentes`), no declaradas por contratos. El `=` de la línea es un **defecto de redacción**; la lógica es contención.", "",
      "## Cadenas de bloqueo", ""]
for c in corr["cadenas"]:
    L.append(f"- **{c['cadena']}** — {c['evidencia']} → {c['efecto']}")
(E / "C1_MAPA.md").write_text("\n".join(L) + "\n", encoding="utf-8")

print("C1.5 correcciones:", (E / "C1_5_CORRECCIONES.json").stat().st_size, "bytes")
print("distribucion:", corr["estados_corregidos"]["distribucion"])
print("sin_juez_adrs:", len(adrs_sin_juez))
print("C1_MAPA.md v2:", (E / "C1_MAPA.md").stat().st_size, "bytes")
print("sha C1_5:", hashlib.sha256((E / "C1_5_CORRECCIONES.json").read_bytes()).hexdigest())

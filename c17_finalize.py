# -*- coding: utf-8 -*-
"""C1.7 · finaliza mapa v4, plan (fix 24/14->23/15) y sums."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
res = json.loads((E / "C1_7_RESUMEN.json").read_text(encoding="utf-8"))

# mapa v4
v3 = (E / "C1_MAPA.md").read_text(encoding="utf-8")
extra = ["", "## C1.7 · Contraejemplos específicos por grupo (v4)", "",
         f"**212 criterios**: A **{res['por_grupo']['A']}** (negativa literal en el cotejo: {res['por_fuente']['cotejo_literal']} cotejo_literal + {res['por_fuente']['bateria_citada']} batería_citada) · B **{res['por_grupo']['B']}** (INVERIFICABLE_HOY) · C **{res['por_grupo']['C']}** (ataque mal dirigido) · D **{res['por_grupo']['D']}** (contradice medición, CE ejecutados) · E **{res['por_grupo']['E']}** (PLANTILLA_NO_EJECUTADA).", "",
         f"**Estados**: EJECUTADO {res['por_estado']['EJECUTADO']} · PROPUESTO_ESPECIFICO {res['por_estado']['PROPUESTO_ESPECIFICO']} · INVERIFICABLE_HOY {res['por_estado']['INVERIFICABLE_HOY']} · PLANTILLA_NO_EJECUTADA {res['por_estado']['PLANTILLA_NO_EJECUTADA']}.", "",
         f"**Confianza**: alta {res['por_confianza']['alta']} (solo ejecutados) · media {res['por_confianza']['media']} · baja {res['por_confianza']['baja']}.", "",
         "**Esquema nuevo por criterio**: `forma_propuesta` · `contraejemplo_texto` · `contraejemplo_estado` · `contraejemplo_fuente` · `confianza` · `evidencia` (sha del log si EJECUTADO).", "",
         "**Grupo B (INVERIFICABLE_HOY)**: SIGNATURE_INVALID (Ed25519, DEUDA-H15), ROOT_MISMATCH (Merkle, ADR-002/DEUDA-H15), ANCHOR_STALE (RFC 3161, ADR-022), CACHE_KEY_AMBIGUOUS y CACHE_STALE (ADR-014 §5f), GATE_DOUBLE_MISMATCH (PDR-009).", "",
         "**Grupo C (ataque mal dirigido)**: GRAPH_CYCLE (quitar aristas elimina ciclos; el ataque es AGREGAR la arista que cierra el ciclo) · CRIT-066-1 (mutar un byte cambia el AST; el ataque es cambiar solo un comentario y verificar hash invariante).", "",
         "**Grupo D (contradice medición)**: los 5 V2. CE1-CE5 midieron que el cotejo vigente PASA con la violación; el campo `medicion_actual` declara eso y la forma sustantiva declara lo que debería ser.", "",
         "**Reconciliación 24/14 → 23/15**: PLAN_VIGENTE decía existencia 24 / ejecutabilidad 14; C1_6_FORMAS (tras el fix de 065-1-V2) dice 23/15. Canónico: **23/15** (065 pasó de existencia a ejecutabilidad). Plan corregido.", "",
         "**Regla C2**: CRITERIO-SIN-NEGATIVA — sin contraejemplo ejecutado no es criterio; el campo `contraejemplo_estado` separa lo ejecutado de lo propuesto."]
(E / "C1_MAPA.md").write_text(v3 + "\n".join(extra) + "\n", encoding="utf-8")

# plan: fix formas y añadir c1_7
p = E / "PLAN_VIGENTE.json"
plan = json.loads(p.read_text(encoding="utf-8"))
plan["c1_6_barrido"]["formas"] = "212 criterios: igualdad_hash 48, contencion 41, validez_estructural 25, existencia 23, ejecutabilidad 15, biyeccion 11, ninguna 49 (canonico 23/15; corrige 24/14)"
plan["c1_7_formas"] = {
 "estado": "COMPLETADO (read-only)",
 "artefactos": ["estado/C1_7_FORMAS.json", "estado/C1_7_RESUMEN.json", "estado/C1_MAPA.md v4"],
 "grupos": res["por_grupo"], "estados": res["por_estado"], "confianza": res["por_confianza"],
 "ejecutados": 5, "hueco": "207/212 sin contraejemplo ejecutado (69 propuestos específicos, 6 inverificables, 132 plantilla)",
 "reconciliacion": "24/14 -> 23/15 (canonico)",
 "regla_c2": "CRITERIO-SIN-NEGATIVA"
}
p.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")

files = [E / "C1_7_FORMAS.json", E / "C1_7_RESUMEN.json", E / "C1_MAPA.md",
         R / "c17_validate.py", R / "c17_probe_a.py", R / "c17_reclassify.py", R / "c17_finalize.py"]
lines = []
for f in files:
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    lines.append(f"{h}  {f.stat().st_size}  {f.relative_to(R).as_posix()}")
    print(f"{f.relative_to(R).as_posix():32s} {f.stat().st_size:7d}  {h}")
(E / "C1_7_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("C1_MAPA.md v4:", (E / "C1_MAPA.md").stat().st_size)
print("grupos:", res["por_grupo"], "| estados:", res["por_estado"])

# -*- coding: utf-8 -*-
"""C1 · rigor: aplica la taxonomia estricta (SIN_JUEZ si 0 fallables), separa funcional, regenera mapa."""
import json, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
p = E / "C1_CAPACIDADES.json"
d = json.loads(p.read_text(encoding="utf-8"))

FUNC = {
 "C01": "PARCIAL", "C02": "VERDE (1 ROJO PATTERN declarado)", "C03": "PARCIAL", "C04": "VERDE",
 "C05": "ROTA", "C06": "PARCIAL", "C07": "VERDE", "C08": "VERDE", "C09": "PARCIAL",
 "C10": "VERDE", "C11": "VERDE", "C12": "PARCIAL", "C13": "AUSENTE", "C14": "PARCIAL",
 "C15": "VERDE", "C16": "ROTA", "C17": "ROTA", "C18": "PARCIAL", "C19": "PARCIAL",
 "C20": "PARCIAL", "C21": "AUSENTE", "C22": "PARCIAL", "C23": "AUSENTE",
}
ROTA = {"C05", "C16", "C17"}
DUP = {"C09", "C20"}

for t in d["top_down"]:
    t["funcional"] = FUNC.get(t["id"], "NO_VERIFICADO")
    if t["id"] in ROTA:
        t["estado"] = "ROTA"
        t["regla"] = "comando del componente falla (evidencia)"
    elif t["id"] in DUP:
        t["estado"] = "DUPLICADA"
        t["regla"] = "N implementaciones de la misma capacidad (sha medido)"
    elif not t["modulos"]:
        t["estado"] = "DECLARADA"
        t["regla"] = "ADR existe, sin codigo en el inventario"
    elif t["n_criterios"] > 0 and t["n_fallables"] == 0:
        t["estado"] = "SIN_JUEZ"
        t["regla"] = "ADR con criterios pero 0 fallables (prosa/vacuos)"
    elif t["n_criterios"] == 0 or len(t["checks"]) == 0:
        t["estado"] = "PARCIAL"
        t["regla"] = "codigo existe; faltan criterios o checks"
    else:
        t["estado"] = "COMPLETA"
        t["regla"] = "ADR + criterio fallable + codigo + check + evidencia"
    if t["estado"] == "SIN_JUEZ":
        t["hueco"] = ("re-derivar criterios fallables (hoy 0/" + str(t["n_criterios"]) +
                      "); " + (t["hueco"] or ""))

# sin juez exacto
sin_juez = [a["id"] for a in d["top_down"] if False]  # placeholder
# recalcular desde C0
c0 = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
adrs_sin_juez = [a["id"] for a in c0["adrs_pdrs"] if a["n_criterios"] > 0 and a["n_criterios_fallables"] == 0]
d["huecos"]["sin_juez_adrs"] = adrs_sin_juez
d["huecos"]["sin_juez_adrs_n"] = len(adrs_sin_juez)
d["huecos"]["real_no_listada"] = [{
  "id": "BU02", "nombre": "NUCLEO_SSOT_GUARD",
  "nota": "tiene ley (ADR-015/013/010) y funciona (GSH/guard medidos), pero no aparece como capacidad en la lista top-down del Propietario; se mapea parcialmente a C02/C08/C15."
}]

# MD regenerado
L = ["# C1 · MAPA DE CAPACIDADES (bidireccional, con evidencia)", "",
     f"GSH `{c0['meta']['gsh']}` · C0 `{d['meta']['c0_sha256'][:12]}…` · C0.5 `{d['meta']['c05_sha256'][:12]}…`", "",
     "`estado` = taxonomía de gobernanza (8 estados). `funcional` = si el código opera, medido.", "",
     "| ID | Capacidad | Capa | Estado (gob.) | Funcional | Crit. fallables | Módulos | Checks | Evidencia | Hueco |",
     "|---|---|---|---|---|---:|---:|---:|---|---|"]
for t in d["top_down"]:
    evs = ", ".join(t["evidencia"]) or "—"
    L.append(f"| {t['id']} | {t['nombre']} | {t['capa']} | **{t['estado']}** | {t['funcional']} | {t['n_fallables']}/{t['n_criterios']} | {t['n_modulos']} | {len(t['checks'])} | {evs} | {(t['hueco'] or '')[:80]} |")
L += ["", "## Bottom-up (función observada)", "",
      "| ID | Capacidad observada | Capa | Estado | Módulos | Ventana |", "|---|---|---|---|---:|---|"]
for b in d["bottom_up"]:
    L.append(f"| {b['id']} | {b['nombre']} | {b['capa']} | **{b['estado']}** | {b['n_modulos']} | {b['ventana']} |")
L += ["", "## Conexiones (derivadas de imports entre módulos)", ""]
for t in d["top_down"]:
    if t.get("depende_de"):
        L.append(f"- **{t['id']}** depende de: {', '.join(t['depende_de'])}")
(E / "C1_MAPA.md").write_text("\n".join(L) + "\n", encoding="utf-8")
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("estados:", {s: sum(1 for t in d["top_down"] if t["estado"] == s) for s in sorted({t["estado"] for t in d["top_down"]})})
print("sin_juez_adrs:", len(adrs_sin_juez))
print("C1_MAPA.md:", (E/"C1_MAPA.md").stat().st_size, "bytes")

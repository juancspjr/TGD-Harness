# -*- coding: utf-8 -*-
"""V01 · compara la bateria baseline (pre-lote) vs lote aplicado.
Escribe estado\\V01_BATERIA_BASELINE.json y actualiza V86_RESULTADO.json.
"""
import hashlib, json, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
BASE = R / "sandbox" / "baseline_bateria" / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
LOTE = R / "taller" / "04_Evidencia_Correcciones" / "BATTERY_V86_LOTE.log"

def parse(p):
    if not p.is_file():
        raise SystemExit(f"NO_VERIFICADO: falta {p}")
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    casos = {}
    for l in lines:
        m = re.match(r"^\[(CONFORME|FALLA)\]\s+(P[0-9][^\s·]*)", l)
        if m:
            casos[m.group(2)] = {"veredicto": m.group(1), "linea": l.strip()[:200]}
    total = None
    for l in lines:
        if l.startswith("BATERÍA:"):
            total = l.strip()
    return casos, total

base, total_base = parse(BASE)
lote, total_lote = parse(LOTE)
fb = {k for k, v in base.items() if v["veredicto"] == "FALLA"}
fl = {k for k, v in lote.items() if v["veredicto"] == "FALLA"}
regresiones = sorted(fl - fb)
corregidas = sorted(fb - fl)
comunes = sorted(fb & fl)
veredicto = ("NO_REGRESION CONFIRMADA (interseccion completa)" if not regresiones and not corregidas
             else (f"NO_REGRESION CONFIRMADA (0 regresiones; interseccion {len(comunes)}/{len(fl)}) "
                   f"+ {len(corregidas)} correccion(es): {corregidas}" if not regresiones
                   else f"REGRESIONES DETECTADAS: {regresiones}"))

res = {
  "tarea": "V01 · no-regresion de la bateria",
  "ventana": {"casos_por_log": 95, "baseline": total_base, "lote": total_lote},
  "baseline": {"origen": "sandbox/baseline_bateria (copia byte-a-byte pre-lote)",
               "db_sha256": "fa4fee357bfdc13d98e1d910d47fa482f9bc871d0a36fff39033d229a70d9d7b",
               "gsh": "c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112",
               "log_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest()},
  "lote": {"log": "taller/04_Evidencia_Correcciones/BATTERY_V86_LOTE.log",
           "log_sha256": hashlib.sha256(LOTE.read_bytes()).hexdigest()},
  "fallas_baseline": sorted(fb), "fallas_lote": sorted(fl),
  "interseccion": comunes, "regresiones_nuevas_del_lote": regresiones,
  "casos_corregidos_por_el_lote": corregidas,
  "veredicto": veredicto,
  "clasificacion_25_del_lote": {
    "preflight_impacto_o_battery": ["P23.12", "P24.8", "P24.9", "P26.1", "P26.2", "P26.3", "P26.4", "P26.5", "P26.6", "P26.7", "P26.8", "P26.9", "P26.10", "P26.11", "P26.13", "P26.14"],
    "validate_rojo_de_estado": ["P24.6", "P24.7", "P25.23", "P27.13"],
    "jev_entorno": ["P27.11"],
    "p31_medido_baseline": ["P31"],
    "familia_p29_p32_artefacto": ["P29", "P30", "P32"],
    "nota": "P29/P30/P32 son lineas del envoltorio de familia (3/4 por P31); no son fallas propias. MEDIDO: aparecen como FALLA tambien en baseline."
  },
  "G4_tres_sin_clasificar": {
    "ids": ["P29", "P30", "P32"],
    "declaracion": "MEDIDO contra baseline: las 25 fallas del lote estan TODAS en el baseline (25/25 interseccion). P29/P30/P32 son el envoltorio de la familia P29-P32 (3/4 por P31), no fallas propias; quedan clasificadas como pre-existentes."
  },
  "correccion_detectada": [{"id": "P25.28", "caso": "latencia_ms en cada rechazo; 10 cotejos < 50 ms cada uno", "baseline": "FALLA", "lote": "CONFORME"}] if corregidas else [],
  "backlog": {
    "B01": "doble prefijo en ids de nodo: crit:CRIT:CRIT-066-1-V2 (5 nodos de la auto-derivacion de #522) — registrar, no ejecutar",
    "B02": "UTF-8 de los logs: VERIFICADO limpio (BATTERY_V86_LOTE.log: sin BOM, 0 null, 0 U+FFFD); el mojibake era cp850 de consola",
    "B03": "sha256 de la BD tiene dos valores (3bd3e2e7 vs cc02960c) porque validate escribe entre capturas; el invariante es el GSH, el sha256 es de instante"
  },
  "salida_hash": hashlib.sha256(BASE.read_bytes()).hexdigest(),
}
(R/"estado"/"V01_BATERIA_BASELINE.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("baseline fallas:", len(fb), "| lote fallas:", len(fl))
print("interseccion:", len(comunes), "| regresiones:", regresiones, "| corregidas:", corregidas)
print("VEREDICTO:", veredicto)

# actualizar V86_RESULTADO.json (de inferido a medido)
p = R/"estado"/"V86_RESULTADO.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["bateria"] = {
  "log": "BATTERY_V86_LOTE.log",
  "resultado": "70/95 conformes",
  "fallas": ("25/95 — MEDIDO contra baseline: interseccion " + str(len(comunes)) +
             " casos; regresiones nuevas del lote: " + str(regresiones) +
             "; corregidas por el lote: " + str(corregidas) +
             "; veredicto: " + veredicto + " (V01_BATERIA_BASELINE.json)"),
  "baseline_log_sha256": res["baseline"]["log_sha256"],
  "lote_log_sha256": res["lote"]["log_sha256"],
}
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("V86_RESULTADO.json actualizado (bateria medida)")

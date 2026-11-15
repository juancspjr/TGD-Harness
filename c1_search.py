# -*- coding: utf-8 -*-
"""C1 · busqueda top-down: terminos → ADRs/criterios/checks/modulos (para curar el mapa)."""
import json, sqlite3, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
decs = [dict(r) for r in c.execute("SELECT id, title, decision_txt FROM decisions")]
crits = [dict(r) for r in c.execute("SELECT code, decision_id, criterion, cotejo FROM criteria")]
c.close()
d = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
mods = [e for e in d["elementos"] if e["en_sistema"]]
checks = d["checks_gate"]

CAPS = {
 "C01_flujos_automaticos": ["flujo", "automatic", "intervencion", "orquest"],
 "C02_validacion_multielemento": ["check", "validacion", "multi", "criterio", "gate"],
 "C03_ataques_suficiencia": ["ataque", "adversarial", "suficiencia", "jev", "residual", "mutacion", "bateria", "battery"],
 "C04_plan_adaptativo": ["plan", "adaptativ", "ciclo", "audit_reasoning", "g0", "g6"],
 "C05_jev_selector": ["jev", "selector", "ruta", "oraculo"],
 "C06_analisis_hipotesis": ["hipotesis", "hallazgo", "audit_findings", "t.11", "t.12"],
 "C07_sandbox": ["sandbox", "copia", "desechable", "sanitize", "apply_change"],
 "C08_implementacion_determinista": ["determinist", "huella", "byte", "sha256", "amend", "contract_sync", "expect_hash"],
 "C09_absorcion_dominios": ["absorcion", "dominio", "descriptor", "extractor", "domain"],
 "C10_grafos_adaptativos": ["grafo", "graph", "stack", "adaptativ"],
 "C11_documentacion_gestionada": ["vista", "documentacion", "generate_views", "unificar", "readme", "adr-064", "adr-067"],
 "C12_generador_paquetes": ["paquete", "package", "instalador", "zip", "linux", "windows"],
 "C13_multi_lenguaje": ["lenguaje", "language", "multi", "ast", "typescript", "rust"],
 "C14_skills_mcp": ["skill", "mcp", "plugin", "registro", "scanner", "broker"],
 "C15_gestion_decisiones": ["decision", "adr", "pdr", "consejo"],
 "C16_autoregeneracion": ["autoregener", "restore", "sanitize", "evolve", "reconstru"],
 "C17_automejora": ["automejora", "evolve", "memory_compiler", "pattern_arbiter", "mejora"],
 "C18_memoria_patrones": ["patron", "pattern", "memoria", "memoria_generacion"],
 "C19_memoria_proyecto": ["proyecto", "memoria", "vault", "generacion"],
 "C20_harness_adaptativo": ["harness", "skill", "kit", "dominio", "adaptativ"],
 "C21_cualquier_arquitectura": ["arquitectura", "hexagonal", "puerto", "adaptador", "stack"],
 "C22_adversarial_determinista": ["adversarial", "battery", "bateria", "ataque", "determinist"],
 "C23_orquestacion_roles": ["orquest", "rol", "role", "juez", "contexto", "adr-043", "adr-044"],
}

for cid, terms in CAPS.items():
    tl = [t.lower() for t in terms]
    ads = [x["id"] for x in decs if any(t in ((x["title"] or "") + " " + (x["decision_txt"] or "")).lower() for t in tl)]
    crs = [x["code"] for x in crits if any(t in ((x["criterion"] or "") + " " + (x["cotejo"] or "")).lower() for t in tl)]
    chs = [x["cid"] for x in checks if any(t in ((x["nombre"] or "") + " " + (x["detalle"] or "")).lower() for t in tl)]
    mds = [e["ruta"] for e in mods if any(t in (e["ruta"] + " " + " ".join(e.get("ops", [])) + " " + " ".join(e.get("checks", []))).lower() for t in tl)]
    print("=" * 70)
    print(cid)
    print("  ADRs:", ads[:12])
    print("  criterios:", crs[:10])
    print("  checks:", chs[:12])
    print("  modulos:", [m.split("/")[-1] for m in mds][:14])

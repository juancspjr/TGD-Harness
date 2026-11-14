#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_diagnostico.py — V3 · Diagnóstico AGNÓSTICO de adopción. Escanea el
# entorno del adoptante SIN asumir dominio: detecta (1) intento de harness
# (archivos de reglas/skills/AGENTS.md/CLAUDE.md/system-prompt-like en la
# raíz del proyecto adoptado), (2) herramientas absorbibles — MCP (mcp.json,
# claude_desktop_config.json), plugins (opencode/config, ~/.dsh), tools y
# skills (carpetas skills/, .claude/skills, agent-skills, extensions), IDEs
# (opencode, dsh, cursor, windsurf, code), (3) subdominios de software
# (backend/frontend/bd/devops) por huella de archivos, y (4) semilla de
# deudas técnicas que el agente V3 luego trabaja en loop.
# Cabecera de conexiones: filesystem -> raíz del proyecto adoptado (lectura
# única, sin escritura); sqlite3 -> tgd_core.db (LECTURA; el plan/deudas se
# escriben solo por la puerta tgd_amend desde tgd_agente).
# Autoriza: ADR-1100 (R3 stack declarado al diagnosticar), ADR-1101
# (capacidades: lo detectado se declara ANTES de absorber), ADR-1103
# (diagnóstico agnóstico + plan atomizado + loop por tarea).
# Exit codes: 0 diagnóstico emitido · 2 no hay proyecto.
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C  # noqa: E402

# ── Detectores (listas CERRADAS: crecen por changeset, no por capricho) ──────
# Cada detector nombra: qué archivo/carpeta lo delata y qué pieza clave es.
HUELLAS_HARNESS = {
    "AGENTS.md": "instrucciones de agente al vuelo (harness de prompts)",
    "CLAUDE.md": "instrucciones Claude (harness de prompts)",
    "GEMINI.md": "instrucciones Gemini (harness de prompts)",
    ".cursorrules": "reglas Cursor (harness)",
    "cursor.rules": "reglas Cursor (harness)",
    ".windsurfrules": "reglas Windsurf (harness)",
    ".clinerules": "reglas Cline (harness)",
    ".zcode/AGENTS.md": "instrucciones privadas de agente (harness)",
}
HUELLAS_MCP = {
    ".mcp.json": "servidores MCP del proyecto",
    "mcp.json": "servidores MCP del proyecto",
    "claude_desktop_config.json": "MCP de Claude Desktop",
    ".claude.json": "config Claude con MCP",
    "opencode.json": "config opencode (agentes/MCP)",
    ".opencode.json": "config opencode (agentes/MCP)",
}
HUELLAS_IDE = {
    "opencode": ("opencode.json", ".opencode.json", ".opencode/"),
    "dsh": (".dsh", "dsh.json"),
    "cursor": (".cursor/", ".cursorrules"),
    "windsurf": (".windsurf/", ".windsurfrules"),
    "code": (".vscode/",),
}
HUELLAS_SUBDOMINIO = {
    "backend": [r"^(main|app|server|manage)\.py$", r"^src/.+\.py$",
                r"^routes?/", r"^api/", r"^(go|main)\.mod$", r"^Cargo\.toml$",
                r"^pom\.xml$", r"^build\.gradle$", r"^requirements.*\.txt$",
                r"^pyproject\.toml$"],
    "frontend": [r"^src/.*\.(tsx|jsx|vue|svelte)$", r"^package\.json$",
                 r"^vite\.config\.", r"^next\.config\.", r"^angular\.json$",
                 r"^(www|static|public)/"],
    "bd": [r"^migrations?/", r"^prisma/schema\.prisma$", r"^alembic/",
           r"^db/migrate", r"^sql/", r".*\.sql$"],
    "devops": [r"^Dockerfile", r"docker-compose", r"^\.github/workflows/",
               r"^Jenkinsfile$", r"^\.gitlab-ci\.yml$", r"^k8s/"],
}
CATEGORIAS_DEUDA = {
    "harness": "instrucciones de agente sin gobernanza (intento de harness)",
    "dependencia": "stack no declarado ante el core (R3)",
    "seguridad": "secrets/config sin custody",
    "estructura": "carpetas del dominio sin anclar al grafo",
    "documentacion": "documentos vivos sin versionar",
    "proceso": "procesos de éxito sin patrón registrado",
}


def _raiz_valida(raiz: str) -> bool:
    return bool(raiz) and os.path.isdir(raiz)


def _relativos(raiz: str) -> list:
    """Lista de rutas relativas del proyecto (tope 4000 archivos, sin .git)."""
    salida = []
    for dirpath, dirnames, filenames in os.walk(raiz):
        dirnames[:] = [d for d in dirnames
                       if d not in (".git", "node_modules", "__pycache__",
                                    ".venv", "venv", "venv_juez", "venv_absorcion")]
        for f in filenames:
            salida.append(os.path.relpath(os.path.join(dirpath, f), raiz))
            if len(salida) >= 4000:
                return salida
    return salida


def escanear_harness(raiz: str, relativos: list) -> list:
    """Detecta intento de harness: prompts/reglas que gobiernan al agente."""
    hallados = []
    for nombre, desc in HUELLAS_HARNESS.items():
        if nombre in relativos:
            hallados.append({"huella": nombre, "que": desc})
    # .github/AGENTS.md o AGENTS.md en subcarpetas de primer nivel
    for r in relativos:
        if os.path.basename(r) in ("AGENTS.md", "CLAUDE.md") and r != "AGENTS.md":
            hallados.append({"huella": r, "que": "instrucciones de agente anidadas"})
            break
    return hallados


def escanear_herramientas(raiz: str, relativos: list) -> dict:
    """Detecta MCP/plugins/tools/skills absorbibles + IDEs (ADR-1101:
    se DECLARAN como capacidades antes de absorber; nada por defecto)."""
    mcp, skills, plugins = [], [], []
    for nombre, desc in HUELLAS_MCP.items():
        if nombre in relativos:
            mcp.append({"fuente": nombre, "que": desc})
    for r in relativos:
        b = os.path.basename(r).lower()
        d = os.path.dirname(r).lower()
        if r.startswith("skills/") or d.startswith("skills/") \
                or d.startswith(".claude/skills") or d.startswith(".zcode/skills") \
                or d.endswith("agent-skills"):
            skills.append(r)
    if os.path.isdir(os.path.join(raiz, ".opencode")) or \
            "opencode.json" in relativos or ".opencode.json" in relativos:
        plugins.append({"fuente": "opencode", "que": "IDE opencode (agentes/config)"})
    if os.path.isdir(os.path.join(raiz, ".dsh")) or "dsh.json" in relativos:
        plugins.append({"fuente": "dsh", "que": "IDE dsh (terminal/config)"})
    if os.path.isdir(os.path.join(raiz, ".claude")):
        plugins.append({"fuente": "claude-code",
                        "que": "plugins/comandos .claude"})
    return {"mcp": mcp, "skills": skills[:30], "plugins": plugins}


def escanear_subdominios(raiz: str, relativos: list) -> list:
    """Subdominios por huella de archivos (backend/frontend/bd/devops)."""
    activos = {}
    for sub, patrones in HUELLAS_SUBDOMINIO.items():
        hits = [p for p in patrones for r in relativos if re.match(p, r)]
        if hits:
            activos[sub] = {"n_huellas": len(hits),
                            "ejemplo": next((r for r in relativos
                                             for p in [p for p in patrones]
                                             if re.match(p, r)), "")}
    return [{"subdominio": k, **v} for k, v in
            sorted(activos.items(), key=lambda kv: -kv[1]["n_huellas"])]


def deudas_semilla(harness: list, herramientas: dict, subdominios: list,
                   relativos: list) -> list:
    """Deudas de arranque (categorías cerradas): lo que el diagnóstico VE
    y el agente V3 trabajará en loop por tarea."""
    deudas = []
    for i, h in enumerate(harness, 1):
        deudas.append({
            "id": f"D-HARNESS-{i:02d}", "categoria": "harness",
            "hallazgo": f"{h['huella']}: {h['que']}",
            "motivo": "el harness NO gobierna al agente V3 (L4/L5): sus "
                      "instrucciones se registran como evidencia y el agente "
                      "opera con la ley del core (R1-R8)",
            "fecha": _hoy()})
    n_mcp = len(herramientas["mcp"])
    if n_mcp:
        deudas.append({
            "id": "D-MCP-01", "categoria": "dependencia",
            "hallazgo": f"{n_mcp} fuente(s) MCP detectadas",
            "motivo": "cada MCP se declara (capability_declare) y se prueba "
                      "en sandbox ANTES de absorber (ADR-1101, carril B)",
            "fecha": _hoy()})
    if herramientas["skills"]:
        deudas.append({
            "id": "D-SKILL-01", "categoria": "dependencia",
            "hallazgo": f"{len(herramientas['skills'])} skill(s) del entorno",
            "motivo": "declarar + cotejar contrato antes de uso; el core solo "
                      "accede por token monouso (ADR-1101)",
            "fecha": _hoy()})
    for i, s in enumerate(subdominios, 1):
        deudas.append({
            "id": f"D-SUB-{i:02d}", "categoria": "estructura",
            "hallazgo": f"subdominio {s['subdominio']} con {s['n_huellas']} "
                        f"huellas (ej. {s['ejemplo']})",
            "motivo": "anclar las piezas clave del subdominio al grafo "
                      "(domain_bindings) y declarar su semántica",
            "fecha": _hoy()})
    for r in relativos:
        if os.path.basename(r) in (".env", "secrets.json", "credentials.json") \
                and "example" not in r.lower():
            deudas.append({
                "id": "D-SEC-01", "categoria": "seguridad",
                "hallazgo": f"posible secreto sin custody: {r}",
                "motivo": "nunca se absorbe ni se copia al core; custodia del "
                          "adoptante (canal separado)",
                "fecha": _hoy()})
            break
    if not any(d["categoria"] == "documentacion" for d in deudas) and \
            not any(r.lower().startswith("readme") for r in relativos):
        deudas.append({
            "id": "D-DOC-01", "categoria": "documentacion",
            "hallazgo": "sin README/documento vivo en la raíz",
            "motivo": "toda pieza clave exige documento vivo versionado "
                      "(changelog por cambioset)",
            "fecha": _hoy()})
    deudas.append({
        "id": "D-PROC-01", "categoria": "proceso",
        "hallazgo": "procesos de mayor éxito aún sin patrón registrado",
        "motivo": "rellenar system_patterns con los procs de mayor éxito "
                  "(pattern_upsert con battery_proof)",
        "fecha": _hoy()})
    return deudas


def _hoy() -> str:
    import datetime
    return datetime.date.today().isoformat()


def atomizar(deudas: list) -> list:
    """Plan atomizado: cada deuda se parte en tareas de 1 paso ejecutable
    con el ciclo plan → ejecución → verificación → adaptación POR TAREA."""
    tareas = []
    seq = 0
    for d in deudas:
        pasos = {
            "harness": ["registrar el harness como evidencia (lectura, no "
                        "ley)", "verificar que ninguna instrucción toca el "
                        "core (R1-R5)"],
            "dependencia": ["declarar la capacidad (capability_declare con "
                            "contrato)", "probar en sandbox de sesión",
                            "naturalizar con decisión accepted"],
            "estructura": ["inventariar piezas clave del subdominio",
                           "anclar al grafo (domain_bindings)"],
            "seguridad": ["declarar exclusión de ruta (secrets jamás "
                          "absorbidos)", "verificar permisos del canal"],
            "documentacion": ["redactar el documento vivo",
                             "versionar con changeset"],
            "proceso": ["elegir el proc de mayor éxito",
                        "medir (battery_proof)", "sembrar pattern_upsert"],
        }.get(d["categoria"], ["trabajar la deuda"])
        for j, paso in enumerate(pasos, 1):
            seq += 1
            tareas.append({
                "id": f"T-{seq:03d}", "deuda": d["id"],
                "categoria": d["categoria"], "fase": "diagnostico",
                "objetivo": f"{paso} — {d['hallazgo'][:80]}",
                "ciclo": ["plan", "ejecucion", "verificacion", "adaptacion"],
                "prioridad": 1 if d["categoria"] in ("seguridad", "harness")
                else 2})
    return tareas


def main():
    raiz = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not _raiz_valida(raiz):
        sys.exit("DIAGNOSTICO_SIN_PROYECTO: pasa la raíz del proyecto a "
                 "adoptar como argumento")
    relativos = _relativos(raiz)
    harness = escanear_harness(raiz, relativos)
    herramientas = escanear_herramientas(raiz, relativos)
    subdominios = escanear_subdominios(raiz, relativos)
    deudas = deudas_semilla(harness, herramientas, subdominios, relativos)
    tareas = atomizar(deudas)
    informe = {
        "raiz": os.path.basename(raiz),
        "ts": _hoy(),
        "harness_detectado": harness,
        "herramientas": herramientas,
        "subdominios": subdominios,
        "deudas": deudas,
        "plan_atomizado": tareas,
        "n_archivos": len(relativos),
    }
    destino = os.environ.get("TGD_DIAG_JSON") or \
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "02_Base_Datos", "diagnostico_ultimo.json")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(informe, f, ensure_ascii=False, indent=1)
    print("═" * 70)
    print("V3 · DIAGNÓSTICO AGNÓSTICO — %s (%d archivos escaneados)"
          % (informe["raiz"], informe["n_archivos"]))
    print("═" * 70)
    print("harness : %d intento(s) — %s" % (len(harness),
          ", ".join(h["huella"] for h in harness) or "ninguno"))
    print("mcp     : %d · skills: %d · plugins/IDEs: %s"
          % (len(herramientas["mcp"]), len(herramientas["skills"]),
             ", ".join(p["fuente"] for p in herramientas["plugins"]) or "—"))
    print("subdom. : %s" % (", ".join(s["subdominio"] for s in subdominios)
                            or "sin dominio claro"))
    print("deudas  : %d (%s)" % (len(deudas),
          ", ".join(sorted({d["categoria"] for d in deudas}))))
    print("tareas  : %d atomizadas — ciclo plan→ejecución→verificación→"
          "adaptación POR TAREA" % len(tareas))
    print("salida  : %s" % destino)
    sys.exit(0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_scanner_contexto.py — F22-Q-T12 FASE 2 (dictamen c.1): scanner de
# herramientas del entorno por SONDA REAL, no catálogo asumido. Registra SOLO
# lo que una sonda confirma (CLI --help, os.listdir, sqlite3 ro, configs/env/
# procesos MCP); una sonda que falla → la herramienta NO entra al registro
# (fail-closed documental). Vive FUERA del core (06_Herramientas_Auditor/,
# Opción B): el motor queda byte-idéntico (huella medida al cierre).
# Dictamen (F22QT12F2_PARTE_0.md §2): registro por sonda · MCP=0 se declara
# como medición · el registro es regenerable y determinista (sin timestamps
# en el JSON: dos escaneos del mismo entorno producen el mismo registro).
# argparse obligatorio (lección CAL): sin argumentos no hace nada.
import argparse
import glob
import json
import os
import re
import sqlite3
import subprocess
import sys

RAIZ_DEFECTO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REGISTRO_DEFECTO = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "registro_herramientas.json")
# F22-Q-V8.2 (ADR-068 · H1): sonda portable — env → __file__ → home.
SKILLS_DEFECTO = (os.environ.get("TGD_SKILLS_RAIZ")
                 or os.path.abspath(os.path.join(
                     os.path.dirname(__file__), "..", "..", "..",
                     "skills")))
SKILLS_DEFECTO = SKILLS_DEFECTO if os.path.isdir(SKILLS_DEFECTO) \
    else os.path.expanduser("~/skills")
ZAI = "z-ai"

_RUTAS_MCP = [
    os.path.expanduser("~/.cursor/mcp.json"),
    os.path.expanduser("~/.claude.json"),
    os.path.expanduser("~/.claude/mcp.json"),
    os.path.expanduser("~/.config/claude/mcp.json"),
]


def _sonda_zai():
    """Sonda CLI z-ai: parse de la ayuda real. Falla → ()."""
    try:
        p = subprocess.run([ZAI, "--help"], capture_output=True, text=True, timeout=60)
        if p.returncode != 0:
            return []
        cmds = re.findall(r"^\s+([a-z][a-z0-9-]+)\b",
                          (p.stdout + p.stderr), re.M)
        permitidos = {"chat", "vision", "tts", "asr", "image", "image-edit",
                      "image-search", "video", "async-result", "function",
                      "generate"}
        return sorted(set(c for c in cmds if c in permitidos))
    except (OSError, subprocess.SubprocessError):
        return []


def _sonda_skills(dir_skills):
    """Sonda skills: SKILL.md presente. Directorio ausente → ()."""
    if not os.path.isdir(dir_skills):
        return []
    out = []
    for s in sorted(os.listdir(dir_skills)):
        if os.path.isfile(os.path.join(dir_skills, s, "SKILL.md")):
            out.append(s)
    return out


def _sonda_db(raiz):
    """Sonda DB del taller: SELECT 1 en modo lectura. Falla → False."""
    db = os.path.join(raiz, "02_Base_Datos", "tgd_core.db")
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        ok = con.execute("SELECT 1").fetchone() == (1,)
        gsh = None
        if ok:
            gsh = con.execute(
                "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
            ).fetchone()
            gsh = gsh[0][:16] if gsh else None
        con.close()
        return ok, gsh
    except sqlite3.Error:
        return False, None


def _sonda_mcp():
    """Sonda MCP: configs estándar + env + procesos. Cero = medición, no error."""
    configs = [p for p in _RUTAS_MCP if os.path.isfile(p)]
    # F22-Q-V8.2 (H1): sondas MCP relativas al cwd y al home — nunca la
    # ruta absoluta de la máquina donde la IA desarrolló (mismo patrón H1).
    extra = [p for p in (os.path.join(os.getcwd(), ".mcp.json"),
                         os.path.join(os.getcwd(), ".cursor", "mcp.json"))
             if os.path.isfile(p)]
    env = [k for k in os.environ if re.search(r"(?i)mcp|model\.context", k)]
    procs = []
    if sys.platform != "win32":
        try:
            ps = subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=30)
            procs = [l for l in (ps.stdout or "").splitlines()
                     if re.search(r"(?i)\bmcp\b", l) and "grep" not in l]
        except (OSError, subprocess.SubprocessError):
            procs = []
    return configs + extra, env, procs


def escanear(raiz, dir_skills, destino):
    entradas = []
    # MCP (medición declarada, aunque sea cero)
    cfgs, envs, procs = _sonda_mcp()
    for c in cfgs:
        entradas.append({"id": f"mcp-config:{os.path.basename(c)}", "tipo": "mcp-config",
                         "verificado_por": f"sonda: config presente ({c})"})
    for k in envs:
        entradas.append({"id": f"mcp-env:{k}", "tipo": "mcp-env",
                         "verificado_por": "sonda: variable de entorno presente"})
    for _ in procs:
        entradas.append({"id": "mcp-proceso:vivo", "tipo": "mcp-proceso",
                         "verificado_por": "sonda: proceso MCP vivo (ps aux)"})
    # CLI z-ai
    for c in _sonda_zai():
        entradas.append({"id": f"cli:z-ai:{c}", "tipo": "cli",
                         "verificado_por": "sonda: z-ai --help (exit 0, subcomando en ayuda)"})
    # skills
    for s in _sonda_skills(dir_skills):
        entradas.append({"id": f"skill:{s}", "tipo": "skill",
                         "verificado_por": "sonda: SKILL.md presente"})
    # DB del taller (ro)
    ok_db, gsh = _sonda_db(raiz)
    if ok_db:
        entradas.append({"id": "db:tgd_core.db:ro", "tipo": "db",
                         "verificado_por": f"sonda: sqlite3 mode=ro SELECT 1 (GSH {gsh}…)"})
    # orden determinista: por id — dos escaneos del mismo entorno = mismo registro
    entradas.sort(key=lambda e: e["id"])
    registro = {
        "version": 1,
        "escaner": "tgd_scanner_contexto.py",
        "dictamen": "F22QT12F2_PARTE_0.md §2 c.1 (registro por sonda real)",
        "raiz_taller": os.path.abspath(raiz),
        "n_entradas": len(entradas),
        "mcp_detectados": len(cfgs) + len(envs) + len(procs),
        "entradas": entradas,
    }
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(registro, f, ensure_ascii=False, indent=1)
    return registro


def main():
    ap = argparse.ArgumentParser(
        description="Scanner de herramientas del entorno por sonda real "
                    "(F22-Q-T12 FASE 2). Registra SOLO lo verificado; sin "
                    "argumentos no hace nada.")
    ap.add_argument("--escanear", action="store_true",
                    help="sondea el entorno y escribe registro_herramientas.json")
    ap.add_argument("--mostrar", action="store_true",
                    help="muestra el registro actual sin re-escanear")
    ap.add_argument("--raiz", default=RAIZ_DEFECTO,
                    help="raíz del taller para la sonda DB (default: el que aloja esta herramienta)")
    ap.add_argument("--skills", default=SKILLS_DEFECTO,
                    help="directorio de skills a sondear")
    ap.add_argument("--registro", default=REGISTRO_DEFECTO,
                    help="ruta del registro JSON")
    args = ap.parse_args()
    if not (args.escanear or args.mostrar):
        ap.print_help()
        return 0
    if args.escanear:
        reg = escanear(args.raiz, args.skills, args.registro)
        print(f"REGISTRO: {reg['n_entradas']} entradas verificadas · "
              f"MCP detectados: {reg['mcp_detectados']} · escrito: {args.registro}")
        for e in reg["entradas"]:
            print(f"  {e['id']:42s} [{e['tipo']}]")
        return 0
    if not os.path.isfile(args.registro):
        print(f"!! registro ausente: {args.registro} — corra primero --escanear")
        return 1
    reg = json.load(open(args.registro, encoding="utf-8"))
    print(f"REGISTRO: {reg['n_entradas']} entradas · MCP detectados: {reg['mcp_detectados']}")
    for e in reg["entradas"]:
        print(f"  {e['id']:42s} [{e['tipo']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())

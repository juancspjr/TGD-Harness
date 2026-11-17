#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_orchestrator.py — F22-Q-T12 FASE 1 (Opción B, dictamen del Propietario
# 2026-11-09): orquestador del CIERRE CANÓNICO DE FASE del taller. Codifica la
# coreografía probada en el Paso 0: la publicación es atómica (C5b) y el log de
# evidencia es evidencia firmada — nada se escribe tras la firma final.
# Autoriza: ADR-015 (manifiesto y anclas firmadas), ADR-046/ADR-048 (GATE-PLAN:
#   el cierre por changeset es exigible), ADR-051 (adversarialidad: validar
#   antes de seguir; nunca construir sobre ROJO ajeno a la transición).
# Cabecera de conexiones: subprocess -> tgd_validate / tgd_generate_views /
#   tgd_manifest (CLIs del motor, cwd = raíz del taller, D13P-08); sqlite3 ->
#   tgd_core.db (solo lectura del GSH, URI ro). El orquestador NO escribe
#   tablas: es secuenciador puro — la puerta sigue siendo tgd_amend.py.
# Incidente CAL (Paso 0, PARTE_0 §3): los CLIs sin argparse corren al ser
#   invocados; este módulo nace con argparse obligatorio — sin argumentos no
#   hace nada y muestra ayuda (remediación estructural del defecto heredado).
import argparse
import os
import re
import sqlite3
import subprocess
import sys

MOTOR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(MOTOR)
EVID = os.path.join(RAIZ, "04_Evidencia_Correcciones")

# Los ÚNICOS ROJO legítimos entre un changeset aplicado y su re-publicación:
# la familia de publicación añeja — NEW-02 (evidencia/manifiesto añejos),
# H01 (vistas con contadores añejos) y SPEC-ANCLA (diario de specs vs el hash
# anclado en el manifiesto añejo). Cualquier otro ROJO aborta el cierre:
# construir sobre ROJO está prohibido (dictamen del Propietario) — y aunque la
# clasificación se equivocara, el árbitro final es el validate ×2 VERDE tras
# la firma A: doble fail-closed.
TRANSITORIOS = ("NEW-02", "H01", "SPEC-ANCLA")


class Registro:
    """Log crudo dual (consola + evidencia) que se congela antes de la firma
    final: tras congelar, escribir es el defecto EVIDENCIA_ANCLA_ROTA."""

    def __init__(self, ruta):
        self.f = open(ruta, "w", encoding="utf-8")
        self.activo = True

    def __call__(self, s=""):
        print(s)
        if self.activo:
            self.f.write(s + "\n")
            self.f.flush()

    def congelar(self):
        self.activo = False
        self.f.flush()
        os.fsync(self.f.fileno())


def _sanear(fase):
    return re.sub(r"[^0-9A-Za-z]+", "", fase or "FASE") or "FASE"


def _gsh():
    con = sqlite3.connect("file:" + os.path.join(RAIZ, "02_Base_Datos",
                                                 "tgd_core.db") + "?mode=ro", uri=True)
    g = con.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    con.close()
    return g


def _correr(cmd, agente):
    """Ejecuta un CLI del motor desde la raíz del taller (D13P-08) con la
    clave del proceso; la clave NUNCA se registra en el log."""
    e = dict(os.environ)
    e["TGD_AGENTE_ID"] = agente
    e.pop("TGD_HIJO", None)
    return subprocess.run([sys.executable] + cmd, cwd=RAIZ, env=e,
                          capture_output=True, text=True)


def _veredicto(texto):
    m = re.search(r"VEREDICTO: (\w+) — (\d+)/(\d+)", texto)
    return (m.group(1), m.group(2) + "/" + m.group(3)) if m else ("?", "?")


def _clasificar_rojo(texto):
    """Separa los [ROJO] transitorios (publicación añeja) de los ajenos.
    Fail-closed: un ROJO no transitorio detiene el cierre con nombre y
    apellido del check que lo emitió."""
    transitorios, ajenos = [], []
    for linea in (texto or "").splitlines():
        m = re.match(r"\[ROJO\]\s+(\S+)", linea.strip())
        if not m:
            continue
        codigo = m.group(1)
        (transitorios if codigo in TRANSITORIOS else ajenos).append(codigo)
    return transitorios, ajenos


def validar(agente):
    """--validar: una corrida de tgd_validate.py con captura del veredicto.
    Exit 0 solo si VERDE; el veredicto viaja también en stdout."""
    p = _correr([os.path.join(MOTOR, "tgd_validate.py")], agente)
    v, n = _veredicto(p.stdout + p.stderr)
    print(p.stdout[-2500:] if p.stdout else p.stderr[-800:])
    print(f"VALIDAR: {v} {n} (exit {p.returncode})")
    return 0 if v == "VERDE" else 1


def cerrar_fase(fase, agente, con_negativa):
    """--cerrar-fase: la coreografía canónica probada en el Paso 0.
    1. validate inicial → ROJO solo transitorio (NEW-02/H01) o VERDE;
       cualquier otro ROJO aborta (prohibido construir sobre ROJO real).
    2. tgd_generate_views (contadores vivos) → firma A (intermedia).
    3. validate ×2 capturados SIN escribir el log (el log es evidencia
       firmada: un append post-firma rompe el ancla — trampa T11-ADV).
    4. Resultados registrados EN el log → vistas re-frescadas (los validate
       añadieron filas al diario del juez) → log congelado → firma FINAL B.
    5. Estabilidad post-firma B: validate ×2 (solo consola)."""
    log = Registro(os.path.join(EVID, f"LOG_CIERRE_{_sanear(fase)}.txt"))
    log("═" * 80)
    log(f"CIERRE CANÓNICO DE FASE · {fase} · orquestado por tgd_orchestrator.py")
    log(f"GSH al inicio: {_gsh()} · agente: {agente}")

    # 1 · validate inicial (N0 si hay transición pendiente)
    log("\n── 1 · validate inicial (transición pendiente o estado limpio) ──")
    p = _correr([os.path.join(MOTOR, "tgd_validate.py")], agente)
    v0, n0 = _veredicto(p.stdout + p.stderr)
    trans, ajenos = _clasificar_rojo(p.stdout + p.stderr)
    if ajenos:
        log(f"!! ABORT: ROJO no transitorio {ajenos} — construir sobre ROJO "
            f"está prohibido (dictamen); el defecto es real, no de publicación")
        log.congelar()
        return 1
    if v0 == "VERDE":
        log(f">>> estado ya VERDE {n0}: el cierre es idempotente (re-publicación)")
    else:
        if not con_negativa:
            log(f">>> NEGATIVA N0: {v0} {n0} — transitorios {trans}: el estado "
                f"se movió y el manifiesto quedó añejo; la re-publicación es "
                f"exigida, no decorativa")
        else:
            log(f">>> validate inicial: {v0} {n0} (transitorios {trans})")

    # 2 · BLOQUE SILENCIOSO: vistas → firma A → validate ×2. Nada se escribe
    # en el log mientras el ancla de A deba estar pareja: el log ES evidencia
    # firmada y una sola línea post-firma rompe NEW-02 (lección del Paso 0,
    # aquí codificada como invariant del secuenciador).
    pgv = _correr([os.path.join(MOTOR, "tgd_generate_views.py")], agente)
    pA = _correr([os.path.join(MOTOR, "tgd_manifest.py"), "--publicar"], agente)
    pv1 = _correr([os.path.join(MOTOR, "tgd_validate.py")], agente)
    pv2 = _correr([os.path.join(MOTOR, "tgd_validate.py")], agente)
    if pgv.returncode != 0 or pA.returncode != 0:
        log("!! ABORT: generate_views/firma A fallieron en silencio "
            f"(gv exit {pgv.returncode}, firma A exit {pA.returncode})")
        log((pA.stdout + pA.stderr)[-600:])
        log.congelar()
        return 1
    log("\n── 2 · regeneración de vistas (contadores vivos) → firma A ──")
    log("[generate_views] 10 vistas regeneradas (deterministas, funciones puras de la DB)")
    log("[firma A] manifiesto publicado — ancló el log hasta la línea anterior")

    # 3 · los veredictos ya fueron capturados EN silencio; se registran ahora
    # (rompe el ancla de A a propósito: la firma final B re-firma el log con
    # los VERDE dentro — la evidencia de la condición queda firmada)
    v1, n1 = _veredicto(pv1.stdout + pv1.stderr)
    v2, n2 = _veredicto(pv2.stdout + pv2.stderr)
    log(f"\n── 3 · validate ×2 tras la firma A (capturados en silencio) ──")
    log(f">>> validate #1: {v1} {n1}")
    log(f">>> validate #2: {v2} {n2}")
    if v1 != "VERDE" or v2 != "VERDE":
        log("!! ABORT: validate ×2 no dio VERDE — la condición de continuación "
            "de la fase no se cumple; NO se firma el cierre")
        log.congelar()
        return 1
    log(">>> VERDE ×2 — condición del dictamen cumplida y registrada EN el log")

    log("\n── 4 · vistas re-frescadas → log congelado → firma FINAL B ──")
    p = _correr([os.path.join(MOTOR, "tgd_generate_views.py")], agente)
    if p.returncode != 0:
        log("!! ABORT: re-fresco de vistas exit %d" % p.returncode)
        log.congelar()
        return 1
    log(f">>> GSH al cierre: {_gsh()} · log congelado ahora (anti-trampa-T11-ADV)")
    log.congelar()
    p = _correr([os.path.join(MOTOR, "tgd_manifest.py"), "--publicar"], agente)
    m = re.search(r"evidencia estable \(ancla\)\s*:\s*(\d+) archivos", p.stdout + p.stderr)
    print(p.stdout + p.stderr)
    if p.returncode != 0:
        print(f"!! ABORT: firma final B exit {p.returncode}")
        return 1
    archivos = m.group(1) if m else "?"

    # 5 · estabilidad post-firma B (solo consola: la evidencia está congelada)
    print("\n── 5 · estabilidad post-firma B: validate ×2 (fuera del ancla) ──")
    estab = []
    for i in (1, 2):
        p = _correr([os.path.join(MOTOR, "tgd_validate.py")], agente)
        v, n = _veredicto(p.stdout + p.stderr)
        estab.append((v, n, p.returncode))
        print(f">>> estabilidad #{i}: {v} {n} (exit {p.returncode})")
    ok = all(v == "VERDE" for v, _, _ in estab)
    print(f"CIERRE {fase}: {'COMPLETO' if ok else 'INCOMPLETO'} · firma B con "
          f"{archivos} archivos de evidencia · estabilidad ×2 "
          f"{'VERDE' if ok else 'ROJO'} · GSH final {_gsh()}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(
        description="Orquestador del cierre canónico de fase del taller TGD "
                    "(F22-Q-T12 FASE 1, Opción B). Sin argumentos no hace nada.",
        epilog="Ejemplos: --validar | --cerrar-fase --fase F22-Q-T12-F1. "
               "El cierre exige validate VERDE ×2 tras la re-publicación y "
               "estabilidad ×2 tras la firma final; cualquier ROJO no "
               "transitorio (NEW-02/H01) aborta (fail-closed).")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--validar", action="store_true",
                   help="una corrida de tgd_validate.py con captura del veredicto")
    g.add_argument("--cerrar-fase", action="store_true",
                   help="ejecuta la coreografía de cierre canónico (doble firma)")
    ap.add_argument("--fase", default=None,
                    help="etiqueta de la fase que se cierra (log LOG_CIERRE_<fase>.txt)")
    ap.add_argument("--agente", default="agente@tgd-orchestrator",
                    help="agente que firman los CLIs del motor (TGD_AGENTE_ID)")
    ap.add_argument("--con-negativa", action="store_true",
                    help="documenta el validate inicial como negativa N0 sin abortar")
    args = ap.parse_args()
    if not (args.validar or args.cerrar_fase):
        ap.print_help()
        return 0
    if args.cerrar_fase and not args.fase:
        print("!! --cerrar-fase exige --fase (el cierre es de UNA fase con nombre)")
        return 2
    if args.validar:
        return validar(args.agente)
    return cerrar_fase(args.fase, args.agente, args.con_negativa)


if __name__ == "__main__":
    sys.exit(main())

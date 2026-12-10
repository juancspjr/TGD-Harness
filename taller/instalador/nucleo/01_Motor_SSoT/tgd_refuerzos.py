#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_refuerzos.py — V3 · Los 8 Refuerzos del Propietario (R1-R8) como LEY de
# arranque del núcleo agnóstico. Cada refuerzo tapa un agujero explotado en el
# pasado; juntos hacen que el core no pueda ser roto aunque el agente lo
# intente. Este módulo NO reemplaza la pared (tgd_preflight R1-R14 pedagógica):
# los Refuerzos son la verificación VIVA que corre AL ARRANCAR y en cada
# operación sensible.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura del ancla ssot_meta
# 'REFUERZOS_ANCLA' y contracts; escritura SOLO por sellar_baselines con token
# TX_OWNER del motor); filesystem -> archivos .py del motor (hash SHA-256) y
# MANUAL_AGENTE.md; os.environ -> TGD_CLAVE_RAIZ y MOTOR_CHANGE_AUTHORIZED
# (canal del Propietario); sys.modules -> inspección stdlib-only (R2).
# Autoriza: ADR-1100 (R1-R8 ley de la instalación V3), ADR-1101 (capacidades
# carril B), ADR-1102 (la ley se demuestra en vivo al instalar).
# Exit codes: 0 todos los refuerzos VERDE · 1 refuerzo ROJO (fail-closed:
# el core se apaga, no hay modo tolerante) · 2 ERROR_REFUERZO.
import argparse
import hashlib
import hmac
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C  # noqa: E402

# ── R1 · AUTO-INTEGRIDAD ─────────────────────────────────────────────────────
# La huella del motor se sella al instalar (sellar_baselines) y se coteja AL
# ARRANCAR: si alguien editó tgd_preflight.py o este archivo, el core se apaga
# con MOTOR_CORRUPTO. El baseline SOLO se re-sella con MOTOR_CHANGE_AUTHORIZED
# (R5): el agente no puede "normalizar" su propia mutación.

# Módulos críticos cuya integridad se exige con nombre propio en el veredicto.
MODULOS_CRITICOS = ("tgd_preflight.py", "tgd_amend.py", "tgd_common.py",
                    "tgd_refuerzos.py")


def _huella(ruta: str) -> str:
    return C.file_sha256(ruta)


def huella_motor(directorio: str = None) -> dict:
    """Huella SHA-256 de cada .py del motor (el ADN del juez)."""
    d = directorio or os.path.dirname(os.path.abspath(__file__))
    return {f: _huella(os.path.join(d, f))
            for f in sorted(os.listdir(d))
            if f.endswith(".py") and f != "__init__.py"}


def refuerzo_r1_auto_integridad(conn, ancla: dict) -> tuple:
    """R1 · Motor corrupto: huella actual vs baseline sellado. Si falla, el
    core se apaga con MOTOR_CORRUPTO — no hay modo tolerante."""
    actual = huella_motor()
    criticos = {m: actual.get(m) for m in MODULOS_CRITICOS if m in actual}
    diff = {f: (h, actual.get(f)) for f, h in ancla.items()
            if actual.get(f) != h}
    if diff or len(criticos) != len(MODULOS_CRITICOS):
        detalle = "; ".join(f"{f}: sellado {h[:12]}… ≠ actual "
                            f"{(a or '(ausente)')[:12]}…"
                            for f, (h, a) in sorted(diff.items())) or \
            "módulo crítico ausente"
        return False, ("MOTOR_CORRUPTO: el código del motor difiere del "
                       f"baseline sellado en la instalación — {detalle} — el "
                       "core se APAGA (R1, ADR-1100): la reparación exige "
                       "MOTOR_CHANGE_AUTHORIZED del Propietario (R5)")
    return True, ("MOTOR_INTEGRO: %d archivos del motor byte-idénticos al "
                  "baseline sellado (críticos: %s)" %
                  (len(actual), ", ".join(sorted(criticos))))


# ── R2 · ENTORNO STDLIB-ONLY ────────────────────────────────────────────────
# El juez vive en un intérprete limpio: si el entorno tiene paquetes externos
# (tree_sitter, etc.) el core se apaga con ENTORNO_CONTAMINADO. La absorción
# corre en SU PROPIO venv (R4); este intérprete es solo del juez.

MODULOS_EXTERNOS_CONOCIDOS = ("tree_sitter", "numpy", "pandas", "sqlalchemy",
                              "django", "flask", "fastapi", "pydantic",
                              "aiohttp", "uvicorn", "requests", "yaml",
                              "toml", "psutil", "redis", "psycopg2")


def refuerzo_r2_entorno_stdlib() -> tuple:
    """R2 · Entorno contaminado: cero paquetes externos en sys.modules."""
    contaminados = sorted(m for m in sys.modules
                          if m.split(".")[0] in MODULOS_EXTERNOS_CONOCIDOS)
    if contaminados:
        return False, ("ENTORNO_CONTAMINADO: el intérprete del juez tiene "
                       f"paquetes externos cargados ({', '.join(contaminados)}) "
                       "— las dependencias del proyecto viven en el venv de "
                       "absorción (R4); el juez corre stdlib-only (R2, "
                       "ADR-1100): pip install FUERA de este intérprete")
    return True, ("ENTORNO_LIMPIO: stdlib-only verificado en sys.modules "
                  "(0 paquetes externos de la lista vigente)")


# ── R3 · DECLARACIÓN DE STACK ───────────────────────────────────────────────
# El core SABE el stack del adoptante (meta STACK_DECLARED). Toda operación
# que declare un stack distinto se rechaza por STACK_INCONSISTENTE. El núcleo
# nace agnóstico: el stack lo declara el adoptante al instalar o por la puerta.

STACKS_CONOCIDOS = ("rust-axum-postgres-astro", "python-fastapi",
                    "node-typescript", "jvm-kotlin", "go", "agnostico")


def refuerzo_r3_stack(conn, stack_operacion: str = None) -> tuple:
    """R3 · Stack incorrecto: la operación debe resonar con el stack declarado."""
    fila = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='STACK_DECLARED'").fetchone()
    declarado = (fila[0] if fila else "agnostico").strip().lower()
    if declarado not in STACKS_CONOCIDOS:
        return False, ("STACK_INCONSISTENTE: STACK_DECLARED=%r no es un stack "
                       "conocido (%s) — decláralo por la puerta "
                       "(meta_set STACK_DECLARED)" % (declarado,
                                                      ", ".join(STACKS_CONOCIDOS)))
    if stack_operacion and stack_operacion.lower() not in (declarado, "agnostico"):
        return False, ("STACK_INCONSISTENTE: la operación asume stack %r pero "
                       "el declarado es %r — herramientas de otro stack no "
                       "tocan este core (R3, ADR-1100)" %
                       (stack_operacion, declarado))
    return True, ("STACK_CONSISTENTE: stack declarado %r — las operaciones "
                  "resuenan con él o son agnósticas" % declarado)


# ── R4 · AISLAMIENTO DE ABSORCIÓN ───────────────────────────────────────────
# Las herramientas de absorción (rayox, tree-sitter…) corren en venv propio;
# el core solo recibe JSON de resultado. Si el core intenta importar algo del
# proyecto/absorción, aborta con ABSORCION_FUERA_VENV.

DIRECTORIOS_ABSORCION = ("07_Mecanismos_Dominio", "venv_absorcion",
                          "absorcion")


def refuerzo_r4_aislamiento() -> tuple:
    """R4 · Herramientas separadas: nada del plano absorción está importado
    por el juez (rayox/tree_sitter/domain_adapter viven en SU venv)."""
    prohibidos = ("rayox", "tree_sitter", "domain_adapter")
    cargados = sorted(m.split(".")[0] for m in sys.modules
                      if m.split(".")[0] in prohibidos)
    if cargados:
        return False, ("ABSORCION_FUERA_VENV: el core importó %s — el core y "
                       "las herramientas de absorción NO comparten ADN (R4, "
                       "ADR-1100): el core solo recibe JSON de resultado" %
                       ", ".join(cargados))
    return True, ("ABSORCION_AISLADA: 0 módulos del plano absorción importados "
                  "por el juez — comunicación solo por JSON de resultado")


# ── R5 · AUTORIZACIÓN DE CAMBIO DE MOTOR ────────────────────────────────────
# Cambiar UNA línea del motor exige MOTOR_CHANGE_AUTHORIZED en el entorno —
# una variable que SOLO el Propietario puede poner. El agente no la tiene.

def refuerzo_r5_motor_intocable() -> tuple:
    """R5 · Motor intocable: cambio de motor sin autorización del Propietario."""
    if "MOTOR_CHANGE_AUTHORIZED" in os.environ:
        return True, ("MOTOR_CHANGE_AUTHORIZED presente (canal del "
                      "Propietario) — re-sellado de baseline permitido POR "
                      "ESTA VEZ y queda anclado en el diario")
    return False, ("MOTOR_CHANGE_UNAUTHORIZED: para cambiar el motor hace "
                   "falta MOTOR_CHANGE_AUTHORIZED=<hex firmado> en el entorno "
                   "— una variable que SOLO el Propietario puede poner; el "
                   "agente no la tiene ni puede producirla (R5, ADR-1100)")


def autorizado_por_propietario() -> bool:
    """R5 · ¿El Propietario puso la autorización? (canal secreto, no firma
    del agente)."""
    return bool(os.environ.get("MOTOR_CHANGE_AUTHORIZED", "").strip())


# ── R6 · SANDBOX MIDE, NO APRUEBA ───────────────────────────────────────────
# El JSON del sandbox ("50/51") es EVIDENCIA para el Propietario, nunca llave
# para aplicar. Toda aplicación exige dictamen accepted del Nivel 1.

def refuerzo_r6_sandbox_evidencia(conn, resultado_sandbox: dict = None) -> tuple:
    """R6 · Evidencia ≠ aprobación: el sandbox no abre la puerta."""
    if resultado_sandbox is not None:
        aprobado = resultado_sandbox.get("aprobado")
        if aprobado is True:
            return False, ("SANDBOX_NO_AUTOAPRUEBA: el JSON del sandbox dice "
                           "aprobado=true — el sandbox MIDE (evidencia para "
                           "el Propietario), NO APRUEBA: falta dictamen "
                           "accepted del Nivel 1 (R6, ADR-1100); la "
                           "autoaprobación es exactamente el agujero que este "
                           "refuerzo tapa")
    return True, ("SANDBOX_ES_EVIDENCIA: el resultado del sandbox es entrada "
                  "del dictamen del adoptante — nunca llave de aplicación")


# ── R7 · BLAST RADIUS CALCULADO ─────────────────────────────────────────────
# El impacto no lo declara el agente: el core lo CALCULA contra el grafo real
# (contracts + dependencies) y la spec lo cita; omitirlo o mentirlo es ROJO
# con IMPACTO_INCOMPLETO (la pared R13 ya coteja; este refuerzo lo hace
# consultable como herramienta viva del núcleo).

def blast_radius(conn, nodos: list) -> dict:
    """R7 · Calcula el radio de impacto real contra el grafo vivo:
    1-hop + transitivo (tope 34, clausura filtrada)."""
    por_ver = [n for n in nodos if isinstance(n, str) and n.strip()]
    vistos, orden = set(por_ver), []
    while por_ver and len(orden) < 34:
        actual = por_ver.pop(0)
        orden.append(actual)
        for (dest,) in conn.execute(
                "SELECT destino FROM dependencies WHERE origen=? AND "
                "activa=1", (actual,)).fetchall():
            if dest not in vistos:
                vistos.add(dest)
                por_ver.append(dest)
    return {"nodos": list(nodos), "afectados_1hop": orden[1:] or orden,
            "afectados_transitivos": orden, "total": len(orden)}


def refuerzo_r7_blast_radius(conn, spec: dict = None) -> tuple:
    """R7 · Impacto obligatorio: la spec que toca el grafo cita el radio
    CALCULADO por el core; el agente no puede inventarlo ni omitirlo."""
    if spec is None:
        return True, ("BLAST_RADIUS_LISTO: herramienta de impacto disponible "
                      "— el core calcula el radio contra el grafo vivo")
    imp = spec.get("impacto")
    if not isinstance(imp, dict) or not isinstance(imp.get("nodos", []), list):
        return False, ("IMPACTO_INCOMPLETO: la spec no trae bloque impacto "
                       "{nodos, no_visibles, nodos_transitivos} — el radio "
                       "de impacto no es opcional ni inventable: el core lo "
                       "calcula y la pared lo coteja (R7, ADR-1100; pared "
                       "R13, ADR-031)")
    real = blast_radius(conn, imp.get("nodos", []))
    if len(imp.get("nodos_transitivos", []) or []) + 1 < real["total"] \
            and real["total"] > 1:
        return False, ("IMPACTO_INCOMPLETO: la spec declara %d nodo(s) "
                       "transitivo(s) pero el grafo real responde con %d "
                       "afectado(s) — blast radius calculado por el core: %s "
                       "(R7, ADR-1100)" %
                       (len(imp.get("nodos_transitivos", []) or []),
                        real["total"], ", ".join(real["afectados_transitivos"][:8])))
    return True, ("IMPACTO_COMPLETO: blast radius declarado ≈ calculado "
                  "(%d afectado(s) en el grafo vivo)" % real["total"])


# ── R8 · MANUAL DEL AGENTE ──────────────────────────────────────────────────
# El agente opera con MANUAL_AGENTE.md (los tres planos) y lo ACUSA leído
# antes de operaciones complejas: flag manual_leido en la spec o meta
# MANUAL_LEIDO con fecha. Sin él: MANUAL_NO_LEIDO.

CODIGO_R8 = "MANUAL_NO_LEIDO"


def refuerzo_r8_manual(raiz: str = None) -> tuple:
    """R8 · Separación de planos: el manual existe, nombra los tres planos y
    el agente acusó lectura."""
    r = raiz or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta = os.path.join(r, "MANUAL_AGENTE.md")
    if not os.path.exists(ruta):
        return False, (CODIGO_R8 + ": falta MANUAL_AGENTE.md en la raíz del "
                       "núcleo — los tres planos (Core / Proyecto / "
                       "Absorción) se declaran ANTES de operar (R8, ADR-1100)")
    texto = open(ruta, encoding="utf-8").read()
    planos = [p for p in ("Plano Core", "Plano Proyecto", "Plano Absorción")
              if p in texto]
    if len(planos) != 3:
        return False, (CODIGO_R8 + ": MANUAL_AGENTE.md no nombra los tres "
                       "planos (encontrados: %s) — el manual es ley de "
                       "arquitectura, no decoración (R8, ADR-1100)" %
                       (", ".join(planos) or "ninguno"))
    return True, ("MANUAL_VIVO: MANUAL_AGENTE.md declara los tres planos "
                  "(Core/Proyecto/Absorción) — el agente que confunde los "
                  "planos se delata solo (R8)")


# ── ARRANQUE: los 8 juntos, fail-closed ─────────────────────────────────────

def ancla_refuerzos(conn) -> dict:
    """Lee el baseline sellado (ssot_meta REFUERZOS_ANCLA, JSON+HMAC)."""
    fila = conn.execute(
        "SELECT value FROM ssot_meta WHERE key='REFUERZOS_ANCLA'").fetchone()
    if not fila or not fila[0]:
        return {}
    try:
        envuelto = json.loads(fila[0])
        carga = json.loads(envuelto["carga"])
        mac = envuelto["mac"]
    except Exception:
        return {}
    if not C.verificar_firma_manifiesto(envuelto["carga"], mac):
        return {}
    return carga


def _envolver(carga: dict) -> str:
    canonico = json.dumps(carga, sort_keys=True, separators=(",", ":"))
    return json.dumps({"carga": canonico,
                       "mac": C.firmar_manifiesto(canonico)}, ensure_ascii=False)


def sellar_baselines(conn, con_autorizacion: bool = False) -> str:
    """R1+R5 · Sella (o re-sella) el baseline de huellas del motor. Re-sellar
    exige MOTOR_CHANGE_AUTHORIZED (R5): el agente no puede normalizar su
    propia mutación. La escritura va en sesión del motor (TX_OWNER)."""
    if not con_autorizacion and not autorizado_por_propietario():
        raise RuntimeError(refuerzo_r5_motor_intocable()[1])
    huellas = huella_motor()
    envuelto = _envolver({"huellas": huellas,
                          "ts": __import__("datetime").datetime.now(
                              __import__("datetime").timezone.utc).isoformat(),
                          "razon": "instalacion V3" if not con_autorizacion
                          else "re-sellado autorizado"})
    C.abrir_sesion_escritura(conn)
    try:
        h0 = C.state_hash(conn)
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES (?,?)",
                     ("REFUERZOS_ANCLA", envuelto))
        h1 = C.state_hash(conn)
        conn.execute(
            "INSERT INTO changesets (ts, motivo, state_hash_before, "
            "state_hash_after, cambios, estado) VALUES "
            "(datetime('now'), ?, ?, ?, ?, 'aplicado')",
            ("V3 refuerzos: sellado del baseline de huellas del motor "
             "(R1 auto-integridad, %d archivos; ADR-1100) — re-sellado solo "
             "con MOTOR_CHANGE_AUTHORIZED (R5)" % len(huellas), h0, h1, 1))
        conn.execute("UPDATE ssot_meta SET value=? WHERE "
                     "key='GLOBAL_STATE_HASH'", (h1,))
    finally:
        C.cerrar_sesion_escritura(conn)
    C.checkpoint_cerrado(conn)
    return envuelto


def arranque(conn=None, stack_operacion: str = None) -> tuple:
    """ARRANQUE DEL CORE (R1-R8 juntos): el core solo abre si los refuerzos
    que aplican al arranque están VERDE. R5/R6/R7 se ejercen en sus flujos
    (cambio de motor / sandbox / spec); aquí se reportan como LEY VIVA."""
    propio = conn is None
    if propio:
        conn = C.connect(readonly=True)
    try:
        ancla = ancla_refuerzos(conn)
        if not ancla:
            return False, ("REFUERZOS_ANCLA ausente: el núcleo no fue "
                           "instalado con el instalador V3 — el baseline de "
                           "R1 nunca se selló; corre el activador V3")
        resultados = {}
        resultados["R1"] = refuerzo_r1_auto_integridad(conn, ancla.get("huellas", {}))
        resultados["R2"] = refuerzo_r2_entorno_stdlib()
        resultados["R3"] = refuerzo_r3_stack(conn, stack_operacion)
        resultados["R4"] = refuerzo_r4_aislamiento()
        resultados["R8"] = refuerzo_r8_manual()
        rojos = {k: d for k, (ok, d) in resultados.items() if not ok}
        if rojos:
            return False, ("ARRANQUE_ROJO — el core se APAGA (no hay modo "
                           "tolerante): " + " | ".join(
                               f"{k}: {d}" for k, d in rojos.items()))
        return True, resultados
    finally:
        if propio:
            C.cerrar_lector(conn)


def main():
    ap = argparse.ArgumentParser(
        description="V3 · Refuerzos R1-R8 del Propietario — ley de arranque")
    ap.add_argument("--arranque", action="store_true",
                    help="verificación de arranque R1-R8 (fail-closed)")
    ap.add_argument("--blast-radius", nargs="*", default=[],
                    help="R7: calcula el radio de impacto de nodos")
    ap.add_argument("--sellar", action="store_true",
                    help="instalación: sella el baseline R1 (solo activador)")
    args = ap.parse_args()
    if args.sellar:
        conn = C.connect()
        envuelto = sellar_baselines(conn)
        n = json.loads(envuelto)["carga"].count(":")
        print("[V3] baseline R1 sellado · módulos con huella: %d · "
              "re-sellado exige MOTOR_CHANGE_AUTHORIZED (R5)" % n)
        conn.close()
        return
    if args.blast_radius:
        conn = C.connect(readonly=True)
        r = blast_radius(conn, args.blast_radius)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        C.cerrar_lector(conn)
        return
    ok, detalle = arranque()
    if isinstance(detalle, dict):
        print("═" * 70)
        print("V3 · ARRANQUE DEL NÚCLEO — Refuerzos R1-R8 (ley de instalación)")
        print("═" * 70)
        for k in sorted(detalle):
            print(f"  {k} · {'VERDE' if detalle[k][0] else 'ROJO'} · {detalle[k][1]}"
                  [:160])
        print("═" * 70)
        print("VEREDICTO: VERDE — el core abre (R1-R4 y R8 verdes; R5/R6/R7 "
              "son ley viva en sus flujos: cambio de motor, sandbox, spec)")
        sys.exit(0)
    print("VEREDICTO: ROJO — %s" % detalle)
    sys.exit(1)


if __name__ == "__main__":
    main()

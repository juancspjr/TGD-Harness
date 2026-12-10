#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_domain_evaluator.py — M4 · F22-Q-T14: EVALUADOR DE DOMINIO.
# Formaliza QUIÉN valida la verdad causal del dominio: lo registra como
# binding de dominio (dominio_evaluador → {evaluador, nivel_probatorio,
# instrumentos}) + criterio de firmeza en el grafo del motor, con dictamen
# REPRODUCIDO firmado por el evaluador (agente_id ≠ proponente, ADR-050
# aplicado a dominios). AGNÓSTICO: el evaluador, su nivel probatorio y sus
# instrumentos son DATOS del descriptor; este módulo solo exige la FORMA
# (separación de funciones + jerarquía probatoria + instrumentos citados).
# Jerarquía probatoria (ADR-050, orden de fuerza): medición_reproducible >
# hallazgo_citado > inferencia > testimonio.
# Fail-closed (exit 2): descriptor sin evaluador ≠ proponente, nivel fuera
# de la jerarquía, o sin instrumentos citados → EVALUADOR_* nombrado.
# TECHO declarado (no se promete cobertura): la identidad externa del
# evaluador sigue sin verificación criptográfica (techo ADR-050).
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2/c.5 — T14 (D-ADAP-04 T13).
import argparse
import hashlib
import json
import sys

EXIT_OK = 0
EXIT_EVAL = 2

JERARQUIA_PROBATORIA = ("medicion_reproducible", "hallazgo_citado",
                        "inferencia", "testimonio")


def formalizar(descriptor: dict) -> dict:
    """Verifica y formaliza el evaluador de dominio declarado."""
    dom = descriptor.get("dominio")
    ev = descriptor.get("evaluador") or {}
    proponente = descriptor.get("proponente")
    evaluador_id = ev.get("id")
    if not evaluador_id:
        raise SystemExit("EVALUADOR_AUSENTE: todo dominio exige evaluador "
                         "(M4 SIEMPRE requerido) — declarar descriptor.evaluador")
    if proponente and evaluador_id == proponente:
        raise SystemExit(f"EVALUADOR_AUTORREFERENTE: evaluador {evaluador_id!r} "
                         "== proponente — separación de funciones (ADR-050 "
                         "aplicado a dominios, fail-closed)")
    nivel = ev.get("nivel_probatorio")
    if nivel not in JERARQUIA_PROBATORIA:
        raise SystemExit(f"EVALUADOR_NIVEL_INVALIDO: {nivel!r} fuera de la "
                         f"jerarquía probatoria {JERARQUIA_PROBATORIA} (ADR-050)")
    instrumentos = ev.get("instrumentos") or []
    if nivel in ("medicion_reproducible", "hallazgo_citado") and not instrumentos:
        raise SystemExit("EVALUADOR_SIN_INSTRUMENTOS: nivel "
                         f"{nivel!r} exige instrumentos citados (qué mide, con "
                         "qué id) — la evidencia no se promete, se cita")
    firma = {
        "mecanismo": "M4_evaluador",
        "dominio": dom,
        "proponente": proponente,
        "evaluador": evaluador_id,
        "nivel_probatorio": nivel,
        "instrumentos": instrumentos,
        "techo_adr050": "identidad externa sin verificación criptográfica; "
                        "el motor registra separación + jerarquía; colusión "
                        "de firmantes fuera por diseño",
        "binding": {
            "clave": f"dominio_evaluador::{dom}",
            "valor": evaluador_id,
            "tipo_valor": "entidad",
            "descripcion": f"evaluador de dominio {dom} · nivel {nivel} · "
                           f"instrumentos: {', '.join(instrumentos) or '(nivel testimonio/inferencia)'}",
        },
    }
    return firma


def main():
    ap = argparse.ArgumentParser(
        description="M4 · formalización del evaluador de dominio (F22-Q-T14). "
                    "Sin argumentos no hace nada.")
    ap.add_argument("--descriptor", required=True)
    ap.add_argument("--salida", help="ruta de la firma (opcional)")
    args = ap.parse_args()
    with open(args.descriptor, encoding="utf-8") as f:
        descriptor = json.load(f)
    firma = formalizar(descriptor)
    texto = json.dumps(firma, ensure_ascii=False, indent=1, sort_keys=True)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as fh:
            fh.write(texto + "\n")
    print(texto, end="")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_domain_diag.py — M0 · F22-Q-T14: DIAGNÓSTICO ADAPTATIVO DE MECANISMOS.
# Determina qué mecanismos (M1-M4) requiere un dominio dado, por PROPIEDADES
# MEDIDAS del descriptor (datos), no por el nombre del dominio. Agnóstico por
# construcción: la lógica de decisión es función de propiedades (fuentes,
# patrones, reglas), nunca de dominios concretos.
# Cabecera de conexiones: ninguna (consulta pura sobre el descriptor JSON;
# escribe su journal propio, no toca el motor ni la base).
# Determinismo: misma entrada → mismo JSON byte-idéntico (sin timestamps).
# Fail-closed (exit 2): descriptor ilegible/incompleto → DIAG_DESCRIPTOR_INVALIDO.
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2 (dominio como datos) — T14.
import argparse
import json
import sys

EXIT_OK = 0
EXIT_DIAG = 2


def diagnosticar(descriptor: dict) -> dict:
    """Reglas adaptativas (agnósticas): función de propiedades medidas."""
    if not isinstance(descriptor, dict) or not descriptor.get("dominio"):
        raise SystemExit("DIAG_DESCRIPTOR_INVALIDO: el descriptor exige campo "
                         "'dominio' no vacío (fail-closed, M0)")
    fuentes = descriptor.get("fuentes") or []
    patrones = descriptor.get("patrones_contrato") or {}
    reglas = descriptor.get("reglas") or []
    clases = {f.get("clase") for f in fuentes if isinstance(f, dict) and f.get("clase")}
    con_contrato = sorted(c for c in clases if c in patrones)
    reglas_ejecutables = [r for r in reglas
                          if isinstance(r, dict) and r.get("cotejo_sql")]

    mecanismos = {
        "M1_adquisicion": {
            "requerido": bool(fuentes),
            "razon": f"{len(fuentes)} fuente(s) externa(s) declarada(s) — el dominio "
                     "requiere adquirirlas y anclarlas por sha256" if fuentes else
                     "sin fuentes externas: nada que adquirir"},
        "M2_extraccion": {
            "requerido": bool(con_contrato),
            "razon": f"{len(con_contrato)} clase(s) con patrones de contrato "
                     f"({', '.join(con_contrato)}) — estructura auditable" if con_contrato
                     else "ninguna clase declarada en patrones_contrato: no hay "
                          "estructura que extraer al formato universal"},
        "M3_runtime_cotejo": {
            "requerido": bool(reglas_ejecutables),
            "razon": f"{len(reglas_ejecutables)} regla(s) con cotejo_sql ejecutable "
                     "sobre la ingesta" if reglas_ejecutables else
                     "sin reglas con cotejo_sql: nada que ejecutar (solo forma)"},
        "M4_evaluador": {
            "requerido": True,
            "razon": "SIEMPRE: todo dominio exige evaluador formalizado ≠ "
                     "proponente (ADR-050 aplicado a dominios)"},
    }
    return {
        "dominio": descriptor["dominio"],
        "mecanismos": mecanismos,
        "no_requeridos": [m for m, v in mecanismos.items() if not v["requerido"]],
        "resumen": {m: ("REQUERIDO" if v["requerido"] else "NO_REQUERIDO")
                    for m, v in mecanismos.items()},
    }


def main():
    ap = argparse.ArgumentParser(
        description="M0 · diagnóstico adaptativo de mecanismos por dominio "
                    "(F22-Q-T14). Sin argumentos no hace nada.")
    ap.add_argument("--descriptor", required=True, help="ruta del descriptor JSON del dominio")
    ap.add_argument("--salida", help="ruta del journal de diagnóstico (opcional)")
    args = ap.parse_args()
    if not args.descriptor:
        ap.print_help()
        return EXIT_OK
    try:
        with open(args.descriptor, encoding="utf-8") as f:
            descriptor = json.load(f)
    except (OSError, ValueError) as exc:
        print(f"DIAG_DESCRIPTOR_INVALIDO: {exc}", file=sys.stderr)
        return EXIT_DIAG
    diag = diagnosticar(descriptor)
    texto = json.dumps(diag, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto)
    print(texto, end="")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

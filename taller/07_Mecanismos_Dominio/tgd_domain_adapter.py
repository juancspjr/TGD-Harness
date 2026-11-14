#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_domain_adapter.py — M1 · F22-Q-T14: ADQUISICIÓN DE DOMINIO.
# Adquiere fuentes externas declaradas en el descriptor (archivos locales,
# CSV, JSON, texto; clase 'http' declarada PERO sin red por diseño sandbox —
# se registra como hallazgo NO_VERIFICADO si no existe el archivo) y las
# registra como hallazgos de auditoría con salida_hash (sha256), el idioma
# que GATE-PLAN y la fase 13 exigen. Agnóstico: la fuente es DATO del
# descriptor; este módulo no conoce ningún dominio.
# Cabecera de conexiones: filesystem -> fuentes del descriptor (lectura);
# sqlite3 -> tgd_core.db (diario audit_findings vía tgd_audit, sesión del
# motor — NO crea changesets: diarios puros, medido en T14 probe).
# Determinismo: el journal es función pura de (descriptor, contenidos) — sin
# timestamps, sin aleatoriedad; misma fuente → mismo sha256 → mismo journal.
# Fail-closed (exit 2): fuente ausente/ilegible → hallazgo NO_VERIFICADO +
# código DOMAIN_SOURCE_UNAVAILABLE; jamás estado parcial silencioso.
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2/c.5 — T14.
import argparse
import csv
import hashlib
import io
import json
import os
import sys

EXIT_OK = 0
EXIT_FUENTE = 2


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _leer_fuente(f: dict) -> tuple:
    """Lee UNA fuente declarada. Devuelve (ok, contenido_bytes, detalle)."""
    clase = (f.get("clase") or "").lower()
    ruta = f.get("ruta")
    if clase in ("archivo", "csv", "json", "markdown", "texto"):
        if not ruta or not os.path.isfile(ruta):
            return False, None, f"ruta inexistente: {ruta!r}"
        with open(ruta, "rb") as fh:
            return True, fh.read(), f"archivo {clase} leído ({os.path.getsize(ruta)} B)"
    if clase == "http":
        # Sin red por diseño (sandbox): la fuente se declara para el registro
        # documental; su adquisición real queda NO_VERIFICADA (fail-closed
        # honesto: no se finge una descarga que no ocurrió).
        return False, None, ("clase http SIN adquisición real por diseño "
                            "(sin red en el perímetro); declarar archivo local "
                            "o registrar el hallazgo como NO_VERIFICADO")
    if clase == "inline":
        texto = f.get("contenido")
        if texto is None:
            return False, None, "fuente inline sin 'contenido'"
        return True, texto.encode("utf-8"), "fuente inline leída"
    return False, None, f"clase no soportada: {clase!r}"


def _resumen_estructurado(f: dict, contenido: bytes) -> dict:
    """Resumen DETERMINISTA y agnóstico del contenido, por clase de fuente."""
    clase = (f.get("clase") or "").lower()
    try:
        texto = contenido.decode("utf-8")
    except UnicodeDecodeError:
        return {"bytes": len(contenido)}
    if clase == "json":
        d = json.loads(texto)
        return {"tipo": type(d).__name__,
                "elementos": len(d) if isinstance(d, (list, dict)) else None}
    if clase == "csv":
        filas = list(csv.reader(io.StringIO(texto)))
        return {"filas": len(filas),
                "columnas": len(filas[0]) if filas else 0,
                "encabezado": filas[0] if filas else None}
    if clase in ("markdown", "texto", "archivo"):
        lineas = texto.splitlines()
        return {"lineas": len(lineas),
                "headings": sum(1 for l in lineas if l.startswith("#"))}
    return {"bytes": len(contenido)}


def adquirir(descriptor: dict, journal_ruta: str, registrar=None) -> dict:
    """Adquiere TODAS las fuentes del descriptor y escribe el journal.
    `registrar` = tgd_audit.registrar_hallazgo (se inyecta para no importar
    el motor aquí — el runner provee la función con la sesión YA abierta)."""
    fuentes = descriptor.get("fuentes") or []
    if not fuentes:
        raise SystemExit("DOMAIN_SOURCES_EMPTY: el descriptor declara 0 fuentes "
                         "y M1 fue requerido — nada que adquirir (fail-closed)")
    resultados = []
    abort = False
    for i, f in enumerate(fuentes, 1):
        ok, contenido, detalle = _leer_fuente(f)
        sha = sha256_bytes(contenido) if ok else None
        fila = {
            "fuente": f.get("ruta") or f.get("nombre") or f"inline#{i}",
            "clase": f.get("clase"),
            "ok": ok,
            "sha256": sha,
            "detalle": detalle,
        }
        if ok:
            fila["resumen"] = _resumen_estructurado(f, contenido)
        else:
            abort = True
        if registrar is not None:
            registrar(
                f"{descriptor['dominio']}-FUENTE-{i:02d}",
                "hallazgo",
                f"Adquisición · {descriptor['dominio']}: fuente {fila['fuente']}",
                f"sha256={sha or '(no adquirida)'} · {detalle}",
                f"tgd_domain_adapter --descriptor (fuente #{i})",
                sha or sha256_bytes(detalle.encode("utf-8")),
                "REPRODUCIDO" if ok else "NO_VERIFICADO")
        resultados.append(fila)
    journal = {
        "mecanismo": "M1_adquisicion",
        "dominio": descriptor["dominio"],
        "fuentes": resultados,
        "adquiridas": sum(1 for r in resultados if r["ok"]),
        "fallidas": sum(1 for r in resultados if not r["ok"]),
    }
    with open(journal_ruta, "w", encoding="utf-8") as fh:
        json.dump(journal, fh, ensure_ascii=False, indent=1, sort_keys=True)
    return journal


def main():
    ap = argparse.ArgumentParser(
        description="M1 · adquisición de fuentes de dominio (F22-Q-T14). "
                    "Sin argumentos no hace nada.")
    ap.add_argument("--descriptor", required=True)
    ap.add_argument("--journal", required=True)
    args = ap.parse_args()
    with open(args.descriptor, encoding="utf-8") as f:
        descriptor = json.load(f)
    journal = adquirir(descriptor, args.journal)
    print(json.dumps(journal, ensure_ascii=False, indent=1, sort_keys=True))
    return EXIT_FUENTE if journal["fallidas"] else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_domain_extractor.py — M2 · F22-Q-T14: EXTRACCIÓN DE CONTRATOS.
# Lee código o documentación del dominio y emite el FORMATO UNIVERSAL de
# fila de contracts (el que el motor YA entiende, INV-2 T13: el formato es
# universal, la extracción era Python-only). Clases soportadas: markdown,
# csv, json, texto — y 'python_ast' delegando al extractor del motor si
# hubiera código .py (punto de injerto declarado).
# AGNÓSTICO por construcción: los PATRONES por clase viven en el DESCRIPTOR
# (datos), no en este código; el extractor solo aplica patrones declarados y
# computa métricas estructurales (símbolos/conexiones/refs/límites/hash).
# Determinismo: misma fuente + mismos patrones → mismo contrato byte-idéntico.
# Fail-closed (exit 2): fuente no adquirida, clase sin patrones, o contrato
# que excede límites → EXTRACT_* nombrado; nunca un contrato a medias.
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2/c.5 — T14.
import argparse
import hashlib
import json
import os
import re
import sys

EXIT_OK = 0
EXIT_EXTRACT = 2

LIMITES = {"limite_tamano": 57344, "limite_exports": 34, "limite_fanout": 8}


def _agrupar(simbolos: set, conexiones: set, limite_sym: int,
             limite_con: int) -> list:
    """Partición determinista que respeta AMBOS límites del FORMATO:
    cada contrato declara <= limite_sym símbolos y <= limite_con conexiones.
    Estrategia: bloques alfabéticos de símbolos; si un bloque arrastra más
    conexiones de las permitidas, el excedente se recorta a las primeras
    limite_con (orden determinista) y las restantes van al bloque siguiente
    que las admita — nunca se viola el límite, nunca se pierde información
    de más de un contrato de distancia."""
    orden = sorted(simbolos)
    bloques = [orden[i:i + limite_sym]
               for i in range(0, len(orden), limite_sym)] or [[]]
    por_simbolo = {}
    for c in conexiones:
        por_simbolo.setdefault(c.split("→")[0], []).append(c)
    for k in por_simbolo:
        por_simbolo[k].sort()
    grupos = []
    pendientes = sorted(conexiones)
    for bloque in bloques:
        con_en_bloque = [c for c in pendientes if c.split("→")[0] in bloque]
        tomar = con_en_bloque[:limite_con]
        pendientes = [c for c in pendientes if c not in set(tomar)]
        grupos.append((bloque, tomar))
    # conexiones que quedaron fuera de todos los bloques (destino cruzado):
    # se agrupan en contratos adicionales puramente relacionales
    while pendientes:
        tomar = pendientes[:limite_con]
        pendientes = pendientes[limite_con:]
        grupos.append((sorted({s for c in tomar for s in c.split("→")}), tomar))
    return grupos


def _contrato_generico(nombre: str, clase: str, contenido: str,
                       patrones: dict) -> list:
    """Emite el FORMATO UNIVERSAL de contracts para una fuente no-Python.
    símbolos = identificadores únicos que casan los patrones declarados;
    conexiones = referencias ENTRE símbolos del propio documento (co-presencia
    en la misma línea); refs_nivel1 = patrones de referencia declarados.
    Si los símbolos/conexiones exceden los límites del FORMATO se emiten
    VARIOS contratos (partición determinista, sufijo #n) — nunca se viola
    un límite del formato universal."""
    simbolos = set()
    for nombre_patron, patron in (patrones.get("simbolos") or {}).items():
        simbolos |= set(re.findall(patron, contenido))
    conexiones = set()
    lineas_con = []
    for linea in contenido.splitlines():
        presentes = sorted(s for s in simbolos if re.search(
            r"(?<![A-Za-z0-9_])" + re.escape(s) + r"(?![A-Za-z0-9_])", linea))
        if len(presentes) >= 2:
            lineas_con.append(linea.strip()[:120])
            for i in range(len(presentes)):
                for j in range(i + 1, len(presentes)):
                    conexiones.add(f"{presentes[i]}→{presentes[j]}")
    refs = set()
    for patron in patrones.get("refs") or []:
        refs |= set(re.findall(patron, contenido))
    tamano = len(contenido.encode("utf-8"))
    hash_codigo = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
    grupos = _agrupar(simbolos, conexiones, LIMITES["limite_exports"],
                      LIMITES["limite_fanout"])
    contratos = []
    for n, (grupo, con_g) in enumerate(grupos, 1):
        sufijo = f"#{n}" if len(grupos) > 1 else ""
        contratos.append({
            "ruta_archivo": f"{nombre}{sufijo}",
            "clase": clase,
            "limite_tamano": LIMITES["limite_tamano"],
            "limite_exports": LIMITES["limite_exports"],
            "limite_fanout": LIMITES["limite_fanout"],
            "simbolos": "\n".join(sorted(grupo)),
            "conexiones": "\n".join(sorted(con_g)),
            "lineas_co-presencia": lineas_con[:20],
            "refs_nivel1": " ".join(sorted(refs)),
            "version": 1,
            "hash_codigo": hash_codigo,
            "generador": f"domain_extractor:{clase}",
            "n_simbolos": len(grupo),
            "n_conexiones": len(con_g),
            "tamano": tamano,
        })
    return contratos


def extraer(descriptor: dict, journal_adquisicion: dict,
            contratos_ruta: str) -> dict:
    """Extrae contratos de TODAS las fuentes adquiridas del descriptor."""
    patrones = descriptor.get("patrones_contrato") or {}
    fuentes_ok = {r["fuente"]: r for r in journal_adquisicion.get("fuentes", [])
                  if r.get("ok") and r.get("sha256")}
    if not fuentes_ok:
        raise SystemExit("EXTRACT_SOURCES_EMPTY: 0 fuentes adquiridas — nada "
                         "que extraer (fail-closed, M2)")
    contratos = []
    for f in descriptor.get("fuentes") or []:
        nombre = f.get("ruta") or f.get("nombre")
        clase = (f.get("clase") or "").lower()
        if nombre not in fuentes_ok:
            continue  # la negativa ya quedó registrada por M1 (NO_VERIFICADO)
        if clase not in patrones:
            raise SystemExit(
                f"EXTRACT_CLASE_SIN_PATRONES: clase {clase!r} sin patrones "
                f"declarados en el descriptor — declarar patrones_contrato."
                f"{clase} o quitar M2 del plan (fail-closed)")
        ruta = f.get("ruta")
        if clase == "inline":
            contenido = f["contenido"]
        else:
            if not ruta or not os.path.isfile(ruta):
                raise SystemExit(f"EXTRACT_SOURCE_MISSING: {ruta!r} desapareció "
                                 "entre adquisición y extracción (fail-closed)")
            with open(ruta, encoding="utf-8") as fh:
                contenido = fh.read()
        contrato_o_lista = _contrato_generico(nombre, clase, contenido,
                                              patrones[clase])
        for contrato in (contrato_o_lista if isinstance(contrato_o_lista, list)
                         else [contrato_o_lista]):
            # límites universales del FORMATO contracts (los mismos del motor)
            if contrato["tamano"] > contrato["limite_tamano"]:
                raise SystemExit(f"EXTRACT_FILE_TOO_LARGE: {nombre} "
                                 f"{contrato['tamano']}B > {contrato['limite_tamano']}B")
            if contrato["n_simbolos"] > contrato["limite_exports"]:
                raise SystemExit(f"EXTRACT_FILE_TOO_LARGE(exports): {nombre} "
                                 f"{contrato['n_simbolos']} > {contrato['limite_exports']}")
            if contrato["n_conexiones"] > contrato["limite_fanout"]:
                raise SystemExit(f"EXTRACT_FANOUT_EXCEEDED: {nombre} "
                                 f"{contrato['n_conexiones']} > {contrato['limite_fanout']}")
            # integridad con M1: el hash del contenido debe coincidir con el adquirido
            if contrato["hash_codigo"] != fuentes_ok[nombre]["sha256"]:
                raise SystemExit(f"EXTRACT_HASH_DRIFT: {nombre} cambió entre M1 y M2 "
                                 "(fail-closed: fuente inestable)")
            contratos.append(contrato)
    salida = {"mecanismo": "M2_extraccion", "dominio": descriptor["dominio"],
              "formato": "contracts (fila universal del motor, INV-2 T13)",
              "contratos": contratos}
    with open(contratos_ruta, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1, sort_keys=True)
    return salida


def main():
    ap = argparse.ArgumentParser(
        description="M2 · extracción de contratos al formato universal "
                    "(F22-Q-T14). Sin argumentos no hace nada.")
    ap.add_argument("--descriptor", required=True)
    ap.add_argument("--journal-adquisicion", required=True)
    ap.add_argument("--salida", required=True)
    args = ap.parse_args()
    with open(args.descriptor, encoding="utf-8") as f:
        descriptor = json.load(f)
    with open(args.journal_adquisicion, encoding="utf-8") as f:
        journal = json.load(f)
    out = extraer(descriptor, journal, args.salida)
    print(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

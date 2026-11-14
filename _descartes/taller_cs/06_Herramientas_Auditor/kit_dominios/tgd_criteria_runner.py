#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_criteria_runner.py — M3 · F22-Q-T14: RUNTIME DE COTEJO.
# Ejecuta las reglas declaradas en el descriptor (reglas[].cotejo_sql)
# contra una BASE DE DATOS EN MEMORIA llenada con la INGESTA adquirida por
# M1 (tablas declaradas en el descriptor: ingesta.tablas[].columnas), NO
# solo las valida por forma. Cada regla produce veredicto REPRODUCIDO /
# REFUTADO con evidencia (filas que la violan). AGNÓSTICO: reglas y tablas
# son DATOS del descriptor; el runner solo sabe ejecutar SQL parametrizado
# y reportar. Cero escritura al motor: es un evaluador de dominio externo.
# Determinismo: misma ingesta + mismas reglas → mismo veredicto/contador;
# SELECT ordenado para filas de evidencia estables.
# Fail-closed (exit 2): regla sin cotejo_sql, tabla sin datos, SQL inválido,
# o REFUTADO en regla 'bloqueante' → RUNTIME_* nombrado. Nunca VERDE mudo.
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2/c.5 — T14 (D-ADAP-03 T13).
import argparse
import csv
import io
import json
import os
import sqlite3
import sys

EXIT_OK = 0
EXIT_RUNTIME = 2

VEREDICTOS = ("REPRODUCIDO", "REFUTADO", "NO_VERIFICADO")


def _levantar_ingesta(descriptor: dict, journal_adquisicion: dict,
                      con: sqlite3.Connection) -> dict:
    """Crea las tablas de ingesta declaradas y las llena desde las fuentes
    adquiridas (CSV/inline). Devuelve {tabla: filas_cargadas}."""
    ingesta = descriptor.get("ingesta") or {}
    tablas = ingesta.get("tablas") or []
    if not tablas:
        raise SystemExit("RUNTIME_INGESTA_VACIA: el descriptor declara 0 tablas "
                         "de ingesta y M3 fue requerido (fail-closed)")
    fuentes_ok = {r["fuente"]: r for r in journal_adquisicion.get("fuentes", [])
                  if r.get("ok")}
    cargadas = {}
    for t in tablas:
        nombre, columnas, fuente = t["tabla"], t["columnas"], t.get("fuente")
        # tipos DECLARADOS por columna (data-driven): INTEGER/REAL/TEXT — sin
        # declaración todo es TEXT y los cotejos numéricos comparan como
        # texto ("9.2" > "30" sería cierto — bug medido en T14)
        tipos_decl = t.get("tipos") or ["TEXT"] * len(columnas)
        if len(tipos_decl) != len(columnas):
            raise SystemExit(f"RUNTIME_TIPOS_ARIDAD: {nombre}: {len(tipos_decl)} "
                             f"tipos para {len(columnas)} columnas (fail-closed)")
        tipos = ", ".join(f"{c} {tp}" for c, tp in zip(columnas, tipos_decl))
        con.execute(f"CREATE TABLE {nombre} ({tipos})")
        if fuente and fuente in fuentes_ok:
            f = next((x for x in descriptor.get("fuentes", [])
                      if (x.get("ruta") or x.get("nombre")) == fuente), None)
            clase = (f or {}).get("clase", "").lower()
            if clase == "inline":
                contenido = f["contenido"]
            elif clase == "csv" and os.path.isfile(f.get("ruta", "")):
                with open(f["ruta"], encoding="utf-8") as fh:
                    contenido = fh.read()
            else:
                raise SystemExit(f"RUNTIME_FUENTE_ILEGIBLE: tabla {nombre}: "
                                 f"fuente {fuente!r} no es CSV/inline adquirible "
                                 "(fail-closed)")
            filas = [r for r in csv.reader(io.StringIO(contenido)) if r]
            if not filas:
                raise SystemExit(f"RUNTIME_TABLA_VACIA: {nombre}: fuente sin filas")
            if len(filas[0]) != len(columnas):
                raise SystemExit(
                    f"RUNTIME_ARIDAD: {nombre}: la fuente tiene {len(filas[0])} "
                    f"columnas, el descriptor declara {len(columnas)} (fail-closed)")
            con.executemany(
                f"INSERT INTO {nombre} VALUES ({','.join('?' * len(columnas))})",
                filas[1:] if not ingesta.get("primera_fila_es_datos") else filas)
            cargadas[nombre] = con.execute(
                f"SELECT COUNT(*) FROM {nombre}").fetchone()[0]
        else:
            raise SystemExit(f"RUNTIME_FUENTE_NO_ADQUIRIDA: tabla {nombre}: "
                             f"fuente {fuente!r} no fue adquirida por M1 (fail-closed)")
    con.commit()
    return cargadas


def correr_cotejos(descriptor: dict, journal_adquisicion: dict,
                   veredictos_ruta: str) -> dict:
    """Ejecuta TODAS las reglas con cotejo_sql contra la ingesta en memoria."""
    reglas = [r for r in descriptor.get("reglas", []) if isinstance(r, dict)]
    ejecutables = [r for r in reglas if r.get("cotejo_sql")]
    if not ejecutables:
        raise SystemExit("RUNTIME_REGLAS_INVALIDAS: 0 reglas con cotejo_sql y M3 "
                         "fue requerido — declarar reglas[].cotejo_sql (fail-closed)")
    con = sqlite3.connect(":memory:")
    cargadas = _levantar_ingesta(descriptor, journal_adquisicion, con)
    resultados, refutadas_bloqueantes = [], []
    for r in ejecutables:
        codigo, regla_txt, severidad = (r["codigo"], r["regla"],
                                        r.get("severidad", "advertencia"))
        try:
            cur = con.execute(r["cotejo_sql"])
            violaciones = cur.fetchall()
        except sqlite3.Error as exc:
            raise SystemExit(f"RUNTIME_SQL_INVALIDO: regla {codigo}: {exc} "
                             "(fail-closed: cotejo malformado)")
        veredicto = "REPRODUCIDO" if not violaciones else "REFUTADO"
        fila = {
            "codigo": codigo,
            "regla": regla_txt,
            "severidad": severidad,
            "cotejo_sql": r["cotejo_sql"],
            "veredicto": veredicto,
            "violaciones": len(violaciones),
            "evidencia": [list(v) for v in violaciones[:10]],
        }
        if veredicto == "REFUTADO" and severidad == "bloqueante":
            refutadas_bloqueantes.append(codigo)
        resultados.append(fila)
    salida = {
        "mecanismo": "M3_runtime_cotejo",
        "dominio": descriptor["dominio"],
        "tablas_cargadas": cargadas,
        "reglas": resultados,
        "reproducidas": sum(1 for r in resultados if r["veredicto"] == "REPRODUCIDO"),
        "refutadas": sum(1 for r in resultados if r["veredicto"] == "REFUTADO"),
        "refutadas_bloqueantes": refutadas_bloqueantes,
    }
    with open(veredictos_ruta, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1, sort_keys=True)
    con.close()
    return salida


def main():
    ap = argparse.ArgumentParser(
        description="M3 · runtime de cotejo de reglas contra ingesta (F22-Q-T14). "
                    "Sin argumentos no hace nada.")
    ap.add_argument("--descriptor", required=True)
    ap.add_argument("--journal-adquisicion", required=True)
    ap.add_argument("--salida", required=True)
    args = ap.parse_args()
    with open(args.descriptor, encoding="utf-8") as f:
        descriptor = json.load(f)
    with open(args.journal_adquisicion, encoding="utf-8") as f:
        journal = json.load(f)
    out = correr_cotejos(descriptor, journal, args.salida)
    print(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True))
    return EXIT_RUNTIME if out["refutadas_bloqueantes"] else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

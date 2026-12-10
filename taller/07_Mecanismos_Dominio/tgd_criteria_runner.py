#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_criteria_runner.py — M3 · F22-Q-T14: RUNTIME DE COTEJO + EVAL3.
# Ejecuta las reglas declaradas en el descriptor (reglas[].cotejo_sql)
# contra una BASE DE DATOS EN MEMORIA llenada con la INGESTA adquirida por
# M1 (tablas declaradas en el descriptor: ingesta.tablas[].columnas), NO
# solo las valida por forma. AGNÓSTICO: reglas y tablas son DATOS del
# descriptor; el runner solo sabe ejecutar SQL parametrizado y reportar.
# EVAL3 (F22-Q-V46): ninguna regla se acredita con el solo lado positivo.
# Por cada regla se ejecutan TRES lados, todos declarados en el descriptor:
#   · positiva  — cotejo_sql == esperado y cobertura_sql >= universo_minimo;
#   · negativa  — las mutaciones declaradas producen >= esperado_min
#                 violaciones (ROJA observada) dentro de un SAVEPOINT;
#   · ausencia  — con las tablas de ingesta vaciadas el cotejo da 0
#                 violaciones y la cobertura 0: el criterio NO se acredita
#                 (anti-vacuidad). El savepoint se revierte siempre.
# Solo si los TRES lados pasan la regla queda EJECUTADO. Sin mutación ROJA
# observada no hay acreditación; una regla REFUTADA aborta el plan.
# Cero escritura al motor: es un evaluador de dominio externo.
# Determinismo: misma ingesta + mismas reglas → mismo veredicto/contador;
# SELECT ordenado para filas de evidencia estables.
# Fail-closed (exit 2): regla sin cotejo/cobertura/negativa, SQL inválido,
# mutación no DML, o EVAL3 REFUTADO → RUNTIME_* nombrado. Nunca VERDE mudo.
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2/c.5 — T14; ADR-EVAL3.
import argparse
import csv
import io
import json
import os
import re
import sqlite3
import sys

EXIT_OK = 0
EXIT_RUNTIME = 2

VEREDICTOS = ("REPRODUCIDO", "REFUTADO", "NO_VERIFICADO")
LADOS = ("positiva", "negativa", "ausencia")

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SOLO_LECTURA = re.compile(r"^\s*(SELECT|WITH)\b", re.I)
_SOLO_MUTACION = re.compile(r"^\s*(INSERT|UPDATE|DELETE|REPLACE)\b", re.I)
_PROHIBIDO_LECTURA = re.compile(
    r"\b(ATTACH|DETACH|PRAGMA|CREATE|DROP|ALTER|INSERT|UPDATE|DELETE|REPLACE|"
    r"VACUUM|REINDEX|ANALYZE)\b", re.I)
_PROHIBIDO_MUTACION = re.compile(
    r"\b(ATTACH|DETACH|PRAGMA|CREATE|DROP|ALTER|VACUUM|REINDEX|ANALYZE)\b", re.I)


def _ident(nombre, contexto):
    if not isinstance(nombre, str) or not _IDENT.match(nombre):
        raise SystemExit(f"RUNTIME_IDENTIFICADOR_INVALIDO: {contexto}: {nombre!r} "
                         "(fail-closed: solo [A-Za-z_][A-Za-z0-9_]*)")
    return nombre


def _sql_lectura(sql, contexto):
    if not isinstance(sql, str) or not _SOLO_LECTURA.match(sql) or ";" in sql \
            or _PROHIBIDO_LECTURA.search(sql):
        raise SystemExit(f"RUNTIME_SQL_NO_LECTURA: {contexto}: el descriptor solo "
                         "declara SELECT/WITH de una sola sentencia (fail-closed)")
    return sql


def _sql_mutacion(sql, contexto):
    if not isinstance(sql, str) or not _SOLO_MUTACION.match(sql) or ";" in sql \
            or _PROHIBIDO_MUTACION.search(sql):
        raise SystemExit(f"RUNTIME_MUTACION_INVALIDA: {contexto}: la negativa solo "
                         "declara INSERT/UPDATE/DELETE/REPLACE de una sentencia "
                         "(fail-closed)")
    return sql


def _escalar(con, sql, contexto):
    """Ejecuta un SELECT que debe devolver 1 fila × 1 columna entera."""
    _sql_lectura(sql, contexto)
    try:
        filas = con.execute(sql).fetchall()
    except sqlite3.Error as exc:
        raise SystemExit(f"RUNTIME_SQL_INVALIDO: {contexto}: {exc} "
                         "(fail-closed: cotejo malformado)")
    if len(filas) != 1 or len(filas[0]) != 1:
        forma = f"{len(filas)} fila(s)"
        if filas:
            forma += f" × {len(filas[0])} columna(s)"
        raise SystemExit(f"RUNTIME_SQL_FORMA: {contexto}: se exige 1 fila × 1 "
                         f"columna entera y llegó {forma} (fail-closed)")
    valor = filas[0][0]
    if valor is None:
        return 0
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise SystemExit(f"RUNTIME_SQL_TIPO: {contexto}: valor {valor!r} no es "
                         "entero (fail-closed)")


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
        nombre = _ident(t.get("tabla"), "ingesta.tablas[].tabla")
        columnas = [_ident(c, f"ingesta.tablas[{nombre}].columnas") for c in t["columnas"]]
        fuente = t.get("fuente")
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


def _lado(con, sql, contexto):
    """Un lado de EVAL3: violaciones + universo, ambos escalares."""
    return {"violaciones": _escalar(con, sql, contexto)}


def _evaluar_regla(con, r, idx, tablas):
    """EVAL3 de UNA regla. Devuelve el bloque eval3 con los tres lados."""
    codigo = str(r.get("codigo") or "").strip()
    if not codigo:
        raise SystemExit("RUNTIME_REGLA_SIN_CODIGO: toda regla exige reglas[].codigo "
                         "(fail-closed)")
    cotejo = r.get("cotejo_sql")
    cobertura = r.get("cobertura_sql")
    negativa = r.get("negativa") if isinstance(r.get("negativa"), dict) else {}
    mutaciones = negativa.get("mutaciones") or []
    faltan = [k for k, v in (("cotejo_sql", cotejo),
                             ("cobertura_sql", cobertura),
                             ("negativa.mutaciones", mutaciones)) if not v]
    if faltan:
        raise SystemExit(f"RUNTIME_EVAL3_INCOMPLETO: regla {codigo}: falta "
                         f"{faltan} — sin los tres lados declarados no se acredita "
                         "(fail-closed)")
    try:
        esperado = int(r.get("esperado", 0))
        universo_min = int(r.get("universo_minimo", 1))
        esperado_min = int(negativa.get("esperado_min", 1))
    except (TypeError, ValueError):
        raise SystemExit(f"RUNTIME_EVAL3_NUMERICO: regla {codigo}: esperado/"
                         "universo_minimo/esperado_min deben ser enteros (fail-closed)")
    if esperado < 0 or universo_min < 1 or esperado_min < 1:
        raise SystemExit(f"RUNTIME_EVAL3_NUMERICO: regla {codigo}: se exige "
                         "esperado >= 0, universo_minimo >= 1 y esperado_min >= 1 "
                         "(sin universo no hay acreditación; fail-closed)")

    positiva = _lado(con, cotejo, f"{codigo}.positiva.cotejo_sql")
    positiva["universo"] = _escalar(con, cobertura, f"{codigo}.positiva.cobertura_sql")
    positiva["esperado"] = esperado
    positiva["universo_minimo"] = universo_min
    positiva["ok"] = (positiva["violaciones"] == esperado
                      and positiva["universo"] >= universo_min)

    # ── negativa: mutación declarada → ROJA observada → SIEMPRE rollback ──
    sp_neg = f"eval3_neg_{idx}"
    con.execute(f"SAVEPOINT {sp_neg}")
    try:
        for m in mutaciones:
            _sql_mutacion(m, f"{codigo}.negativa.mutaciones")
            try:
                con.execute(m)
            except sqlite3.Error as exc:
                raise SystemExit(f"RUNTIME_EVAL3_MUTACION: regla {codigo}: {exc} "
                                 "(fail-closed)")
        neg_sql = negativa.get("cotejo_sql") or cotejo
        negativa_res = _lado(con, neg_sql, f"{codigo}.negativa.cotejo_sql")
        negativa_res["universo"] = _escalar(
            con, cobertura, f"{codigo}.negativa.cobertura_sql")
    finally:
        con.execute(f"ROLLBACK TO {sp_neg}")
        con.execute(f"RELEASE {sp_neg}")
    negativa_res["mutaciones"] = list(mutaciones)
    negativa_res["esperado_min"] = esperado_min
    negativa_res["roja_observada"] = negativa_res["violaciones"] >= esperado_min
    negativa_res["ok"] = (negativa_res["roja_observada"]
                          and negativa_res["universo"] >= universo_min)

    # ── ausencia: sin universo la regla no puede acreditarse ──
    sp_aus = f"eval3_aus_{idx}"
    con.execute(f"SAVEPOINT {sp_aus}")
    try:
        for tabla in tablas:
            con.execute(f"DELETE FROM {tabla}")
        ausencia = _lado(con, cotejo, f"{codigo}.ausencia.cotejo_sql")
        ausencia["universo"] = _escalar(con, cobertura,
                                        f"{codigo}.ausencia.cobertura_sql")
    finally:
        con.execute(f"ROLLBACK TO {sp_aus}")
        con.execute(f"RELEASE {sp_aus}")
    ausencia["acreditable"] = (ausencia["violaciones"] == esperado
                               and ausencia["universo"] >= universo_min)
    ausencia["ok"] = (ausencia["universo"] == 0 and ausencia["violaciones"] == 0
                      and not ausencia["acreditable"])

    motivos = []
    if not positiva["ok"]:
        motivos.append(f"positiva: {positiva['violaciones']} != {esperado} o "
                       f"universo {positiva['universo']} < {universo_min}")
    if not negativa_res["ok"]:
        motivos.append(f"negativa: {negativa_res['violaciones']} < {esperado_min} "
                       "sin ROJA observada")
    if not ausencia["ok"]:
        motivos.append(f"ausencia: universo {ausencia['universo']} / "
                       f"violaciones {ausencia['violaciones']} — no es vacío "
                       "no-acreditable")
    veredicto = "EJECUTADO" if not motivos else "REFUTADO"
    return {"veredicto": veredicto, "motivos": motivos,
            "positiva": positiva, "negativa": negativa_res, "ausencia": ausencia}


def correr_cotejos(descriptor: dict, journal_adquisicion: dict,
                   veredictos_ruta: str) -> dict:
    """Ejecuta TODAS las reglas con EVAL3 contra la ingesta en memoria."""
    reglas = [r for r in descriptor.get("reglas", []) if isinstance(r, dict)]
    ejecutables = [r for r in reglas if r.get("cotejo_sql")]
    if not ejecutables:
        raise SystemExit("RUNTIME_REGLAS_INVALIDAS: 0 reglas con cotejo_sql y M3 "
                         "fue requerido — declarar reglas[].cotejo_sql (fail-closed)")
    con = sqlite3.connect(":memory:")
    cargadas = _levantar_ingesta(descriptor, journal_adquisicion, con)
    tablas = [t["tabla"] for t in descriptor.get("ingesta", {}).get("tablas", [])]
    resultados, refutadas_bloqueantes = [], []
    for idx, r in enumerate(ejecutables, 1):
        codigo, regla_txt, severidad = (str(r.get("codigo") or "").strip(),
                                        r.get("regla", ""),
                                        r.get("severidad", "advertencia"))
        eval3 = _evaluar_regla(con, r, idx, tablas)
        fila = {
            "codigo": codigo,
            "regla": regla_txt,
            "severidad": severidad,
            "cotejo_sql": r["cotejo_sql"],
            "veredicto": ("REPRODUCIDO" if eval3["positiva"]["ok"]
                          and eval3["positiva"]["violaciones"] == eval3["positiva"]["esperado"]
                          else "REFUTADO"),
            "violaciones": eval3["positiva"]["violaciones"],
            "evidencia": [],
            "eval3": eval3,
        }
        if fila["veredicto"] == "REFUTADO" and severidad == "bloqueante":
            refutadas_bloqueantes.append(codigo)
        resultados.append(fila)
    salida = {
        "mecanismo": "M3_runtime_cotejo_eval3",
        "dominio": descriptor["dominio"],
        "tablas_cargadas": cargadas,
        "reglas": resultados,
        "reproducidas": sum(1 for r in resultados if r["veredicto"] == "REPRODUCIDO"),
        "refutadas": sum(1 for r in resultados if r["veredicto"] == "REFUTADO"),
        "refutadas_bloqueantes": refutadas_bloqueantes,
        "eval3_ejecutados": sum(1 for r in resultados
                                if r["eval3"]["veredicto"] == "EJECUTADO"),
        "eval3_refutados": [r["codigo"] for r in resultados
                            if r["eval3"]["veredicto"] != "EJECUTADO"],
    }
    with open(veredictos_ruta, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1, sort_keys=True)
    con.close()
    return salida


def main():
    ap = argparse.ArgumentParser(
        description="M3 · runtime de cotejo EVAL3 contra ingesta (F22-Q-T14/V46). "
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
    return EXIT_RUNTIME if (out["refutadas_bloqueantes"]
                            or out["eval3_refutados"]) else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

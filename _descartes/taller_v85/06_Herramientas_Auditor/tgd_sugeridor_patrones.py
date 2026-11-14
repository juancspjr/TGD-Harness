#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_sugeridor_patrones.py — F22-Q-T12 FASE 2 (dictamen c.2/c.4): sugeridor
# DETERMINISTA por reglas + validador fail-closed contra el registro.
# Ciclo por reglas medido: 1.1 ms, 0 tokens (M3-a). La capa LLM queda
# difurada (dictamen c.3: 945 ms + 327/56 tokens por ciclo y referencia
# difusa medida en M3-b); si una fase futura la integra, DEBE pasar por este
# mismo validador — la condición c.4 es innegociable.
# Motor de sugerencia: patrones con semantic_rules (8/42 medidos, M2), cotejos
# SQL ejecutados en modo lectura contra la DB del taller; score = reglas cuyo
# cotejo devuelve verdad; desempate alfabético por patron_id. Determinista:
# mismas entradas → misma salida, sin timestamps ni aleatoriedad.
# Vive FUERA del core (06_Herramientas_Auditor/, Opción B).
# argparse obligatorio (lección CAL): sin argumentos no hace nada.
import argparse
import json
import os
import re
import sqlite3
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_DEFECTO = os.path.abspath(os.path.join(AQUI, ".."))
REGISTRO_DEFECTO = os.path.join(AQUI, "registro_herramientas.json")


def _cargar_registro(ruta):
    if not os.path.isfile(ruta):
        raise SystemExit("!! REGISTRO_AUSENTE: %s — corra tgd_scanner_contexto.py "
                         "--escanear primero (fail-closed: sin registro verificado "
                         "no hay sugerencia)" % ruta)
    return json.load(open(ruta, encoding="utf-8"))


def _patrones_con_reglas(db):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    filas = con.execute(
        "SELECT patron_id, categoria, tipo, confianza, semantic_rules "
        "FROM system_patterns WHERE semantic_rules IS NOT NULL "
        "AND length(COALESCE(semantic_rules,''))>4 ORDER BY patron_id").fetchall()
    out = []
    for pid, cat, tipo, conf, sr in filas:
        reglas = json.loads(sr) if isinstance(sr, str) else sr
        verificadas, fallidas = [], []
        for r_ in reglas:
            cot = str(r_.get("cotejo", ""))
            if cot.startswith("sql:"):
                try:
                    v = con.execute(cot[4:]).fetchone()
                    (verificadas if (v and v[0]) else fallidas).append(
                        {"regla": r_.get("regla", ""), "cotejo": cot[:60]})
                except sqlite3.Error:
                    fallidas.append({"regla": r_.get("regla", ""),
                                     "cotejo": cot[:60], "error_sql": True})
            else:
                verificadas.append({"regla": r_.get("regla", ""),
                                    "cotejo": cot[:60], "no_sql": True})
        out.append({"patron_id": pid, "categoria": cat, "tipo": tipo,
                    "confianza": conf, "reglas_verificadas": verificadas,
                    "reglas_fallidas": fallidas})
    con.close()
    return out


def _validar_herramientas(ids, registro):
    """Dictamen c.4: el validador contra registro es componente OBLIGATORIO.
    Una herramienta no registrada → HERRAMIENTA_NO_REGISTRADA y exit != 0."""
    conocidas = {e["id"] for e in registro.get("entradas", [])}
    desconocidas = [t for t in ids if t not in conocidas]
    if desconocidas:
        raise SystemExit("!! HERRAMIENTA_NO_REGISTRADA: %s — fail-closed: el "
                         "sugeridor solo puede citar ids del registro verificado "
                         "por sonda (%s)" % (desconocidas, registro.get("n_entradas")))
    return True


def sugerir(db, registro, contexto):
    patrones = _patrones_con_reglas(db)
    palabras = set(re.findall(r"[a-zá-úñ]{4,}", json.dumps(contexto, ensure_ascii=False).lower()))
    scored = []
    for p in patrones:
        score = len(p["reglas_verificadas"])
        texto = (p["patron_id"] + " " + " ".join(r["regla"] for r in
                  p["reglas_verificadas"] + p["reglas_fallidas"])).lower()
        score += sum(1 for w in palabras if w in texto)
        if score > 0 or p["reglas_verificadas"]:
            scored.append((score, p))
    scored.sort(key=lambda sp: (-sp[0], sp[1]["patron_id"]))
    elegido = scored[0][1] if scored else None
    propuesta = {
        "version": 1,
        "sugeridor": "tgd_sugeridor_patrones.py",
        "dictamen": "F22QT12F2_PARTE_0.md §2 c.2/c.4 (reglas deterministas + validador obligatorio)",
        "contexto": contexto,
        "registro_n_entradas": registro.get("n_entradas"),
        "patron_sugerido": elegido["patron_id"] if elegido else None,
        "categoria": elegido["categoria"] if elegido else None,
        "confianza_patron": elegido["confianza"] if elegido else None,
        "reglas_verificadas": elegido["reglas_verificadas"] if elegido else [],
        "reglas_fallidas": elegido["reglas_fallidas"] if elegido else [],
        "herramientas": ["db:tgd_core.db:ro"],
        "justificacion": ("patrón con reglas de cotejo SQL verificadas contra la "
                          "DB en modo lectura; herramientas = sustrato de "
                          "verificación (DB ro); toda otra herramienta debe venir "
                          "del registro por sonda y pasar el validador"),
        "alcance_declarado": ("sugerible: solo patrones con semantic_rules "
                              f"({len(patrones)} medidos); capa LLM difurada "
                              "por dictamen c.3"),
    }
    # c.4: el propio sugeridor se valida a sí mismo antes de imprimir
    _validar_herramientas(propuesta["herramientas"], registro)
    return propuesta


def main():
    ap = argparse.ArgumentParser(
        description="Sugeridor determinista de patrones con validador "
                    "fail-closed contra el registro (F22-Q-T12 FASE 2). "
                    "Sin argumentos no hace nada.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--sugerir", action="store_true",
                   help="sugiere un patrón según el contexto (--contexto JSON)")
    g.add_argument("--validar-propuesta", action="store_true",
                   help="valida una propuesta JSON contra el registro (negativa obligatoria)")
    ap.add_argument("--contexto", default="{}",
                    help="JSON del contexto de la fase (ej. '{\"fase\": \"F22-Q-T12-F2\", \"tipo\": \"cierre\"}')")
    ap.add_argument("--archivo", default=None,
                    help="propuesta JSON a validar (para --validar-propuesta)")
    ap.add_argument("--raiz", default=RAIZ_DEFECTO, help="raíz del taller")
    ap.add_argument("--registro", default=REGISTRO_DEFECTO, help="ruta del registro")
    args = ap.parse_args()
    if not (args.sugerir or args.validar_propuesta):
        ap.print_help()
        return 0
    registro = _cargar_registro(args.registro)
    db = os.path.join(args.raiz, "02_Base_Datos", "tgd_core.db")
    if args.sugerir:
        try:
            contexto = json.loads(args.contexto)
        except json.JSONDecodeError as e:
            print(f"!! CONTEXTO_ILEGIBLE: {e}")
            return 2
        propuesta = sugerir(db, registro, contexto)
        print(json.dumps(propuesta, ensure_ascii=False, indent=1))
        return 0
    # --validar-propuesta
    if not args.archivo or not os.path.isfile(args.archivo):
        print("!! --validar-propuesta exige --archivo <json> existente")
        return 2
    propuesta = json.load(open(args.archivo, encoding="utf-8"))
    _validar_herramientas(propuesta.get("herramientas", []), registro)
    print(f"PROPUESTA VALIDA: {len(propuesta.get('herramientas', []))} herramientas "
          f"registradas · patrón: {propuesta.get('patron_sugerido') or propuesta.get('patron')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

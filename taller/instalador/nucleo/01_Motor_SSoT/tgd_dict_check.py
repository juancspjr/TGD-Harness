#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_dict_check.py — Cotejo del diccionario de datos contra las etiquetas de las
# figuras y contra los átomos definidos (P6.1 Cotejo, solo lectura).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO LECTURA con PRAGMA
# query_only vía tgd_common.connect(readonly=True); jamás muta estado — H02).
# Autoriza: ADR-010 (el diccionario vive en el SSoT), TGD_03 §10 (reglas de integridad).
# Autoriza además: ADR-012 (cotejo a nivel de RUTA y fan-out de procesos, H04/H05/H12).
# Códigos que emite: DICT_FLOW_MISSING, DICT_DRIFT, DICT_ATOM_UNDEFINED,
#   STORE_WRITER_UNDECLARED, FIGURE_LABEL_DUPLICATE, FIGURE_ROUTE_MISSING,
#   PROCESS_FANOUT_EXCEEDED.
import json
import os
import re
import sqlite3
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C


def parse_composicion(comp: str):
    """Devuelve (componentes, literales) usados en una composición.

    La gramática (§6): 'x = y' califica un componente con un literal de dominio;
    '[ a · b ]' enumera literales del alfabeto cerrado; '+' concatena;
    '{x}' repite; '(x)' es opcional. Solo los identificadores son tokens.
    """
    comp = comp.replace("(", " ").replace(")", " ").replace("{", " ").replace("}", " ")
    comp = comp.replace("[", " ").replace("]", " ")
    trozos = [t.strip() for t in re.split(r"\+|·", comp) if t.strip()]
    componentes, literales = [], []
    for trozo in trozos:
        if "=" in trozo:
            izq, der = trozo.split("=", 1)
            componentes.append(izq.strip())
            for lit in der.split("·"):
                lit = lit.strip()
                if lit:
                    literales.append(lit)
        else:
            componentes.append(trozo)
    return componentes, literales


def _auditar():
    conn = C.connect(readonly=True)
    cur = conn.cursor()

    # H04/H05: el cotejo es a NIVEL DE RUTA (nivel, etiqueta, origen, destino),
    # no de pares únicos: duplicados y rutas sin dibujar se compensan numéricamente.
    etiquetas = cur.execute(
        "SELECT nivel, etiqueta, origen, destino FROM figure_labels "
        "WHERE estado = 'active' ORDER BY nivel, etiqueta").fetchall()
    entradas = cur.execute(
        "SELECT nivel, etiqueta, origen, destino FROM flows "
        "WHERE estado = 'active' ORDER BY nivel, etiqueta").fetchall()
    cl, cf = Counter(etiquetas), Counter(entradas)
    sin_entrada = sorted((cl - cf).elements())
    sin_etiqueta = sorted((cf - cl).elements())
    duplicadas = sorted(r for r, n in cl.items() if n > 1)

    print("=" * 78)
    print("TGD · tgd_dict_check.py — cotejo del diccionario contra figuras y átomos")
    print("=" * 78)
    print(f"figure_labels activas (rutas)          : {len(etiquetas)}")
    print(f"flows activos (rutas)                  : {len(entradas)}")
    print()

    # ── Chequeo 1: correspondencia a nivel de RUTA ──
    print("── Chequeo 1 · correspondencia figura ↔ diccionario a nivel de RUTA "
          "(DICT_FLOW_MISSING / DICT_DRIFT / FIGURE_LABEL_DUPLICATE / FIGURE_ROUTE_MISSING)")
    if len(etiquetas) == len(entradas) and not sin_entrada and not sin_etiqueta and not duplicadas:
        print(f"   VERDE: {len(etiquetas)} rutas = {len(entradas)} rutas, multiconjunto idéntico.")
    else:
        for (n, e, o, d) in duplicadas:
            print(f"   × [nivel {n}] \"{e}\" ({o} → {d}) dibujada {cl[(n, e, o, d)]} veces   ← FIGURE_LABEL_DUPLICATE")
        for (n, e, o, d) in sin_entrada:
            print(f"   - [nivel {n}] \"{e}\"  ({o} → {d})   ← ruta de figura SIN entrada: DICT_FLOW_MISSING")
        for (n, e, o, d) in sin_etiqueta:
            print(f"   + [nivel {n}] \"{e}\"   ({o} → {d})  ← ruta del diccionario SIN figura: DICT_DRIFT")
    print()

    # ── Chequeo 2: DICT_ATOM_UNDEFINED con ubicaciones exactas ──
    print("── Chequeo 2 · composiciones contra átomos §7 / registros §9 / alfabetos (DICT_ATOM_UNDEFINED)")
    atomos = {a for (a,) in cur.execute("SELECT id FROM elements WHERE estado = 'active'")}
    registros = {r for (r,) in cur.execute("SELECT DISTINCT registro FROM store_records")}
    literales_validos = {l for (l,) in cur.execute("SELECT literal FROM domain_literals")}
    validos = atomos | registros | literales_validos

    usos = {}  # token -> [(ubicacion)]
    flujos = cur.execute(
        "SELECT id, nivel, etiqueta, composicion FROM flows WHERE estado = 'active' ORDER BY id").fetchall()
    for fid, nivel, etiqueta, comp in flujos:
        comps, lits = parse_composicion(comp)
        for tok in comps:
            if tok and tok not in validos:
                usos.setdefault(tok, []).append(f"flujo #{fid} [nivel {nivel}] \"{etiqueta}\"")
        for lit in lits:
            if lit not in literales_validos:
                usos.setdefault(lit, []).append(f"literal en flujo #{fid} [nivel {nivel}] \"{etiqueta}\"")
    # registros de almacén: mismas reglas (los registros definen, sus campos son estructura;
    # un campo usado como componente suelto en un FLUJO es el que el diccionario exige definir)
    recs = cur.execute(
        "SELECT store_id, registro, composicion FROM store_records ORDER BY store_id, registro").fetchall()
    uso_reg = {}
    for sid, reg, comp in recs:
        comps, lits = parse_composicion(comp)
        for tok in comps:
            if tok and tok not in atomos and tok not in registros:
                uso_reg.setdefault(tok, []).append(f"registro {sid}.{reg}")

    colaterales = {t: u for t, u in usos.items() if t != "clave_caché"}
    if usos:
        print(f"   tokens usados en composiciones de FLUJOS sin definición: {len(usos)}")
        for tok in sorted(usos):
            marca = "  ← listado por la auditoría (F02)" if tok == "clave_caché" else "  ← colateral: la auditoría externa NO lo listó"
            print(f"   - {tok}{marca}")
            for ubi in usos[tok]:
                print(f"       usado en: {ubi}")
        if uso_reg:
            solo_internos = sorted(t for t in uso_reg if t not in usos)
            print("   (nota: campos estructurales internos de registros §9, exigibles solo si un "
                  "FLUJO los usa como componente — no contados como defecto: "
                  + ", ".join(solo_internos) + ")")
    else:
        print("   VERDE: todo token de toda composición activa está definido (elemento, registro o literal).")
    print()

    # ── Chequeo 3: STORE_WRITER_UNDECLARED + consistencia con flujos (H08) ──
    print("── Chequeo 3 · escritores declarados (STORE_WRITER_UNDECLARED) y completos (H08)")
    sin_writer = cur.execute(
        "SELECT id, name FROM stores WHERE writer IS NULL OR writer = ''").fetchall()
    escritores_reales = {}
    for destino, origen in cur.execute(
            "SELECT destino, origen FROM flows WHERE estado = 'active'"):
        escritores_reales.setdefault(destino, set()).add(origen)
    faltantes = []
    try:
        declarados = {}
        for s, w in cur.execute("SELECT DISTINCT store_id, writer FROM store_writers"):
            declarados.setdefault(s, set()).add(w)
        for s in sorted(escritores_reales):
            fila = cur.execute("SELECT id FROM stores WHERE id = ?", (s,)).fetchone()
            if fila and (escritores_reales[s] - declarados.get(s, set())):
                faltantes.append(f"{s}: escriben {sorted(escritores_reales[s])}, declarados {sorted(declarados.get(s, set()))}")
    except sqlite3.OperationalError:
        faltantes = ["(tabla store_writers inexistente)"]
    if sin_writer:
        for sid, name in sin_writer:
            print(f"   - almacén {sid} ({name}) sin escritor declarado")
    if faltantes:
        for f in faltantes:
            print(f"   - {f}   ← STORE_WRITER_UNDECLARED (escritor real sin declaración)")
    if not sin_writer and not faltantes:
        n = cur.execute("SELECT COUNT(*) FROM stores").fetchone()[0]
        nw = cur.execute("SELECT COUNT(*) FROM store_writers").fetchone()[0]
        print(f"   VERDE: los {n} almacenes/particiones declaran escritor y los "
              f"{nw} escritores reales por flujos están declarados en store_writers.")
    print()

    # ── Chequeo 4: fan-out de flujos por proceso (H12) ──
    print("── Chequeo 4 · fan-out de flujos por proceso (PROCESS_FANOUT_EXCEEDED, límite 8)")
    LIMITE_FANOUT_PROCESO = 8
    vecinos = {}
    for o, d in cur.execute("SELECT origen, destino FROM flows WHERE estado = 'active'"):
        vecinos.setdefault(o, set()).add(d)
        vecinos.setdefault(d, set()).add(o)
    # H12/Regla de Oro 3: el fan-out excedido CON deuda declarada (tabla debts,
    # ADR-012) es advertencia gobernanza, no defecto bloqueante — re-enrutar los
    # flujos cardinales del nivel 1 hacia subprocesos cambiaría la semántica del
    # DFD (rompería el Nivel 1). El excedido SIN deuda sí es bloqueante.
    # Fase 4 (auditoría de sanidad): la deuda amortiza SOLO al proceso que su
    # motivo NOMBRA (antes, la mera existencia de DEUDA-H12 amortizaba a
    # cualquier proceso excedido — un falso verde potencial).
    try:
        deudas_fanout = {r[0] for r in cur.execute(
            "SELECT motivo FROM debts WHERE categoria='fanout_de_proceso' AND estado='declarada'")}
    except sqlite3.OperationalError:
        deudas_fanout = set()
    excedidos, con_deuda = [], []
    for (pid,) in cur.execute("SELECT id FROM processes").fetchall():
        n = len(vecinos.get(pid, ()))
        if n > LIMITE_FANOUT_PROCESO:
            if any(pid in motivo for motivo in deudas_fanout):
                con_deuda.append(f"{pid}: {n} vecinos > {LIMITE_FANOUT_PROCESO} (deuda que lo nombra, ADR-012)")
            else:
                excedidos.append(f"{pid}: {n} vecinos > {LIMITE_FANOUT_PROCESO}")
    for e in con_deuda:
        print(f"   · {e}   ← PROCESS_FANOUT_EXCEEDED con deuda declarada (advertencia)")
    if excedidos:
        for e in excedidos:
            print(f"   - {e}   ← PROCESS_FANOUT_EXCEEDED sin deuda declarada: ROJO")
    if not excedidos:
        print(f"   VERDE: ningún proceso supera {LIMITE_FANOUT_PROCESO} vecinos sin deuda declarada "
              f"({len(con_deuda)} con deuda declarada, ADR-012).")
    print()

    # ── Chequeo 5: amnistía de tokens de registros §9 (H11) ──
    print("── Chequeo 5 · campos estructurales de registros §9 sin definición (H11, amnistía acotada)")
    amnistia = {}
    for sid, reg, comp in recs:
        # H-Q: los registros con composición JSON estructurada (baseline y
        # correcciones file:<ruta>) son DATO con esquema, no prosa del
        # diccionario: sus campos no son átomos §9. La amnistía ADR-012 sigue
        # exigible para cualquier composición en lenguaje natural.
        try:
            if isinstance(json.loads(comp), (dict, list)):
                continue
        except (ValueError, TypeError):
            pass
        comps, lits = parse_composicion(comp)
        for tok in comps:
            if tok and tok not in atomos and tok not in registros and tok not in literales_validos:
                amnistia.setdefault(tok, []).append(f"{sid}.{reg}")
    if amnistia:
        print(f"   ADVERTENCIA: {len(amnistia)} tokens usados en composiciones de REGISTROS sin fila en elements:")
        print("   (política de amnistía ADR-012: los campos estructurales internos de §9 son")
        print("    exigibles solo cuando un FLUJO los usa como componente — ver debts DEUDA-H11)")
        for tok in sorted(amnistia)[:10]:
            print(f"   · {tok} ({len(amnistia[tok])} registros)")
        if len(amnistia) > 10:
            print(f"   · … y {len(amnistia) - 10} más")
    else:
        print("   VERDE: todo token de registros §9 está definido o la amnistía está vacía.")
    print()

    # ── Veredicto ──
    defectos = (len(sin_entrada) + len(sin_etiqueta) + len(duplicadas) + len(usos)
                + len(sin_writer) + len(faltantes) + len(excedidos) + len(amnistia))
    print("=" * 78)
    if defectos:
        print(f"VEREDICTO: ROJO — {defectos} defecto(s) de diccionario "
              f"({len(sin_entrada)} DICT_FLOW_MISSING, {len(sin_etiqueta)} DICT_DRIFT, "
              f"{len(duplicadas)} FIGURE_LABEL_DUPLICATE, {len(usos)} DICT_ATOM_UNDEFINED, "
              f"{len(sin_writer) + len(faltantes)} STORE_WRITER_UNDECLARED, "
              f"{len(excedidos)} PROCESS_FANOUT_EXCEEDED)")
        conn.close()
        sys.exit(1)
    print("VEREDICTO: VERDE — diccionario matemáticamente limpio: rutas figura = rutas "
          "diccionario, todo token de flujos definido, escritores declarados y completos, "
          f"fan-out de procesos ≤ {LIMITE_FANOUT_PROCESO} (amnistía §9: {len(amnistia)} tokens).")
    conn.close()
    sys.exit(0)


def main():
    """Fase 6 (S2, handoff del Auditor 6): veredicto ESTRUCTURADO ante un
    esquema malformado. La v5 moría con traceback (exit 1 SIN veredicto) si
    faltaba una tabla: el juez no distinguía 'paquete roto' de 'esquema
    ilegible' y el exit code 1 quedaba sin causa legible. Ahora toda excepción
    del cotejo se convierte en VEREDICTO: ROJO con código (SCHEMA_ILEGIBLE /
    COTEJO_IMPOSIBLE) y exit 1: la salida del motor siempre es un veredicto
    legible por máquina (fail-closed, ADR-012)."""
    try:
        _auditar()
    except SystemExit:
        raise
    except sqlite3.Error as exc:
        print(f"VEREDICTO: ROJO — SCHEMA_ILEGIBLE: el cotejo del diccionario no puede leer el "
              f"esquema del SSoT ({type(exc).__name__}: {exc}) — fail-closed (fase 6, S2)")
        sys.exit(1)
    except Exception as exc:
        print(f"VEREDICTO: ROJO — COTEJO_IMPOSIBLE: el cotejo del diccionario abortó por "
              f"{type(exc).__name__}: {exc} — fail-closed (fase 6, S2)")
        sys.exit(1)


if __name__ == "__main__":
    main()

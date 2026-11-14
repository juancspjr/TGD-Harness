#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_generate_project_docs.py — Documentación de PROYECTO generada
# automáticamente desde el SSoT (herencia agnóstica del demostrador comercial
# v11 absorbida por el taller): dado el id de CUALQUIER decisión, descubre el
# dominio completo (procesos autorizados, almacenes afectados, flujos,
# registros, átomos, diarios) y publica el expediente del proyecto
# (PROYECTO_*.md) y la guía de verificación (VERIFICACION_*.md) como funciones
# puras de la base.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (LECTURA query_only del estado
# gobernado; CERO escritura a la base: la documentación de proyecto es una
# vista, ADR-010); os -> 05_Documentacion_Proyecto/ (salida en disco).
# Autoriza: ADR-010 (SSoT: la documentación es vista regenerada, no documento
#   mantenido a mano), ADR-002 (sha256 recalculado, jamás declarado),
#   ADR-003 (Ley del Código: este archivo lleva contrato AST sincronizado),
#   ADR-012 (cero whitelists: el dominio se DESCUBRE desde la decisión),
#   ADR-015 (fail-closed: determinismo comprobado antes de publicar).
# Implementa el proceso: P7 (publicación de vistas) aplicado a dominios de
#   proyecto — regenerable, verificable, sin conocimiento del dominio en el
#   código: este comando no sabe qué dominios existen; los lee de la base.
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

# Salida canónica: hermana del motor en el layout del paquete (H13).
SALIDA_DEFAULT = os.path.abspath(os.path.join(C.BASE_DIR, "..", "05_Documentacion_Proyecto"))
VEREDICTO_RE = re.compile(r"VEREDICTO: VERDE[^\n]{0,110}")
RESTA_RE = re.compile(r"resta:\s*(\d+)\s*([a-zA-Zµ%°]+)?")
SALDO_RE = re.compile(r"saldo:\s*(\d+)\s*([a-zA-Zµ%°]+)?")
MOTIVO_MOV_RE = re.compile(r"motivo:\s*([^}]+)")


def _esc(x) -> str:
    return str(x).replace("|", "/").replace("\n", " ").strip()


def _tabla(filas, cab) -> str:
    L = ["| " + " | ".join(cab) + " |", "|" + "|".join(["---"] * len(cab)) + "|"]
    for f in filas:
        L.append("| " + " | ".join(_esc(x) for x in f) + " |")
    return "\n".join(L)


def _norm_ts(ts: str) -> str:
    return str(ts).replace("T", " ").replace("Z", "").strip()


def _in(li):
    """Marcadores '?' para una lista no vacía; ('') si es vacía (SQL válido)."""
    return "(" + ",".join("?" * len(li)) + ")" if li else "('')"


def cargar(conn, decision_id):
    """Proyección del dominio que gobierna una decisión: TODO se descubre por
    tablas (cero whitelists, ADR-012) — procesos autorizados por arista
    'autoriza', almacenes por arista 'afecta' Y por flujos activos, diarios por
    agente del dominio o contenido que cita sus nodos."""
    d = {"decision_id": decision_id}
    dec = conn.execute("SELECT id, domain, title, estado, fecha, decision_txt "
                       "FROM decisions WHERE id=?", (decision_id,)).fetchone()
    if dec is None:
        print(f"[DOCS] ABORT: la decisión {decision_id} no existe en el SSoT — "
              "no hay dominio que documentar (fail-closed).")
        sys.exit(1)
    d["decision"] = dec
    procs_ids = [r[0] for r in conn.execute(
        "SELECT destino FROM dependencies WHERE origen=? AND tipo_arista='autoriza' "
        "AND estado='active' AND destino IN (SELECT id FROM processes) ORDER BY destino",
        (decision_id,))]
    d["procs_ids"] = procs_ids
    d["procs"] = conn.execute(
        f"SELECT id, name, description, rol FROM processes WHERE id IN {_in(procs_ids)}",
        procs_ids).fetchall() if procs_ids else []
    # almacenes: aristas 'afecta' desde los procesos Y flujos activos hacia
    # nodos que existen en stores (dos fuentes, mismo descubrimiento).
    stores_ids = set()
    if procs_ids:
        for (s,) in conn.execute(
                f"SELECT destino FROM dependencies WHERE origen IN {_in(procs_ids)} "
                "AND tipo_arista='afecta' AND estado='active'", procs_ids):
            stores_ids.add(s)
        for (s,) in conn.execute(
                f"SELECT DISTINCT f.destino FROM flows f WHERE f.origen IN {_in(procs_ids)} "
                "AND f.estado='active' AND f.destino IN (SELECT id FROM stores)", procs_ids):
            stores_ids.add(s)
    stores_ids = sorted(stores_ids)
    d["stores_ids"] = stores_ids
    d["stores"] = conn.execute(
        f"SELECT id, name, writer, tech, description FROM stores WHERE id IN {_in(stores_ids)}",
        stores_ids).fetchall() if stores_ids else []
    nodos = [decision_id] + procs_ids + stores_ids
    d["nodos"] = nodos
    d["edges"] = conn.execute(
        f"SELECT origen, destino, tipo_arista, estado, motivo FROM dependencies "
        f"WHERE origen IN {_in(nodos)} OR destino IN {_in(nodos)} ORDER BY origen, destino",
        nodos + nodos).fetchall()
    d["criteria"] = conn.execute(
        "SELECT code, severity, criterion, cotejo FROM criteria WHERE decision_id=? "
        "ORDER BY code", (decision_id,)).fetchall()
    d["atoms"] = conn.execute(
        "SELECT id, formato_dominio, regla FROM elements WHERE ref_decision=? "
        "AND estado='active' ORDER BY id", (decision_id,)).fetchall()
    d["flows"] = conn.execute(
        f"SELECT nivel, etiqueta, composicion, origen, destino, estado FROM flows "
        f"WHERE origen IN {_in(nodos)} OR destino IN {_in(nodos)} ORDER BY id",
        nodos + nodos).fetchall()
    d["records"] = conn.execute(
        f"SELECT store_id, registro, composicion FROM store_records "
        f"WHERE store_id IN {_in(stores_ids)} ORDER BY store_id, registro",
        stores_ids).fetchall() if stores_ids else []
    d["writers"] = conn.execute(
        f"SELECT store_id, writer, registro, motivo FROM store_writers "
        f"WHERE store_id IN {_in(stores_ids)} ORDER BY store_id, writer",
        stores_ids).fetchall() if stores_ids else []
    # diarios del dominio: agente del dominio, o spec/motivo que cita un nodo
    like_nodos = [f"%{n}%" for n in nodos]
    d["rejects"] = conn.execute(
        f"SELECT id, ts, agente_id, code, detalle, spec_sha256 FROM preflight_rejects "
        f"WHERE agente_id IN {_in(procs_ids)} OR spec_original LIKE "
        + " OR spec_original LIKE ".join("?" * len(nodos)),
        procs_ids + like_nodos).fetchall()
    d["broker"] = conn.execute(
        f"SELECT id, ts, agente_id, herramienta, comando, code FROM broker_events "
        f"WHERE agente_id IN {_in(procs_ids)} OR comando LIKE "
        + " OR comando LIKE ".join("?" * len(nodos)),
        procs_ids + like_nodos).fetchall()
    jev_cond = [f"agente_id LIKE ?" for _ in procs_ids]
    d["jev"] = conn.execute(
        f"SELECT id, ts, agente_id, veredicto, banda, estado_jev, detalle FROM jev_evaluations "
        f"WHERE agente_id IN {_in(procs_ids)}" + (" OR " + " OR ".join(jev_cond) if jev_cond else ""),
        procs_ids + [f"{p}@%" for p in procs_ids]).fetchall()
    d["cs"] = conn.execute(
        "SELECT id, ts, motivo, cambios, estado FROM changesets WHERE "
        + " OR ".join("motivo LIKE ?" for _ in nodos) + " ORDER BY id",
        like_nodos).fetchall()
    cs_ids = [r[0] for r in d["cs"]]
    d["outcomes"] = conn.execute(
        f"SELECT changeset_id, veredicto_final, ts FROM changeset_outcome "
        f"WHERE changeset_id IN {_in(cs_ids)} ORDER BY id", cs_ids).fetchall() if cs_ids else []
    d["hash"] = C.state_hash(conn)
    d["n_changesets"] = conn.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
    d["ultimo"] = conn.execute("SELECT id, ts, motivo FROM changesets WHERE estado='aplicado' "
                              "ORDER BY id DESC LIMIT 1").fetchone()
    eslabones = conn.execute("SELECT id, estado, state_hash_before, state_hash_after "
                             "FROM changesets ORDER BY id").fetchall()
    d["cortes"] = sum(1 for a, b in zip(eslabones, eslabones[1:]) if a[3] != b[2])
    return d


def _specs_del_dominio(specs_dir, nodos):
    """Specs del dominio: archivos cuyo contenido cita cualquier nodo descubierto.
    Las changespecs son DECLARACIONES de entrada (viajan con el proyecto); la
    base es el estado. El expediente proyecta ambas cosas, cada una con su rol."""
    out = []
    if not specs_dir or not os.path.isdir(specs_dir):
        return out
    for nombre in sorted(os.listdir(specs_dir)):
        if not nombre.endswith(".json"):
            continue
        ruta = os.path.join(specs_dir, nombre)
        try:
            texto = open(ruta, encoding="utf-8").read()
            data = json.loads(texto)
        except (OSError, ValueError):
            continue
        if not any(n in texto for n in nodos):
            continue
        out.append((nombre, data))
    return out


def _mayor(d, specs):
    """Mayor del almacén de movimientos: reconstruido en código desde las
    declaraciones (specs) y cotejado contra el saldo VIVO de store_records.
    El almacén mayorista es el cuyo registro vivo trae resta+saldo (patrón del
    átomo de movimiento del dominio). Unidades capturadas del propio registro:
    este código no conoce la unidad del dominio, la lee."""
    vive = {}
    for sid, reg, comp in d["records"]:
        if RESTA_RE.search(comp) and SALDO_RE.search(comp):
            vive.setdefault(sid, []).append((reg, comp))
    if not vive:
        return {"hay": False}
    sid = sorted(vive)[0]
    reg_vivo, comp_vivo = vive[sid][0]
    m_s_v = SALDO_RE.search(comp_vivo)
    m_r_v = RESTA_RE.search(comp_vivo)
    unidad = (m_r_v.group(2) or m_s_v.group(2) or "")
    saldo_db = int(m_s_v.group(1))
    movs = []
    for nombre, data in specs:
        for op in data.get("operations", []):
            if op.get("store_id") != sid:
                continue
            comp = str(op.get("composicion", ""))
            m_r, m_s = RESTA_RE.search(comp), SALDO_RE.search(comp)
            if not (m_r and m_s):
                continue
            m = MOTIVO_MOV_RE.search(comp)
            movs.append((int(m_s.group(1)), int(m_r.group(1)),
                         (m.group(1).strip() if m else nombre), nombre))
    movs.sort(key=lambda x: -x[0])  # cadena de saldos declarados, monótona
    if movs:
        apertura = movs[0][1] + movs[0][0]
        saldo_calc = apertura - sum(m[1] for m in movs)
        aritmetica = f"{apertura}{(' ' + unidad) if unidad else ''} " + " ".join(
            f"− {m[1]}{(' ' + unidad) if unidad else ''}" for m in movs) \
            + f" = {saldo_calc}{(' ' + unidad) if unidad else ''}"
    else:
        apertura = saldo_calc = None
        aritmetica = "sin movimientos declarados"
    return {"hay": True, "store": sid, "registro": reg_vivo, "movs": movs, "unidad": unidad,
            "apertura": apertura, "saldo_calc": saldo_calc, "saldo_db": saldo_db,
            "coherente": saldo_calc == saldo_db, "aritmetica": aritmetica}


def _inventario(evidencia_dir):
    """Inventario del directorio de evidencia: nombre, bytes, sha256 (ADR-002:
    se recalcula) y las líneas de VEREDICTO VERDE registradas en cada archivo."""
    out = []
    if not evidencia_dir or not os.path.isdir(evidencia_dir):
        return out
    for nombre in sorted(os.listdir(evidencia_dir)):
        ruta = os.path.join(evidencia_dir, nombre)
        if not os.path.isfile(ruta):
            continue
        try:
            datos = open(ruta, "rb").read()
            texto = datos.decode("utf-8", errors="replace")
        except OSError:
            continue
        out.append({"nombre": nombre, "bytes": len(datos),
                    "sha256": C.file_sha256(ruta),
                    "veredictos": list(dict.fromkeys(VEREDICTO_RE.findall(texto)))})
    return out


def _arbol(d):
    """Árbol ASCII del dominio, dibujado desde las aristas activas (nada a mano)."""
    procs = {p[0]: p for p in d["procs"]}
    stores = {s[0]: s for s in d["stores"]}
    hijos = {}
    for o, dest, ta, estado, _m in d["edges"]:
        if estado == "active":
            hijos.setdefault(o, []).append((dest, ta))
    for k in hijos:
        hijos[k].sort()

    def etiqueta(nodo):
        if nodo == d["decision_id"]:
            dec = d["decision"]
            return f"{nodo} — {dec[2]} ({dec[3]}, {dec[4]})"
        if nodo in procs:
            p = procs[nodo]
            return f"{nodo} — {p[1]} · rol: {p[3]}"
        if nodo in stores:
            s = stores[nodo]
            return f"{nodo} — {s[1]} · escritor único: {s[2]} · {s[3]}"
        return nodo

    lineas = [etiqueta(d["decision_id"])]
    vistos = {d["decision_id"]}

    def ramas(nodo, prefijo):
        for i, (dest, ta) in enumerate(hijos.get(nodo, [])):
            ultimo = i == len(hijos[nodo]) - 1
            lineas.append(f"{prefijo}{'└── ' if ultimo else '├── '}{ta} → {etiqueta(dest)}")
            if dest not in vistos:
                vistos.add(dest)
                ramas(dest, prefijo + ("    " if ultimo else "│   "))
    ramas(d["decision_id"], "")
    return "\n".join(lineas)


def _comando(args):
    """Comando canónico de regeneración, con rutas relativas a la raíz del
    paquete. Multilínea con continuación bash: cada línea salvo la última '\\'."""
    base = os.path.dirname(C.BASE_DIR)
    lineas = ["python3 01_Motor_SSoT/tgd_generate_project_docs.py \\",
              f"        --decision {args.decision} --slug {args.slug} \\"]
    for flag, valor in (("--specs", args.specs), ("--evidencia", args.evidencia)):
        if valor:
            lineas.append(f"        {flag} {os.path.relpath(os.path.abspath(valor), base)} \\")
    return "\n".join(lineas).rstrip(" \\")


def render_proyecto(d, mayor, specs, inventario, args):
    dec = d["decision"]
    registros = [(s, r, c) for s, r, c in d["records"]
                 if not (mayor.get("hay") and s == mayor["store"])]
    n_verdes = sum(1 for o in d["outcomes"] if o[1] == "COMMIT_VERDE")
    validar_veredictos = [v for f in inventario for v in f["veredictos"]
                          if "verificaciones conformes" in v]
    L = [f"# PROYECTO {args.slug} — Expediente del dominio",
         "",
         f"### Documentación de proyecto generada automáticamente por el motor · "
         f"estado al cierre: eslabón #{d['ultimo'][0]} · {_norm_ts(d['ultimo'][1])}",
         "",
         "> **Este documento no se escribe a mano.** Lo genera el comando del motor "
         "`tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: "
         "la decisión, los criterios, el grafo, los registros, el mayor del almacén de "
         "movimientos (aritmética recalculada en código) y cada fila de la bitácora salen "
         "de consultas. Si la base no lo dice, el expediente no lo afirma. El generador "
         "no conoce el dominio: lo DESCUBRE desde la decisión "
         f"`{dec[0]}` (cero whitelists, ADR-012).",
         ">",
         f"> GLOBAL_STATE_HASH: `{d['hash'][:24]}…` · cadena de transacciones: "
         f"**{d['n_changesets']} eslabones**"
         + (" · sin cortes" if d["cortes"] == 0 else f" · {d['cortes']} corte(s)") + ".",
         ">",
         "> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo "
         "(determinismo comprobado al publicar: render doble, byte a byte).",
         "",
         "## 1. Qué es este proyecto",
         "",
         f"Un dominio de negocio administrado con el método del taller: **primero la "
         f"decisión, después el dato**. La política ({dec[2]}) se declaró ANTES de "
         f"operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde "
         f"entonces opera con evidencia viva en la base: "
         f"{len(d['procs'])} proceso(s) autorizado(s), {len(d['stores'])} almacén(es), "
         f"{len(registros)} registro(s) de operación, "
         f"{len(d['rejects'])} intento(s) bloqueado(s) en preflight, "
         f"{len(d['broker'])} bloqueo(s) del bóker y {len(d['cs'])} transacción(es) del "
         f"dominio en la cadena ({n_verdes} con `COMMIT VERDE`). No es un guion "
         f"ensayado: cada cifra de este expediente es una consulta sobre la base.",
         "",
         "## 2. La decisión que gobierna el dominio",
         "",
         f"**{dec[0]} — {dec[2]}** · estado: **{dec[3]}** · fecha: {dec[4]} · dominio: {dec[1]}",
         "",
         f"> {dec[5]}",
         ""]
    if d["criteria"]:
        L += ["Criterios verificables registrados (biblioteca ADR-006):", "",
              _tabla([(k[0], k[1], k[2], k[3]) for k in d["criteria"]],
                     ["Código", "Severidad", "Criterio", "Cotejo por script"]), ""]
    if d["atoms"]:
        L += [f"Átomos del diccionario matemático del dominio (ref {d['decision_id']}):",
              "",
              _tabla([(a[0], a[1], a[2]) for a in d["atoms"]],
                     ["Átomo", "Formato de dominio", "Regla"]), ""]
    L += ["## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)",
          "",
          "```",
          _arbol(d),
          "```",
          "",
          "Procesos autorizados por la decisión:", "",
          _tabla([(p[0], p[1], p[3], p[2]) for p in d["procs"]],
                 ["Id", "Proceso", "Rol", "Descripción"]), "",
          "Almacenes del dominio (escritor único declarado y verificado contra el grafo):",
          ""]
    filas_stores = []
    for s in d["stores"]:
        edge_ok = any(e[0] == s[2] and e[1] == s[0] and e[2] == "afecta"
                      for e in d["edges"] if e[3] == "active")
        flujo_ok = any(f[3] == s[2] and f[4] == s[0] for f in d["flows"] if f[5] == "active")
        filas_stores.append((s[0], s[1], s[2], s[3],
                             "✓ arista afecta coincide" if edge_ok else
                             ("✓ flujo activo coincide" if flujo_ok else "✗ SIN arista ni flujo")))
    L += [_tabla(filas_stores, ["Id", "Almacén", "Escritor único", "Tecnología",
                                "Coherencia grafo"]), ""]
    if d["writers"]:
        L += ["Escritores declarados por almacén (ADR-013):", "",
              _tabla([(w[0], w[1], w[2], w[3]) for w in d["writers"]],
                     ["Almacén", "Escritor", "Registro", "Motivo"]), ""]
    if d["flows"]:
        L += ["Flujos del dominio:", "",
              _tabla([(f[0], f[3], f[4], f[1], f[2], f[5]) for f in d["flows"]],
                     ["Nivel", "Origen", "Destino", "Etiqueta", "Carga (átomos)", "Estado"]), ""]
    L += ["## 4. El mayor del almacén de movimientos y los registros (aritmética en código)", ""]
    if mayor.get("hay") and mayor["movs"]:
        u = mayor["unidad"]
        filas = [(1, "apertura", "derivada del primer movimiento declarado",
                  f"+{mayor['apertura']}{(' ' + u) if u else ''}",
                  f"{mayor['movs'][0][0]}{(' ' + u) if u else ''}")]
        for i, (saldo, resta, motivo, spec) in enumerate(mayor["movs"], start=2):
            filas.append((i, "movimiento", motivo, f"−{resta}{(' ' + u) if u else ''}",
                          f"{saldo}{(' ' + u) if u else ''} ({spec})"))
        L += [f"Mayor de `{mayor['registro']}` en `{mayor['store']}` — "
              f"{mayor['aritmetica']}:", "",
              _tabla(filas, ["#", "Movimiento", "Detalle", "Cantidad", "Saldo declarado"]), "",
              f"Coherencia del saldo reconstruido vs. vivo en la base: "
              f"**{'✓ COHERENTE' if mayor['coherente'] else '✗ DESCUADRE'}** "
              f"({mayor['saldo_calc']}{(' ' + u) if u else ''} calculados, "
              f"{mayor['saldo_db']}{(' ' + u) if u else ''} en "
              f"`store_records`); registro vivo: `{mayor['registro']}`.", ""]
    elif mayor.get("hay"):
        L += [f"El almacén `{mayor['store']}` vive en la base (saldo "
              f"{mayor['saldo_db']}{(' ' + mayor['unidad']) if mayor['unidad'] else ''}) "
              "pero NO se encontraron changespecs de movimientos en `--specs` "
              "(ruta ausente o sin specs del dominio): el mayor no se reconstruye — "
              "fail-closed, no se inventa aritmética.", ""]
    else:
        L += ["Sin almacén de movimientos con patrón resta/saldo en el dominio.", ""]
    if registros:
        L += ["Registros de operación:", "",
              _tabla([(t[1], t[0], t[2]) for t in registros],
                     ["Registro", "Almacén", "Contenido (registro real de la base)"]), ""]
    if specs:
        L += ["Las changespecs del dominio (las declaraciones, tal como viajan con "
              "el proyecto):", "",
              _tabla([(n, str(v.get("motivo", ""))[:120]) for n, v in specs],
                     ["Archivo", "Motivo declarado"]), ""]
    # ── bitácora: línea de tiempo desde los diarios ──────────────────────
    eventos = []
    for r in d["rejects"]:
        eventos.append((_norm_ts(r[1]), "preflight (carril A)", r[2], r[3], r[4]))
    for b in d["broker"]:
        eventos.append((_norm_ts(b[1]), "bóker (carril B)", b[2], b[5],
                        f"{b[3]}: {b[4]}"))
    for j in d["jev"]:
        eventos.append((_norm_ts(j[1]), "enrutamiento JEV", j[2],
                        f"{j[3]} · {j[5]}", j[6]))
    for c in d["cs"]:
        eventos.append((_norm_ts(c[1]), "transacción (la puerta)", "—",
                        f"#{c[0]} {c[4]}", c[2]))
    eventos.sort(key=lambda e: (e[0], e[1]))
    L += ["## 5. Bitácora de operación y ataque (línea de tiempo desde los diarios)",
          "",
          "Todo intento — bueno o malo — quedó escrito para siempre (event sourcing; "
          "prohibido el DELETE físico):", "",
          _tabla([(i + 1,) + e for i, e in enumerate(eventos)],
                 ["#", "Fecha y hora", "Diario", "Agente", "Código / veredicto", "Detalle"]),
          ""]
    L += ["## 6. Los changesets que levantaron el proyecto", "",
          _tabla([(c[0], _norm_ts(c[1]), c[3], c[4], str(c[2])[:110]) for c in d["cs"]],
                 ["#", "Fecha y hora", "Cambios", "Estado", "Motivo (extracto)"]), "",
          f"La cadena completa del paquete tiene **{d['n_changesets']} eslabones** "
          f"(aplicados y abortados"
          + (", sin cortes" if d["cortes"] == 0 else f", {d['cortes']} corte(s)")
          + "); los abortos documentados son parte del método: la puerta es fail-closed "
          "y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas "
          "transacciones:", "",
          _tabla([(o[0], o[1], o[2]) for o in d["outcomes"]],
                 ["Changeset", "Veredicto final", "Fecha y hora"]), ""]
    # ── levantamiento y verificación ────────────────────────────────────
    cmd = _comando(args)
    L += ["## 7. Cómo se levanta y cómo se verifica (sin instalar nada)", "",
          "```bash",
          "cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/",
          "python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0",
          "python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)",
          cmd + "   # regenera ESTA documentación",
          "```",
          "",
          "El paso a paso completo —con los veredictos registrados en la evidencia y "
          "las consultas SQL con sus conteos esperados— está en "
          "`VERIFICACION_" + args.slug + ".md` (también generado por el motor).", ""]
    # ── checklist: cada afirmación respaldada por filas ─────────────────
    bullets = []
    if validar_veredictos:
        bullets.append(f"**Se levanta:** validador en VERDE — «{validar_veredictos[-1]}» "
                       f"registrado en la evidencia ({len(validar_veredictos)} corrida(s)).")
    if d["rejects"]:
        bullets.append(f"**Fail-closed en preflight:** {len(d['rejects'])} intento(s) "
                       "rechazado(s) con código estable, fila persistida en "
                       "`preflight_rejects` (cero daño).")
    if d["broker"]:
        bullets.append(f"**Zero Trust de herramientas:** {len(d['broker'])} bloqueo(s) "
                       "`BROKER_NO_DECLARADA` en `broker_events` (herramienta no declarada).")
    if registros and d["cs"] and n_verdes == len(d["cs"]):
        bullets.append(f"**Operaciones reales registradas:** {len(registros)} registro(s) en "
                       f"`store_records` y {n_verdes}/{len(d['cs'])} transacciones del "
                       "dominio con `COMMIT_VERDE` en `changeset_outcome`.")
    if d["writers"] and all(
            any(e[0] == s[2] and e[1] == s[0] for e in d["edges"] if e[3] == "active")
            or any(f[3] == s[2] and f[4] == s[0] for f in d["flows"] if f[5] == "active")
            for s in d["stores"]):
        bullets.append("**Escritor único por almacén:** declarado en `stores.writer` + "
                       "`store_writers` y cotejado contra el grafo (arista `afecta` o "
                       "flujo activo: quién escribe qué coincide con quién alcanza qué).")
    if d["jev"]:
        bullets.append(f"**Fail-open documentado en JEV:** {len(d['jev'])} evaluación(es) "
                       "persistidas en `jev_evaluations` con su estado; la puerta "
                       "determinista aplica igual con o sin enrutamiento remoto.")
    if d["cortes"] == 0:
        bullets.append(f"**Event sourcing íntegro:** {d['n_changesets']} eslabones en la "
                       "cadena de transacciones, sin cortes; nada se borra ni se edita.")
    if d["atoms"]:
        bullets.append("**Diccionario matemático propio:** átomos "
                       + ", ".join(f"`{a[0]}`" for a in d["atoms"])
                       + " con formato y regla declarados (ref "
                       f"{d['decision_id']}).")
    L += ["## 8. Características probadas (cada afirmación respaldada por filas de la base)",
          ""]
    L += [f"- {b}" for b in bullets]
    return "\n".join(L).rstrip() + "\n"


def render_verificacion(d, mayor, specs, inventario, args):
    dec = d["decision"]
    cmd = _comando(args)
    registros = [(s, r, c) for s, r, c in d["records"]
                 if not (mayor.get("hay") and s == mayor["store"])]
    codigos_reject = sorted({r[3] for r in d["rejects"]})
    L = [f"# VERIFICACION {args.slug} — Cómo se levanta y cómo se comprueba",
         "",
         f"### Documentación de proyecto generada automáticamente por el motor · "
         f"estado al cierre: eslabón #{d['ultimo'][0]} · {_norm_ts(d['ultimo'][1])}",
         "",
         "> Guía de verificación del paquete, generada por "
         "`tgd_generate_project_docs.py` desde la misma base que el expediente. "
         "Cada comando y cada conteo esperado de esta guía se derivó del estado real "
         "al generarla: si al ejecutarlos ve otra cosa, la base cambió (y esta "
         "documentación lo delata).",
         ">",
         f"> GLOBAL_STATE_HASH al generar: `{d['hash'][:24]}…`.",
         "",
         "## 1. Levantamiento del sistema (Python 3, sin instalar nada)",
         "",
         "```bash",
         "cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/",
         "python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0",
         "python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)",
         "```",
         ""]
    reg = [(f["nombre"], v) for f in inventario for v in f["veredictos"]]
    if reg:
        L += ["Veredictos VERDE registrados en el directorio de evidencia:", "",
              _tabla([(n, v) for n, v in reg], ["Archivo de evidencia", "Veredicto registrado"]),
              ""]
    L += ["## 2. Regenerar esta documentación (la prueba de generación automática)",
          "",
          "```bash",
          "cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/",
          f"cp 05_Documentacion_Proyecto/PROYECTO_{args.slug}.md /tmp/copia_proyecto.md",
          f"cp 05_Documentacion_Proyecto/VERIFICACION_{args.slug}.md /tmp/copia_verificacion.md",
          cmd,
          f"diff 05_Documentacion_Proyecto/PROYECTO_{args.slug}.md /tmp/copia_proyecto.md",
          f"diff 05_Documentacion_Proyecto/VERIFICACION_{args.slug}.md /tmp/copia_verificacion.md",
          "```",
          "",
          "La documentación de proyecto es una **función pura de la base**: el generador "
          "comprueba su propio determinismo (render doble, byte a byte) antes de "
          "publicar. Si la base no cambió, ambos diff son vacíos; si cambió, los hashes "
          "y contadores se mueven y el diff lo delata. Nadie edita estos documentos a "
          "mano: se regeneran.",
          "",
          "## 3. Consultas SQL directas sobre la base (sqlite3 o cualquier lector)",
          "",
          "```sql"]
    q = []
    q.append((f"SELECT title, estado, fecha FROM decisions WHERE id='{dec[0]}';", 1,
              "la decisión del dominio"))
    if d["criteria"]:
        q.append((f"SELECT code, severity FROM criteria WHERE decision_id='{dec[0]}';",
                  len(d["criteria"]), "criterios verificables"))
    if d["procs"]:
        q.append((f"SELECT id, name, rol FROM processes WHERE id IN "
                  f"({', '.join(repr(p) for p in d['procs_ids'])});", len(d["procs"]),
                  "procesos autorizados"))
    if d["stores"]:
        q.append((f"SELECT id, name, writer FROM stores WHERE id IN "
                  f"({', '.join(repr(s) for s in d['stores_ids'])});", len(d["stores"]),
                  "almacenes del dominio"))
    if registros:
        q.append((f"SELECT registro, composicion FROM store_records WHERE store_id="
                  f"'{registros[0][0]}';", len(registros), "registros de operación"))
    if mayor.get("hay"):
        q.append((f"SELECT registro, composicion FROM store_records WHERE store_id="
                  f"'{mayor['store']}';", 1, "saldo vivo del mayor"))
    for codigo in codigos_reject:
        n = sum(1 for r in d["rejects"] if r[3] == codigo)
        # el MISMO filtro del dominio que usa cargar(): agente del dominio o
        # spec que cita sus nodos — la consulta verifica lo que el documento
        # afirma, ni más ni menos.
        cond = (f"agente_id IN ({', '.join(repr(p) for p in d['procs_ids'])})"
                if d["procs_ids"] else "0")
        for nodo in d["nodos"]:
            cond += f" OR spec_original LIKE '%{nodo}%'"
        q.append((f"SELECT ts, agente_id, code FROM preflight_rejects WHERE code='{codigo}' "
                  f"AND ({cond});", n, f"rechazo(s) {codigo} del dominio"))
    for b_agente in sorted({b[2] for b in d["broker"]}):
        n = sum(1 for b in d["broker"] if b[2] == b_agente)
        q.append((f"SELECT ts, agente_id, herramienta, code FROM broker_events WHERE "
                  f"agente_id='{b_agente}';", n, "bloqueo(s) zero-trust"))
    if d["jev"]:
        likes = " OR ".join(f"agente_id LIKE '{p}@%'" for p in d["procs_ids"])
        q.append((f"SELECT ts, agente_id, veredicto, estado_jev FROM jev_evaluations "
                  f"WHERE {likes} OR agente_id IN "
                  f"({', '.join(repr(p) for p in d['procs_ids'])});", len(d["jev"]),
                  "evaluaciones JEV del dominio"))
    if d["cs"]:
        cond_cs = " OR ".join(f"motivo LIKE '%{n}%'" for n in d["nodos"])
        q.append((f"SELECT id, ts, cambios, estado FROM changesets WHERE {cond_cs};",
                  len(d["cs"]), "eslabones del dominio"))
    for sql, n, nota in q:
        L.append(f"{sql:<78}-- {n} fila(s): {nota}")
    L += ["```", ""]
    if inventario:
        L += ["## 4. Inventario de evidencia (directorio --evidencia)", "",
              _tabla([(f["nombre"], f["bytes"], f["sha256"][:20] + "…") for f in inventario],
                     ["Archivo", "Bytes", "sha256 (primeros 20 hex)"]), "",
              "Cada sha256 se recalcula del archivo real (ADR-002).", ""]
    L += ["## 5. Qué respalda la base a este dominio (evidencia por diario)", ""]
    if d["rejects"]:
        L += ["### Intentos bloqueados en preflight (carril A — la pared determinista)",
              "",
              _tabla([(r[0], _norm_ts(r[1]), r[2], r[3], str(r[4])[:90]) for r in d["rejects"]],
                     ["#", "Fecha y hora", "Agente", "Código", "Detalle"]), ""]
    if d["broker"]:
        L += ["### Herramientas bloqueadas por el bóker (carril B — zero trust)",
              "",
              _tabla([(b[0], _norm_ts(b[1]), b[2], b[3], b[5]) for b in d["broker"]],
                     ["#", "Fecha y hora", "Agente", "Herramienta", "Código"]), ""]
    if d["jev"]:
        L += ["### Enrutamiento JEV (fail-open local documentado, evento persistido)",
              "",
              _tabla([(j[0], _norm_ts(j[1]), j[2], j[3], j[5]) for j in d["jev"]],
                     ["#", "Fecha y hora", "Agente", "Veredicto", "Estado JEV"]), ""]
    if d["cs"]:
        L += ["### Transacciones del dominio (la puerta) y su veredicto estructurado",
              "",
              _tabla([(c[0], _norm_ts(c[1]), c[4],
                       next((o[1] for o in d["outcomes"] if o[0] == c[0]), "—"),
                       str(c[2])[:80]) for c in d["cs"]],
                     ["#", "Fecha y hora", "Estado", "Veredicto final", "Motivo (extracto)"]),
              ""]
    return "\n".join(L).rstrip() + "\n"


def generar_contenidos(conn, args):
    d = cargar(conn, args.decision)
    specs = _specs_del_dominio(args.specs, d["nodos"])
    mayor = _mayor(d, specs)
    inventario = _inventario(args.evidencia)
    return {
        f"PROYECTO_{args.slug}.md": render_proyecto(d, mayor, specs, inventario, args),
        f"VERIFICACION_{args.slug}.md": render_verificacion(d, mayor, specs, inventario, args),
    }, d, mayor


def main():
    ap = argparse.ArgumentParser(description="Documentación de proyecto desde el SSoT (TGD)")
    ap.add_argument("--decision", required=True,
                    help="id de la decisión que gobierna el dominio a documentar")
    ap.add_argument("--slug", default=None,
                    help="prefijo de los archivos (default: derivado del id de la decisión)")
    ap.add_argument("--specs", default=None,
                    help="directorio con las changespecs del dominio (declaraciones)")
    ap.add_argument("--evidencia", default=None,
                    help="directorio de evidencia para el inventario y veredictos")
    ap.add_argument("--salida", default=SALIDA_DEFAULT,
                    help=f"directorio de salida (default: {SALIDA_DEFAULT})")
    args = ap.parse_args()
    if not args.slug:
        args.slug = "-".join(args.decision.split("-")[1:-1]) or args.decision
    conn = C.connect(readonly=True)
    contenidos, d, mayor = generar_contenidos(conn, args)
    # DETERMINISMO (ADR-015, fail-closed): segunda renderización completa y
    # comparación byte a byte — la documentación es función pura de la base.
    segunda, _d2, _m2 = generar_contenidos(conn, args)
    no_det = [n for n in contenidos if contenidos[n] != segunda[n]]
    os.makedirs(args.salida, exist_ok=True)
    print(f"[DOCS] documentación de proyecto desde el SSoT — decisión {args.decision} "
          f"({d['decision'][1]}: {d['decision'][2]})")
    print(f"[DOCS] dominio descubierto: {len(d['procs'])} proceso(s) · "
          f"{len(d['stores'])} almacén(es) · {len(d['edges'])} arista(s) · "
          f"{len(d['records'])} registro(s) · {len(d['cs'])} changeset(s) del dominio")
    if mayor.get("hay"):
        print(f"[DOCS] mayor del almacén de movimientos: {mayor['aritmetica']} · "
              f"saldo en la base: {mayor['saldo_db']}{(' ' + mayor['unidad']) if mayor['unidad'] else ''} · "
              f"{'COHERENTE' if mayor['coherente'] else 'DESCUADRE'}")
    for nombre in sorted(contenidos):
        ruta = os.path.join(args.salida, nombre)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(contenidos[nombre])
        print(f"   [DOC] {nombre:28s} {len(contenidos[nombre].encode('utf-8')):6d} B  "
              f"sha256 {C.file_sha256(ruta)[:16]}…")
    if no_det:
        print(f"[DOCS] ROJO: {len(no_det)} documento(s) NO determinista(s): "
              + ", ".join(no_det))
        C.cerrar_lector(conn)
        sys.exit(1)
    print(f"[DOCS] DETERMINISMO: {len(contenidos)} documento(s) regenerados dos veces, "
          "byte a byte idénticos (funciones puras de la base).")
    print(f"[DOCS] publicados en {args.salida}")
    C.cerrar_lector(conn)


if __name__ == "__main__":
    main()

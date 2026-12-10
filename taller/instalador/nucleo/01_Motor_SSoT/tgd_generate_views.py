#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_generate_views.py — P7/P9: regenera TODAS las vistas (tríada en Markdown,
# fuentes .mermaid de los DFDs, ER del SSoT, documento de la base y README
# dinámico) desde tgd_core.db. Nadie edita una vista: se regenera (ADR-010).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura del estado gobernado;
# escritura SOLO del registro de vistas, en sesión de motor con token TX_OWNER
# — guard total, ADR-015).
# Autoriza: ADR-010 (SSoT y vistas), PDR-005 (README dinámico), ADR-001 (plantilla),
#   ADR-012 (entidades declaradas en el SSoT: cero whitelists en el código),
#   ADR-014 (límites renderizados en el README desde el propio SSoT).
import json
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

# H13: layout canónico del paquete — las vistas viven en 03_Documentacion_Vistas/;
# el layout antiguo (vistas/ junto a la base) queda como respaldo de desarrollo.
_CANDIDATOS_VISTAS = [
    os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), "..", "03_Documentacion_Vistas")),
    os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), "vistas")),
    os.path.abspath(os.path.join(C.BASE_DIR, "vistas")),
]
VISTAS = next((p for p in _CANDIDATOS_VISTAS if os.path.isdir(p)), _CANDIDATOS_VISTAS[0])
MERMAID = os.path.join(VISTAS, "mermaid")

# Fase 4 (auditoría: pseudo-nodos hardcodeados): las entidades de frontera
# (E1–E4, TGD, entrada del ciclo) y sus reglas viven en la tabla entities del
# SSoT, no en un diccionario del código. La vista las lee de la base; un nodo
# no declarado se renderiza con su propio id (visible, no invisible).
TIPO_ENTIDAD = {"humano": "humano", "rol": "rol", "entidad_externa": "entidad externa",
                "almacen_logico": "almacén lógico"}
NIVEL_TITULOS = {
    0: "Nivel 0 — el taller y su contexto",
    1: "Nivel 1 — procesos cardinales y almacenes estructurales",
    2: "Nivel 2 — la aduana (P2) y el gate (P6), con el juez P8",
    3: "Nivel 3 — el corazón del ciclo de agentes (P4.1–P4.3)",
}
NOMBRES_C = {"D4/C1": "C1 — tabla de contexto", "D4/C2": "C2 — caché de herramientas",
             "D4/C3": "C3 — caché de testeo"}

MERMAID_INIT = ('%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF",'
                '"primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8",'
                '"fontSize":"14px","fontFamily":"sans-serif"}}}%%')


def cargar(conn):
    d = {}
    d["hash"] = C.state_hash(conn)
    # F22-Q-T10 (ADR-050): columnas explícitas — las de la firma (v12) no
    # rompen el unpacking de vista_registros.
    d["decisions"] = conn.execute("SELECT id, domain, title, estado, fecha, "
                                  "decision_txt, nota_enmienda, supersedes, "
                                  "replaced_by FROM decisions ORDER BY id").fetchall()
    # C2-D2 (ADR-074): columnas EXPLICITAS — v12 agrego contraejemplo_estado/
    # contraejemplo_fuente y el unpacking de vista_registros espera 5.
    d["criteria"] = conn.execute("SELECT code, decision_id, "
                                 "criterion || CASE WHEN superseded_by IS NOT NULL "
                                 "THEN ' [SUPERSEDED BY ' || superseded_by || ']' ELSE '' END, "
                                 "severity, cotejo FROM criteria ORDER BY decision_id, code").fetchall()
    d["processes"] = conn.execute("SELECT * FROM processes ORDER BY id").fetchall()
    d["stores"] = conn.execute("SELECT * FROM stores ORDER BY id").fetchall()
    d["elements"] = conn.execute("SELECT * FROM elements WHERE estado='active' ORDER BY id").fetchall()
    d["store_records"] = conn.execute("SELECT * FROM store_records ORDER BY store_id, registro").fetchall()
    d["literals"] = conn.execute("SELECT * FROM domain_literals ORDER BY literal").fetchall()
    d["flows"] = conn.execute("SELECT nivel, etiqueta, composicion, origen, destino FROM flows "
                              "WHERE estado='active' ORDER BY nivel, etiqueta").fetchall()
    d["labels"] = conn.execute("SELECT nivel, etiqueta, origen, destino FROM figure_labels "
                               "WHERE estado='active' ORDER BY nivel, etiqueta").fetchall()
    d["dependencies"] = conn.execute(
        "SELECT origen, destino, tipo_arista, COALESCE(estado,'active'), motivo "
        "FROM dependencies ORDER BY origen, destino").fetchall()
    d["contracts"] = conn.execute("SELECT * FROM contracts ORDER BY ruta_archivo").fetchall()
    # F22-Q-T10 (ADR-050): columnas explícitas — agente_id (v12) no rompe
    # el unpacking de la vista del diario.
    d["changesets"] = conn.execute("SELECT id, ts, motivo, state_hash_before, "
                                   "state_hash_after, cambios, estado FROM changesets "
                                   "ORDER BY id").fetchall()
    # H09: los contadores de los DIARIOS se calculan EN TIEMPO REAL al renderizar
    # (_contadores_diarios), no aquí: la vista no congela un instante anterior a
    # su propia publicación. Las tablas v2 (entities/store_writers/debts) decaen
    # a vacías si aún no existen (siembra pre-v2 reproducible).
    try:
        d["entities"] = conn.execute("SELECT * FROM entities ORDER BY id").fetchall()
    except sqlite3.OperationalError:
        d["entities"] = []
    try:
        d["store_writers"] = conn.execute(
            "SELECT * FROM store_writers ORDER BY store_id, writer").fetchall()
    except sqlite3.OperationalError:
        d["store_writers"] = []
    try:
        d["debts"] = conn.execute("SELECT id,hallazgo,categoria,motivo,fecha,plazo,estado FROM debts ORDER BY id").fetchall()
    except sqlite3.OperationalError:
        d["debts"] = []
    return d


def _contadores_diarios(conn):
    """H09: contadores vivos de los diarios al momento del render. La publicación
    de vistas ya no genera changeset (ver main), de modo que estos números cuadran
    con la base entregada hasta la siguiente corrida del juez (diario, fuera del
    hash de estado). Fase 8 (ADR-019 §1e): changeset_outcome es el 4º diario
    (denominador de telemetría, crece con cada transacción cerrada — también
    con los ABORT, que no mueven el hash de estado): mismo tratamiento H09 que
    changesets, sin congelar contadores."""
    return {
        "changesets": conn.execute("SELECT COUNT(*) FROM changesets").fetchone()[0],
        "defect_log": conn.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0],
        "views": conn.execute(
            "SELECT COUNT(DISTINCT replace(ruta, 'vistas/', '../03_Documentacion_Vistas/')) "
            "FROM views").fetchone()[0],
        "changeset_outcome": (
            conn.execute("SELECT COUNT(*) FROM changeset_outcome").fetchone()[0]
            if C.tabla_existe(conn, "changeset_outcome") else 0),
    }


# ─────────────────────────── vistas Markdown ───────────────────────────

def vista_registros(d, dominio, titulo, sigla):
    crit_por_dec = {}
    for code, dec, crit, sev, cotejo in d["criteria"]:
        crit_por_dec.setdefault(dec, []).append((code, crit, sev, cotejo))
    regis = [r for r in d["decisions"] if r[1] == dominio]
    L = [f"# TGD — {titulo} ({sigla}s)",
         "",
         f"> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). "
         f"Prohibido editar a mano: la vista se regenera.",
         ">",
         f"> GLOBAL_STATE_HASH: `{d['hash']}` · {len(regis)} registros · "
         f"{sum(len(v) for k, v in crit_por_dec.items() if k in {r[0] for r in regis})} criterios verificables",
         "",
         "## Índice",
         "",
         "| Registro | Decisión | Estado | Criterios |",
         "|---|---|---|---|"]
    for rid, _, title, estado, *_ in regis:
        n = len(crit_por_dec.get(rid, []))
        L.append(f"| {rid} | {title} | {estado} | {n} |")
    L.append("")
    for rid, dom, title, estado, fecha, texto, nota, sup, rep in regis:
        L += [f"## {rid} — {title}", "",
              f"**Estado:** {estado} · **Fecha:** {fecha} · **Dominio:** {dom}", "",
              f"**Decisión.** {texto}", ""]
        if nota:
            L += [f"**Nota de enmienda.** {nota}", ""]
        crits = crit_por_dec.get(rid, [])
        if crits:
            L += ["**Criterios verificables**", "",
                  "| Código | Criterio | Severidad | Cotejo por script |", "|---|---|---|---|"]
            for code, crit, sev, cotejo in crits:
                L.append(f"| `{code}` | {crit} | {sev} | {cotejo} |")
            L.append("")
    return "\n".join(L) + "\n"


def _indice_entidades(d):
    """{id: (tipo, nombre, descripcion)} de la tabla entities (SSoT, ADR-012):
    cero whitelists de frontera en el código (auditoría fase 4)."""
    return {e[0]: (TIPO_ENTIDAD.get(e[1], e[1]), e[2], e[3] or "") for e in d.get("entities", [])}


def nodos_por_nivel(d, nivel):
    """Nodos declarados que participan en el nivel: (id_display, tipo, nombre)."""
    procs = {p[0]: p for p in d["processes"]}
    stores = {s[0]: s for s in d["stores"]}
    entidades = _indice_entidades(d)
    usados = set()
    for n, e, o, dest in d["labels"]:
        if n == nivel:
            usados.add(o)
            usados.add(dest)
    out = []
    for nodo in sorted(usados):
        base = nodo.split("/")[0] if nodo.startswith("D4/") else nodo
        if nodo in NOMBRES_C:
            out.append((nodo.split("/")[1], "almacén (partición de D4)", NOMBRES_C[nodo]))
        elif nodo in procs:
            p = procs[nodo]
            out.append((nodo, "proceso", f"{p[3]} — {p[4].split('.')[0].split('(')[0].strip()}"))
        elif base in stores and nodo == base:
            s = stores[nodo]
            out.append((nodo, "almacén", f"{s[1]} — escritor: {s[2]}"))
        elif nodo in entidades:
            tipo, nombre, desc = entidades[nodo]
            out.append((nodo, tipo, desc or nombre))
    return out


def vista_dfds(d):
    L = ["# TGD — Diagramas de Flujo de Datos y Diccionario de Datos",
         "",
         "> Vista generada automáticamente desde `tgd_core.db` (ADR-010). Las figuras .mermaid "
         "acompañan a este documento en `mermaid/` (junto a esta vista) y su render exitoso "
         "valida que cada fuente parsea y cierra.",
         ">",
         f"> GLOBAL_STATE_HASH: `{d['hash']}` · {len(d['labels'])} rutas activas en figuras · "
         f"{len(d['flows'])} rutas activas en diccionario · "
         f"{len(d['elements'])} átomos · {len(d['store_records'])} registros de almacén",
         ""]
    for nivel in (0, 1, 2, 3):
        L += [f"## {NIVEL_TITULOS[nivel]}", "", "```mermaid", mermaid_nivel(d, nivel), "```", "",
              "### Nodos del nivel", "",
              "| Elemento | Tipo | Nombre / regla que impone |", "|---|---|---|"]
        for nid, tipo, desc in nodos_por_nivel(d, nivel):
            L.append(f"| {nid} | {tipo} | {desc} |")
        L += ["", "### Flujos del nivel", "",
              "| Flujo | Composición | Origen → destino |", "|---|---|---|"]
        filas = {}
        for n, e, comp, o, dest in d["flows"]:
            if n == nivel:
                filas.setdefault((e, comp), []).append(f"{o} → {dest}")
        for (e, comp), rutas in sorted(filas.items()):
            L.append(f"| {e} | `{comp}` | {' · '.join(rutas)} |")
        L.append("")
    # Diccionario
    L += ["## Diccionario de datos — elementos elementales (§7)", "",
          "| Elemento | Formato o dominio | Regla que lo gobierna | Ref |", "|---|---|---|---|"]
    for eid, fmt, regla, ref, estado in d["elements"]:
        L.append(f"| `{eid}` | {fmt} | {regla} | {ref} |")
    L += ["", "## Registros de almacén (§9)", "",
          "| Almacén | Registro | Composición |", "|---|---|---|"]
    for sid, reg, comp in d["store_records"]:
        L.append(f"| {sid} | `{reg}` | `{comp}` |")
    L += ["", "## Literales de dominio", "", ", ".join(f"`{l}`" for l, _ in d["literals"]), ""]
    L += ["## Almacenes D1–D9", ""]
    for sid, name, writer, tech, desc in d["stores"]:
        L += [f"### {sid} — {name}", "",
              f"- Tecnología: {tech} · Escritor primario: **{writer}** · "
              f"escritores completos en «Escritores declarados por almacén» (H08, ADR-013)",
              f"- {desc}", ""]
    # H08: multiconjunto de escritores declarados
    if d.get("store_writers"):
        L += ["## Escritores declarados por almacén (ADR-013, H08)", "",
              "| Almacén | Escritor | Registro | Motivo |", "|---|---|---|---|"]
        for sid, writer, registro, motivo in d["store_writers"]:
            L.append(f"| {sid} | {writer} | `{registro}` | {motivo} |")
        L.append("")
    # H12: fan-out de flujos por proceso a la vista del lector
    vecinos = {}
    for n, e, comp, o, dest in d["flows"]:
        vecinos.setdefault(o, set()).add(dest)
        vecinos.setdefault(dest, set()).add(o)
    L += ["## Fan-out de flujos por proceso (límite 8, H12)", "",
          "| Proceso | Vecinos por flujos activos | Estado |", "|---|---|---|"]
    for pid, _nombre in sorted((p[0], p[3]) for p in d["processes"]):
        n_vec = len(vecinos.get(pid, ()))
        estado = "dentro del límite" if n_vec <= 8 else "EXCEDIDO (deuda DEUDA-H12 declarada)"
        L.append(f"| {pid} | {n_vec} | {estado} |")
    L.append("")
    # Reglas de integridad (H10: los códigos del diccionario viven en criteria)
    L += ["## Reglas de integridad del diccionario", "",
          "| Código | Criterio | Cotejo |", "|---|---|---|"]
    for code, dec, crit, sev, cotejo in d["criteria"]:
        if code.startswith(("DICT_", "STORE_", "FIGURE_", "PROCESS_")):
            L.append(f"| `{code}` | {crit} | {cotejo} |")
    L.append("")
    return "\n".join(L) + "\n"


# ─────────────────────────── fuentes Mermaid ───────────────────────────

def mermaid_nivel(d, nivel):
    procs = {p[0]: p[3] for p in d["processes"]}
    stores = {s[0]: s[1] for s in d["stores"]}
    entidades = _indice_entidades(d)
    nodos = set()
    aristas = []
    for n, e, o, dest in d["labels"]:
        if n != nivel:
            continue
        nodos.add(o)
        nodos.add(dest)
        aristas.append((o, e, dest))
    L = [MERMAID_INIT, "flowchart TB"]
    for nodo in sorted(nodos):
        if nodo in NOMBRES_C:
            L.append(f'    {nodo.split("/")[1]}[("{NOMBRES_C[nodo]}")]')
        elif nodo in procs:
            L.append(f'    {nid_mermaid(nodo)}["{procs[nodo]}"]')
        elif nodo in stores:
            L.append(f'    {nid_mermaid(nodo)}[("{stores[nodo]}")]')
        elif nodo in entidades:
            L.append(f'    {nid_mermaid(nodo)}(["{entidades[nodo][1]}"])')
    L.append("")
    for o, e, dest in aristas:
        oo = o.split("/")[1] if o in NOMBRES_C else nid_mermaid(o)
        dd = dest.split("/")[1] if dest in NOMBRES_C else nid_mermaid(dest)
        L.append(f'    {oo} -->|"{e}"| {dd}')
    L += ["",
          "    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px",
          "    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px",
          "    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px"]
    clases = {"proc": [], "store": [], "ent": []}
    for nodo in sorted(nodos):
        disp = nodo.split("/")[1] if nodo in NOMBRES_C else nid_mermaid(nodo)
        if nodo in NOMBRES_C or nodo in stores:
            clases["store"].append(disp)
        elif nodo in procs or (nodo in entidades and entidades[nodo][0] == "rol"):
            clases["proc"].append(disp)
        else:
            clases["ent"].append(disp)
    for k, v in clases.items():
        if v:
            L.append(f"    class {','.join(v)} {k};")
    return "\n".join(L) + "\n"


def nid_mermaid(nodo):
    """F22-Q-V8.3 (N-8 · séptima ronda): el identificador mermaid es UNO solo
    en declaración, arista y class. Cualquier id con '-' se normaliza aquí
    (D-STOCK → D_STOCK) y TODA emisión de nodos pasa por esta función —
    declarar con el id crudo producía nodos fantasma (declarado sin aristas).
    0 fantasmas: cada id declarado == id usado en arista == id en class."""
    return "".join(ch if ch.isalnum() else "_" for ch in nodo)


def mermaid_er(conn):
    """ER del SSoT generado desde el schema real (PRAGMA table_info + foreign_key_list)."""
    tablas = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    L = [MERMAID_INIT, "erDiagram"]
    relaciones = []
    for t in tablas:
        cols = conn.execute(f"PRAGMA table_info({t})").fetchall()
        if not cols:
            continue
        L.append(f"  {t} {{")
        for _cid, nombre, tipo, notnull, dflt, pk in cols:
            tipo_m = {"TEXT": "string", "INTEGER": "int"}.get(tipo.upper(), "string")
            marca = " PK" if pk else ""
            L.append(f"    {tipo_m} {nombre}{marca}")
        L.append("  }")
        for fk in conn.execute(f"PRAGMA foreign_key_list({t})"):
            relaciones.append(f"  {fk[2]} ||--o{{ {t} : \"{fk[3]} -> {fk[4]}\"")
    L.append("")
    vistas_rel = [r for r in relaciones]
    L += vistas_rel
    return "\n".join(L) + "\n"


# ─────────────────────────── doc de la DB + README ───────────────────────────

def vista_db(conn, d):
    diarios = _contadores_diarios(conn)
    L = ["# TGD — La Base SSoT: esquema y reglas (TGD 07)",
         "",
         "> Este documento describe `tgd_core.db`, la fuente única de verdad del Taller 3.0. "
         "Se genera desde la propia base (ADR-010): el esquema se lee con PRAGMA, no se recuerda de memoria.",
         ">",
         f"> GLOBAL_STATE_HASH: `{d['hash']}`",
         "",
         "## El paradigma",
         "",
         "Los documentos estáticos fracasaron como fuente de verdad: la tríada 2.0 declaró "
         "'65 etiquetas cotejadas, cero defectos' con 64 entradas en su diccionario, y ningún "
         "lector de PDF podía darse cuenta. En el Taller 3.0 la dirección se invierte: la base "
         "relacional es la verdad y los documentos son vistas regeneradas por script. La IA ya "
         "no mantiene la coherencia; el motor (DB + scripts) la produce y la exige.",
         "",
         "## Reglas del SSoT (ADR-010)",
         "",
         "1. **Nadie edita una vista** (`VIEW_EDITED_BY_HAND`): PDFs, Markdown y .mermaid se regeneran con `tgd_generate_views.py`.",
         "2. **Lectura solo por Truth-MCP** (`VIEW_READ_FROM_PDF`): los agentes leen la DB, jamás los PDFs.",
         "3. **Escritura solo por transacción atómica** (`tgd_apply_change.py`): o se hace todo, o no se hace nada; una FK rota aborta el conjunto completo.",
         "4. **Hash de estado** (`STATE_OUTDATED`): todo guardado cita el `GLOBAL_STATE_HASH` que el agente vio; si la base cambió, el guardado se rechaza.",
         "5. **Event sourcing** (`DELETE_PHYSICAL`): prohibido el DELETE físico en tablas gobernadas; los registros decaen a `deprecated`/`retired` con motivo en la fila.",
         "6. **Blast radius determinista**: la tabla `dependencies` sabe exactamente qué se rompe si cambias un id; el flujo de Impacto y Adaptación (PDR-011) la consulta antes de tocar nada.",
         "7. **WAL + Repository** (ADR-009/ADR-015): un escritor por sesión, muchos lectores. Los scripts de solo lectura (tgd_dict_check.py, tgd_manifest.py, tgd_contract_scan.py --verificar y el cotejo del validador) abren con `PRAGMA query_only`; los escritores designados abren sesión con token TX_OWNER `nonce:HMAC-SHA256`, y el guard total — 18 tablas × 3 disparadores — aborta el SQL directo con `IMPACT_FLOW_BYPASSED` (H02, NEW-01).",
         "8. **Manifiesto firmado** (ADR-015): `STATE_MANIFEST.json` lleva firma HMAC-SHA256; el validador comprueba la firma ANTES de leer cualquier ancla y luego coteja hash de estado, sello `PRAGMA application_id`, inventario de disparadores, contratos del motor, vistas y diario de changesets. Adulterar la base sin re-firmar es ROJO (NEW-02).",
         "",
         "## Esquema — tablas y columnas",
         ""]
    tablas = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    proposito = {
        "ssot_meta": "metadatos del SSoT (versión, hash global publicado, fundación)",
        "decisions": "Nivel 1 completo: ADRs y PDRs con plantilla canónica (ADR-001)",
        "criteria": "criterios verificables con código estable, por decisión",
        "processes": "procesos del DFD por nivel (P1–P9, P2.x, P6.x, P4.x)",
        "stores": "almacenes D1–D9 y particiones de D4, con escritor único",
        "elements": "átomos del diccionario §7 (estado active/deprecated/retired)",
        "store_records": "registros de almacén §9 con su composición gramatical",
        "domain_literals": "alfabetos cerrados de literales de dominio",
        "flows": "entradas del diccionario por nivel (etiqueta + composición + ruta)",
        "figure_labels": "etiquetas dibujadas en las figuras (el cotejo contra flows caza DICT_FLOW_MISSING/DICT_DRIFT)",
        "dependencies": "grafo de impacto: aristas tipadas autoriza/implementa/valida/afecta/deriva; decaen con estado/motivo (event sourcing, ADR-015), jamás DELETE físico",
        "contracts": "contratos por archivo generados por AST (ADR-003, F09)",
        "changesets": "diario de transacciones: aplicadas (hash antes→después) y abortadas",
        "defect_log": "diario del juez: cada observación ROJO/VERDE de cada validación",
        "views": "registro de vistas publicadas con su sha256 (doble verificación)",
    }
    for t in tablas:
        cols = conn.execute(f"PRAGMA table_info({t})").fetchall()
        # H09: los contadores de los DIARIOS se calculan en tiempo real
        if t in ("changesets", "defect_log", "views", "changeset_outcome"):
            n = diarios[t]
            nota = {"changesets": "transacciones aplicadas y abortadas (diario)",
                    "defect_log": "observaciones del juez (diario; crece con cada validación)",
                    "views": "publicaciones de vistas por ruta canónica",
                    "changeset_outcome": "denominador de telemetría Fase 8: una fila por "
                                         "changeset cerrado, con o sin consulta de memoria "
                                         "(ADR-019; diario del juez)"}[t]
            L += [f"### `{t}` — {n} fila(s) al render de esta vista", "",
                  f"{nota}. Contador vivo recalculado en el instante del render (H09), "
                  "no congelado en un estado anterior a la publicación.", ""]
            continue
        n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        L += [f"### `{t}` — {n} fila(s)", "",
              f"{proposito.get(t, '')}", "",
              "| Columna | Tipo | Clave |", "|---|---|---|"]
        for _cid, nombre, tipo, _nn, _dflt, pk in cols:
            L.append(f"| {nombre} | {tipo} | {'PK' if pk else '—'} |")
        L.append("")
    L += ["## Diagrama entidad-relación", "",
          "```mermaid", mermaid_er(conn), "```", "",
          "## Grafo de dependencias (blast radius)", "",
          "| Origen | Destino | Arista | Estado |", "|---|---|---|---|"]
    for o, dest, ta, estado, motivo in d["dependencies"]:
        nota = f" — deprecada: {motivo}" if estado == "deprecated" else ""
        L.append(f"| {o} | {dest} | {ta} | {estado}{nota} |")
    if d.get("entities"):
        L += ["", "## Entidades del sistema (registro de identidades, ADR-012)", "",
              "| Id | Tipo | Nombre | Descripción | Ref |", "|---|---|---|---|---|"]
        for eid, kind, name, desc, _h, ref in d["entities"]:
            L.append(f"| {eid} | {kind} | {name} | {desc or ''} | {ref or ''} |")
    if d.get("debts"):
        L += ["", "## Deudas declaradas (PDR-007)", "",
              "| Id | Hallazgo | Categoría | Motivo | Fecha | Plazo | Estado |",
              "|---|---|---|---|---|---|---|"]
        for did, hall, cat, mot, fecha, plazo, est in d["debts"]:
            L.append(f"| {did} | {hall} | {cat} | {mot} | {fecha} | {plazo or '—'} | {est} |")
    L += ["", "## Diario de transacciones (event sourcing)", "",
          "| # | Motivo | Cambios | Estado | Hash antes → después |", "|---|---|---|---|---|"]
    for cid, ts, motivo, h0, h1, n, estado in d["changesets"]:
        L.append(f"| {cid} | {motivo} | {n} | {estado} | `{h0[:10]}… → {h1[:10]}…` |")
    L += ["",
          f"Contadores al render: changesets **{diarios['changesets']}** · defect_log "
          f"**{diarios['defect_log']}** · views **{diarios['views']}** · "
          f"changeset_outcome **{diarios['changeset_outcome']}** (recalculados en "
          "tiempo real; las corridas de aceptación posteriores añaden filas al diario "
          "del juez, que está fuera del hash de estado).", ""]
    return "\n".join(L) + "\n"


def vista_readme(d):
    L = ["# TGD — Taller de Arquitectura Gobernada por Documentos (3.0)",
         "",
         "> README dinámico: lo regenera P9 (Generador de README) desde el SSoT tras cada "
         "cambio estructural (PDR-005). No se escribe a mano ni envejece.",
         ">",
         f"> GLOBAL_STATE_HASH: `{d['hash']}`",
         "",
         "El taller se gobierna por una fuente única de verdad relacional (`tgd_core.db`, "
         "ADR-010). La tríada documental, el README y los diagramas son vistas regeneradas "
         "por script; la coherencia no se declara, se calcula.",
         "",
         "## Estado del sistema", "",
         f"- Decisiones Nivel 1: **{len(d['decisions'])}** "
         f"({sum(1 for r in d['decisions'] if r[1]=='arquitectura')} ADRs · "
         f"{sum(1 for r in d['decisions'] if r[1]=='proceso')} PDRs)",
         f"- Criterios verificables con código estable: **{len(d['criteria'])}**",
         f"- Procesos en el DFD: **{len(d['processes'])}** · Almacenes D1–D9: **{len(d['stores'])}**",
         f"- Flujos activos (rutas): **{len(d['flows'])}** · "
         f"Átomos del diccionario: **{len(d['elements'])}**",
         f"- Contratos de código vigentes: **{len(d['contracts'])}** (generados por AST)",
         "",
         "## El motor (scripts con contrato, F09)", "",
         "| Script | Símbolos | Conexiones | Autoriza (Nivel 1) |", "|---|---|---|---|"]
    for (ruta, _lt, _le, _lf, simb, conex, refs, _v, _h, gen, _ts) in d["contracts"]:
        n_simb = len([s for s in simb.split("\n") if s.strip()])
        n_con = len([s for s in conex.split("\n") if s.strip()])
        L.append(f"| `{os.path.basename(ruta)}` | {n_simb} | {n_con} | {refs or '—'} |")
    L += ["",
          "## Cómo se opera", "",
          "```bash",
          "python3 tgd_init.py            # (una sola vez) siembra el estado original",
          "python3 tgd_validate.py        # auditoría: 18 hallazgos + 5 filtros DFD + H01-H08 + NEW-01/NEW-02",
          "python3 tgd_dict_check.py      # diccionario contra figuras y átomos",
          "python3 tgd_apply_change.py --demo-rollback   # prueba adversarial de atomicidad",
          "python3 tgd_amend.py <spec.json>              # enmienda tipada: LA puerta de cambio",
          "python3 tgd_contract_scan.py --verificar      # contract-first: caza CONTRACT_DRIFT",
          "python3 tgd_generate_views.py  # regenera la tríada, mermaid, doc de la DB y este README",
          "python3 tgd_generate_project_docs.py --decision <ID> \\",
          "                                    [--slug SLUG] [--specs DIR] [--evidencia DIR]  # expediente de proyecto desde el SSoT",
          "python3 tgd_manifest.py --publicar  # publica y FIRMA STATE_MANIFEST.json (HMAC, ADR-015); --verificar comprueba sin escribir",
          "python3 tgd_package.py         # pruebas activas + manifiesto del paquete + zip de auditoría",
          "```",
          "",
          "## Límites y alcance (ADR-014)", "",
          "El taller es una base de gobierno documental — SSoT, validación determinista y "
          "evidencia verificable, reutilizable para cualquier proyecto de software — y su "
          "alcance termina ahí. Lo que NO es (criptografía real con gestión de claves, "
          "runtime vivo de tests, gestor de infraestructura, árbitro de semántica, fortaleza "
          "frente al dueño del sistema de archivos) está declarado en el propio SSoT:",
          ""]
    adr14 = next((r for r in d["decisions"] if r[0] == "ADR-014"), None)
    if adr14:
        L.append(adr14[5])
        L.append("")
    L += ["## Dónde está la verdad", "",
          "- **Verdad:** `02_Base_Datos/tgd_core.db` (tablas gobernadas; ver `03_Documentacion_Vistas/TGD_07_SSoT_DB.md`).",
          "- **Vistas:** `03_Documentacion_Vistas/` (TGD_01 ADRs, TGD_02 PDRs, TGD_03 DFDs + `mermaid/`, TGD_07 doc de la base).",
          "- **Ancla del paquete:** `02_Base_Datos/STATE_MANIFEST.json`, firmado con HMAC-SHA256 (ADR-015).",
          "- **Lectura de agentes:** únicamente por Truth-MCP (ADR-011).",
          ""]
    return "\n".join(L) + "\n"


# ─────────────────────────── orquestación ───────────────────────────



def mermaid_nivel_go(d, nivel, titulo):
    """V8 (ADR-064): nivel 4 gobernanza (decisiones→criteria→checks) y
    nivel 5 linaje (tres linajes e hijos) — desde labels."""
    procs = {p[0]: p[3] for p in d["processes"]}
    nodos, aristas = set(), []
    for n, e, o, dest in d["labels"]:
        if n != nivel:
            continue
        nodos.add(o); nodos.add(dest); aristas.append((o, e, dest))
    L = [MERMAID_INIT, "flowchart TB", f"%% {titulo} — nivel {nivel} (V8 ADR-064)"]
    for nodo in sorted(nodos):
        L.append(f'    {nid_mermaid(nodo)}["{nodo[:34]}"]')
    for o, e, dest in sorted(aristas):
        L.append(f'    {nid_mermaid(o)} -->|{e}| {nid_mermaid(dest)}')
    for nodo in sorted(nodos & set(procs)):
        L.append(f'    style {nid_mermaid(nodo)} fill:#f9f,stroke:#333')
    return "\n".join(L) + "\n"


def mermaid_mapa_capacidades(d):
    """V8 (ADR-064): stores + processes por dominio, desde la BD."""
    L = [MERMAID_INIT, "flowchart LR", "%% Mapa de capacidades (V8 ADR-064)"]
    doms = {}
    for s in d["stores"]:
        doms.setdefault(str(s[2] if len(s) > 2 else "sin_dominio"), []).append(str(s[0]))
    for pr in d["processes"]:
        doms.setdefault(str(pr[2] if len(pr) > 2 else "sin_dominio"), []).append(str(pr[0]))
    for dom in sorted(doms):
        L.append(f'    subgraph {nid_mermaid(dom)}["{dom}"]')
        for n in sorted(doms[dom]):
            L.append(f'        {nid_mermaid(n)}["{str(n)[:30]}"]')
        L.append("    end")
    return "\n".join(L) + "\n"


def mermaid_mapa_deudas(conn):
    """V8 (ADR-064): deudas por categoría y estado, desde la BD."""
    filas = conn.execute(
        "SELECT categoria, estado, COUNT(*) FROM debts GROUP BY categoria, estado "
        "ORDER BY categoria, estado").fetchall()
    L = [MERMAID_INIT, "flowchart TB", "%% Mapa de deudas (V8 ADR-064)"]
    L.append('    D("deudas — ' + str(sum(f[2] for f in filas)) + ' totales")')
    for cat, est, n in filas:
        L.append(f'    {nid_mermaid(cat + "_" + est)}["{cat} · {est}: {n}"]')
        L.append(f'    D --> {nid_mermaid(cat + "_" + est)}')
    return "\n".join(L) + "\n"


def mermaid_mapa_patrones(conn):
    """V8 (ADR-064): patrones por estado (Wilson en el acta, no aquí), desde la BD."""
    filas = conn.execute(
        "SELECT estado, COUNT(*) FROM system_patterns GROUP BY estado ORDER BY estado").fetchall()
    L = [MERMAID_INIT, "flowchart TB", "%% Mapa de patrones (V8 ADR-064)"]
    L.append('    P("system_patterns — ' + str(sum(f[1] for f in filas)) + '")')
    for est, n in filas:
        L.append(f'    {nid_mermaid("pat_" + est)}["{est}: {n}"]')
        L.append(f'    P --> {nid_mermaid("pat_" + est)}')
    return "\n".join(L) + "\n"


def mermaid_flujo_puerta(conn):
    """V8 (ADR-064): el ciclo G0→G6 como flujo con las tareas V8, desde la BD."""
    n = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE fase LIKE 'F22-Q-V8%'").fetchone()[0]
    r = conn.execute(
        "SELECT COUNT(*) FROM audit_reasoning x JOIN audit_findings f "
        "ON x.finding_id=f.finding_id WHERE f.objetivo LIKE '%F22-Q-V8%'").fetchone()[0]
    L = [MERMAID_INIT, "flowchart TB", "%% Flujo de la puerta G0→G6 (V8 ADR-064)"]
    pasos = ["G0 medir", "G1 sandbox2", "G2 plan", "G3 puerta", "G4 revision", "G5 correccion", "G6 certeza"]
    for i, p in enumerate(pasos):
        L.append(f'    G{i}["{p}"]')
    for i in range(6):
        L.append(f'    G{i} --> G{i+1}')
    L.append(f'    T["tareas V8: {n} · razonamientos: {r}"]')
    L.append("    G6 --> T")
    return "\n".join(L) + "\n"


def generar_contenidos(conn):
    d = cargar(conn)
    out = {
        "TGD_01_ADRs.md": vista_registros(d, "arquitectura", "Registros de Decisión de Arquitectura", "ADR"),
        "TGD_02_PDRs.md": vista_registros(d, "proceso", "Registros de Decisión de Proceso y Producto", "PDR"),
        "TGD_03_DFDs.md": vista_dfds(d),
        "TGD_07_SSoT_DB.md": vista_db(conn, d),
        "README.md": vista_readme(d),
        "mermaid/nivel0.mmd": mermaid_nivel(d, 0),
        "mermaid/nivel1.mmd": mermaid_nivel(d, 1),
        "mermaid/nivel2.mmd": mermaid_nivel(d, 2),
        "mermaid/nivel3.mmd": mermaid_nivel(d, 3),
        "mermaid/er_ssot.mmd": mermaid_er(conn),
        "mermaid/nivel4_gobernanza.mmd": mermaid_nivel_go(d, 4, "Gobernanza"),
        "mermaid/nivel5_linaje.mmd": mermaid_nivel_go(d, 5, "Linaje"),
        "mermaid/mapa_capacidades.mmd": mermaid_mapa_capacidades(d),
        "mermaid/mapa_deudas.mmd": mermaid_mapa_deudas(conn),
        "mermaid/mapa_patrones.mmd": mermaid_mapa_patrones(conn),
        "mermaid/flujo_puerta.mmd": mermaid_flujo_puerta(conn),
    }
    # Fase 6 (NEW-C, fail-closed): el conjunto regenerable ES el conjunto canónico
    # declarado en tgd_common.VISTAS_CANONICAS. Si alguien añade o quita una
    # vista aquí sin actualizar el motor (guard de la puerta incluido), la
    # generación aborta en lugar de publicar un conjunto divergente.
    if set(out) != set(C.VISTAS_CANONICAS):
        raise RuntimeError(
            "RUTA_CANONICA_DRIFT: generar_contenidos difiere de tgd_common.VISTAS_CANONICAS "
            "en " + ", ".join(sorted(set(out) ^ set(C.VISTAS_CANONICAS)))
            + " — actualizar ambos en la misma enmienda (ADR-015 (7), biyección NEW-C)")
    return out


def main():
    conn = C.connect()
    # Fase 7.5 (NEW-H — Oleada D): PRIMERO se registra la publicación y DESPUÉS
    # se renderiza. En v6 el render contaba las filas de views ANTES del propio
    # INSERT del registro: el contador del disco quedaba siempre atrasado
    # respecto del vivo y la amnistía aritmética (igualdad EXACTA) rehusaba la
    # primera publicación con STALE_PUBLICATION — exactamente en el caso de uso
    # (primer onboarding) para el que la Fase F existía. Ahora el render nace
    # con los contadores ya incluyendo ESTA publicación: UNA corrida publica.
    # Fase 12 (A11-H05): ventana DDL explícita para el índice del registro.
    C._DDL_PERMITIDO += 1
    try:
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_views_ruta ON views(ruta)")
    finally:
        C._DDL_PERMITIDO -= 1
    conn.execute("BEGIN IMMEDIATE")
    try:
        conn.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'",
                     (C.nuevo_token_tx(),))
        for rel in sorted(C.VISTAS_CANONICAS):
            ruta = os.path.join(VISTAS, rel)
            conn.execute("INSERT OR REPLACE INTO views (ruta, sha256, ts) "
                         "VALUES (?, '', datetime('now'))",
                         (C.canon(os.path.relpath(ruta, os.path.dirname(C.DB_PATH))),))
        conn.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
        conn.commit()
    except Exception as exc:
        conn.rollback()
        print(f"[VIEWS][ROLLBACK] {exc}")
        C.checkpoint_cerrado(conn)
        sys.exit(1)
    contenidos = generar_contenidos(conn)
    os.makedirs(MERMAID, exist_ok=True)
    # 1) escribir
    for rel, texto in contenidos.items():
        ruta = os.path.join(VISTAS, rel)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
    # 2) determinismo: regenerar y comparar byte a byte (las vistas son funciones puras de la DB)
    segunda = generar_contenidos(conn)
    deterministas = [rel for rel in contenidos if contenidos[rel] == segunda[rel]]
    print(f"[VIEWS] {len(contenidos)} vistas regeneradas desde el SSoT en {VISTAS}")
    for rel in contenidos:
        ruta = os.path.join(VISTAS, rel)
        print(f"   [VISTA] {rel:24s} {len(contenidos[rel]):6d} B  sha256 {C.file_sha256(ruta)[:16]}…")
    if len(deterministas) == len(contenidos):
        print(f"[VIEWS] DETERMINISMO: las {len(contenidos)} vistas son funciones puras de la DB "
              f"(regeneradas dos veces, byte a byte idénticas).")
    else:
        print(f"[VIEWS] ROJO: {len(contenidos) - len(deterministas)} vista(s) NO deterministas: "
              + ", ".join(r for r in contenidos if r not in deterministas))
        C.checkpoint_cerrado(conn)
        sys.exit(1)
    # 3) completar el sha de cada publicación registrada en (0): el registro
    # existía con sha pendiente; ahora el archivo renderizado existe y se ancla
    # su hash real. H09: la publicación NO genera changeset — no muta estado
    # gobernado. Guard total (ADR-015): sesión de motor con token TX_OWNER.
    conn.execute("BEGIN IMMEDIATE")
    try:
        conn.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'",
                     (C.nuevo_token_tx(),))
        for rel in contenidos:
            ruta = os.path.join(VISTAS, rel)
            conn.execute("UPDATE views SET sha256=? WHERE ruta=?",
                         (C.file_sha256(ruta), C.canon(os.path.relpath(ruta, os.path.dirname(C.DB_PATH)))))
        conn.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
        conn.commit()
        print(f"[VIEWS] publicación registrada ANTES del render y anclada ({len(contenidos)} "
              "rutas con sha256; una sola corrida — NEW-H cerrado, H09: contadores vivos).")
    except Exception as exc:
        conn.rollback()
        print(f"[VIEWS][ROLLBACK] {exc}")
        C.checkpoint_cerrado(conn)
        sys.exit(1)
    C.checkpoint_cerrado(conn)


if __name__ == "__main__":
    main()

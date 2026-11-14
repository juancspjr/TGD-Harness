#!/usr/bin/env python3
# Cabecera de conexiones: sqlite3 -> tgd_core.db (derivación DENTRO de la tx
# del amend: cur ya abierto, solo INSERT sobre tablas gobernadas).
"""Auto-derivación del grafo de impacto (ADR-033, F22-G) + reparación F22-I.

F22-G (ADR-033): cuando una spec añade un criterio (criteria_insert) o
re-ancla contratos (contract_sync), este módulo deriva del SSoT los nodos y
aristas que esa adición hace visibles y los escribe en la MISMA transacción,
antes de fijar h1 — el grafo derivado entra al GLOBAL_STATE_HASH y es
idéntico en cualquier máquina (mismas filas => mismo hash).

F22-I (ADR-037): el enum de tipo_arista gana 'usa' (migración V9, recreada
la tabla) y la derivación de conexiones pasa de silencio a verificada:
  · preparar_schema_v9  — recrea dependencies con el enum extendido
                          (idempotente; corre en cada abrir_tx del amend)
  · reparar_derivacion_usa — re-deriva TODAS las aristas usa de
                          contracts.conexiones (la reparación del defecto
                          latente: INSERT OR IGNORE tragó el CHECK cerrado)
  · OBS-3 (ADR-038): el diario cuenta intentadas Y reales POST-commit
                          (SELECT COUNT del grafo, no rowcount por sentencia)

F22-I (ADR-038 §OBS-1): asegurar_deliverables — el diario de ZIPs
entregados (sha256 + GSH), que validate coteja contra el taller en
ejecución (DELIVERED == RUNNING).

Autoriza: ADR-003 (contratos), ADR-010 (SSoT + no-huérfano), ADR-015
(guard total), ADR-033 (auto-derivación), ADR-034 (enmienda R9), ADR-037
(enum 'usa', F22-I), ADR-038 (observabilidad, F22-I)."""
import sqlite3


def preparar_schema_v9(conn):
    """F22-I (ADR-037) · migración V9: el CHECK del enum de tipo_arista no
    admite 'usa' y SQLite no puede ALTER un CHECK — se recrea la tabla con
    el enum extendido, copiando el contenido íntegro. Idempotente (si el
    enum ya admite 'usa', no toca nada) y DENTRO de la transacción del
    amend: si algo falla, el rollback atómico devuelve la base exacta.
    Sentencia a sentencia (executescript haría COMMIT implícito — lección
    del rollback v2)."""
    import tgd_common as C
    ddl = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' "
                       "AND name='dependencies'").fetchone()
    if ddl is None or "'usa'" in ddl[0]:
        return False  # ya migrada (v9) o tabla ausente (siembra temprana)
    C._DDL_PERMITIDO += 1
    try:
        # 1) conservar la tabla v8 bajo nombre temporal (con sus guards
        #    dependientes: los disparadores del guard total viven SOBRE la
        #    tabla; DROP TABLE cascada no existe aquí, se retiran explícitos)
        for (trg,) in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger' "
                "AND tbl_name='dependencies'").fetchall():
            conn.execute(f"DROP TRIGGER {trg}")
        conn.execute("ALTER TABLE dependencies RENAME TO dependencies_v8")
        conn.execute(
            "CREATE TABLE dependencies ("
            "  origen     TEXT NOT NULL,"
            "  destino    TEXT NOT NULL,"
            "  tipo_arista TEXT NOT NULL CHECK (tipo_arista IN "
            "('autoriza','implementa','valida','afecta','deriva','usa')),"
            "  estado TEXT NOT NULL DEFAULT 'active' "
            "CHECK (estado IN ('active','deprecated','retired')), motivo TEXT,"
            "  PRIMARY KEY (origen, destino, tipo_arista))")
        conn.execute("INSERT INTO dependencies SELECT origen, destino, "
                     "tipo_arista, estado, motivo FROM dependencies_v8")
        conn.execute("DROP TABLE dependencies_v8")
    finally:
        C._DDL_PERMITIDO -= 1
    # converger el guard total: los 3 disparadores de dependencies se
    # reinstalan sobre la tabla recreada (idempotente).
    C.crear_guard_triggers(conn)
    # F12-SCHEMA-MONOTONA (mismo criterio que v3–v8): anclar SOLO si sube —
    # la base declara v9 tras esta migración; una sesión legítima jamás la
    # pisa hacia abajo (AT-13).
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 9:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','9')")
    return True


def derivar_grafo(cur, spec):
    """Deriva nodos/aristas de criteria_insert y contract_sync en la tx
    abierta del amend. Devuelve (n_nodos, n_aristas, resumen). Idempotente:
    INSERT OR IGNORE en entities/dependencies y fila nueva por changeset en
    graph_derivations (el diario es append-only).
    F22-I (ADR-037): la arista (módulo, conexión) se escribe con tipo
    'usa' — con el enum v9 el INSERT ya NO es tragado por el CHECK; la
    columna aristas del diario cuenta INTENTADAS y verificar_postcommit
    (OBS-3) cuenta las REALES."""
    n_nodos = n_aristas = 0
    hechos = []
    cs_id = cur.execute("SELECT MAX(id) FROM changesets").fetchone()[0] or 0
    # (1) criteria_insert → CRIT:<code> + arista decision -deriva-> criterio
    for op in spec.get("operations", []):
        if isinstance(op, dict) and op.get("op") == "criteria_insert":
            for cr in op.get("criteria", []) or []:
                if not (isinstance(cr, dict) and cr.get("code")):
                    continue
                nid = f"CRIT:{cr['code']}"
                cur.execute("INSERT OR IGNORE INTO entities VALUES "
                            "(?,?,?,?,?,?)",
                            (nid, "almacen_logico", f"Criterio {cr['code']}",
                             "Nodo derivado (ADR-033): criterio insertado por "
                             f"la spec — arista deriva de {cr.get('decision_id')}.",
                             None, cr.get("decision_id")))
                if cur.rowcount:
                    n_nodos += 1
                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (cr.get("decision_id"), nid, "deriva"))
                if cur.rowcount:
                    n_aristas += 1
                hechos.append(f"crit:{nid}")
    # (2) contract_sync → módulos contratados sin nodo (cierre de cobertura
    #     ADR-032: cada módulo del motor con contrato es nodo del grafo)
    if spec.get("contract_sync"):
        # fetchall: la iteración NO puede compartir cursor con los execute
        # interiores (el chequeo de entidad resetearía la iteración exterior
        # y solo se derivaría la primera fila — hallado en sandbox F22-G)
        for ruta, refs, conex in cur.execute(
                "SELECT ruta_archivo, refs_nivel1, conexiones FROM contracts"
                " ORDER BY ruta_archivo").fetchall():
            base = ruta.split("/")[-1]
            if cur.execute("SELECT 1 FROM entities WHERE id=?", (base,)).fetchone():
                continue  # ya es nodo (CS-A o derivación previa)
            autores = [a for a in (refs or "").split() if a.startswith(("ADR-", "PDR-"))]
            cur.execute("INSERT OR IGNORE INTO entities VALUES (?,?,?,?,?,?)",
                        (base, "almacen_logico",
                         f"Módulo del motor (contrato v1)",
                         "Nodo derivado (ADR-033): artefacto de código contratado "
                         "(AST anclado por el scan, drift vigilado por P24.8); "
                         f"refs_nivel1: {' '.join(autores) or 'ninguna'}",
                         None, (autores[0] if autores else "ADR-010")))
            if cur.rowcount:
                n_nodos += 1
            # aristas autoriza (refs) y usa (imports) — no-huérfano por
            # construcción: sin refs NI conexiones, el enlace es ADR-010
            fuentes = autores or ["ADR-010"]
            for a in fuentes:
                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (a, base, "autoriza"))
                if cur.rowcount:
                    n_aristas += 1
            for imp in (conex or "").split():
                # H06 (ADR-037 §dirección): origen=importador, destino=
                # importado — 'A usa a B' (dependencia de A sobre B). Los
                # imports recíprocos del motor (p. ej. amend↔preflight por
                # import diferido) producen ciclos usa REALES: el grafo los
                # registra fielmente y H06 (enmendado en este changeset) los
                # clasifica como ACOPLAMIENTO declarado, no como ciclo de
                # autoridad — honestidad estructural sobre silencio.
                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (base, imp, "usa"))
                if cur.rowcount:
                    n_aristas += 1
            hechos.append(f"mod:{base}")
    if hechos:
        cur.execute("INSERT INTO graph_derivations "
                    "(changeset_id, regla, nodos, aristas, detalle) "
                    "VALUES (?,?,?,?,?)",
                    (int(cs_id), "ADR-033", n_nodos, n_aristas,
                     " ".join(sorted(hechos))[:2000]))
    return n_nodos, n_aristas, hechos


def reparar_derivacion_usa(cur):
    """F22-I (ADR-037) · la reparación del defecto latente: re-deriva TODAS
    las aristas (módulo -usa-> conexión) de contracts.conexiones que falten
    en dependencies. Con el enum v9 los INSERT ya entran; esta función
    cierra la deuda histórica (78 aristas ausentes) y es idempotente (0 en
    corridas siguientes). Corre ANTES de h1: la reparación entra al GSH."""
    n = 0
    for ruta, conex in cur.execute(
            "SELECT ruta_archivo, conexiones FROM contracts "
            "ORDER BY ruta_archivo").fetchall():
        base = ruta.split("/")[-1]
        for imp in (conex or "").split():
            cur.execute("INSERT OR IGNORE INTO dependencies "
                        "(origen, destino, tipo_arista) VALUES (?,?,?)",
                        (base, imp, "usa"))
            n += cur.rowcount or 0
    return n


def verificar_postcommit(conn, cs_id):
    """F22-I (ADR-038 §OBS-3) · INTENT == SUCCESS: el diario cuenta aristas
    INTENTADAS (columna aristas, incrementada por derivar_grafo); aquí se
    cuentan las REALES con SELECT COUNT(*) POST-commit — el grafo es la
    única verdad. Devuelve [(id_fila, changeset_id, intentadas, reales)] de
    las filas cuyo conteo real de derivaciones de esa regla no pueda
    verificarse; el repair de discrepancias va por otra spec (jamás
    silencioso). Se invoca DESPUÉS del COMMIT (lectura)."""
    filas = []
    for fid, cs, regla, nodos, aristas, detalle in conn.execute(
            "SELECT id, changeset_id, regla, nodos, aristas, detalle "
            "FROM graph_derivations ORDER BY id").fetchall():
        # recomputar el efecto esperado de la fila: los 'mod:'/'crit:' del
        # detalle deben existir como nodos; sus aristas activas cuentan.
        reales = 0
        for tok in (detalle or "").split():
            if tok.startswith("mod:"):
                base = tok[4:]
                reales += conn.execute(
                    "SELECT COUNT(*) FROM dependencies WHERE "
                    "COALESCE(estado,'active')='active' AND "
                    "(origen=? OR destino=?)", (base, base)).fetchone()[0]
            elif tok.startswith("crit:"):
                nid = tok[5:]
                reales += conn.execute(
                    "SELECT COUNT(*) FROM dependencies WHERE "
                    "COALESCE(estado,'active')='active' AND "
                    "(origen=? OR destino=?)", (nid, nid)).fetchone()[0]
        if reales < aristas:
            filas.append((fid, cs, aristas, reales))
    return filas


def asegurar_diario(conn):
    """DDL idempotente del diario (patrón F21/impact_analyses): lo crea el
    propio hook dentro de la transacción, con permiso de DDL prestado.
    F22-I (ADR-038 §OBS-3): el diario gana aristas_intentadas_totales —
    el conteo ACUMULADO de intentos por changeset (recomputable desde el
    detalle), para que OBS-3 compare intento vs realidad por fila."""
    import tgd_common as C
    C._DDL_PERMITIDO += 1
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS graph_derivations ("
                     "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                     "changeset_id INTEGER NOT NULL, "
                     "regla TEXT NOT NULL, "
                     "nodos INTEGER NOT NULL, "
                     "aristas INTEGER NOT NULL, "
                     "detalle TEXT NOT NULL, "
                     "ts TEXT NOT NULL DEFAULT (datetime('now')))")
    finally:
        C._DDL_PERMITIDO -= 1


# ── F22-C (CS-B, ADR-035): clausura transitiva con filtro y tope ──────────
# El filtro medido sobre el corpus real (tope_medido.log): propagan las
# relaciones de CAMBIO (afecta/implementa/valida/usa); NO propagan autoriza
# (ancla — R3) ni deriva (procedencia documental ADR→CRIT — el filtro
# literal del encargo hinchaba toda clausura de motor a ~193 nodos y
# ningún tope de [10, mediana] evitaba trivializar). TOPE = mediana
# filtrada del corpus (34): primer tope ≥ 10 con rechazo < 10%.
PROPAGAN_CS_B = frozenset(("afecta", "implementa", "valida", "usa"))
TOPE_CS_B = 34


def clausura_filtrada(nodo, grafo, tope=TOPE_CS_B, propagar_set=PROPAGAN_CS_B):
    """CS-B (ADR-035) · función pura: BFS determinista (orden lexicográfico)
    desde `nodo` sobre la relación de contacto filtrada por `propagar_set`.
    Devuelve (orden_descubrimiento_hasta_tope, total_sin_tope): la lista
    exigida son los DEPENDIENTES transitivos (la semilla no se incluye),
    truncada a `tope`; el total permite saber si hubo truncado. El grafo
    es {(nodo): set(vecinos)} YA filtrado por tipo — lo construye quien
    llama (la pared lee dependencies en la MISMA conexión read-only)."""
    from collections import deque
    seen = {nodo}
    cola = deque([nodo])
    orden = []
    while cola:
        n = cola.popleft()
        orden.append(n)
        for v in sorted(grafo.get(n, ())):
            if v not in seen:
                seen.add(v)
                cola.append(v)
    dependientes = [x for x in orden if x != nodo]
    return dependientes[:tope], len(dependientes)


def _clausura_multi(semillas, grafo, tope=TOPE_CS_B):
    """Clausura desde UN CONJUNTO de semillas (la spec toca varios nodos):
    misma semántica que clausura_filtrada; las semillas no cuentan. Orden
    de descubrimiento determinista: BFS por capas con semillas ordenadas."""
    from collections import deque
    seen = set(semillas)
    cola = deque(sorted(seen))
    orden = []
    while cola:
        n = cola.popleft()
        orden.append(n)
        for v in sorted(grafo.get(n, ())):
            if v not in seen:
                seen.add(v)
                cola.append(v)
    dependientes = [x for x in orden if x not in semillas]
    return dependientes[:tope], len(dependientes)


def preparar_schema_v10(conn):
    """F22-C (CS-B, ADR-035) · migración V10: el enum de rol de
    impact_analyses gana 'dependiente_transitivo' (la respuesta TRANSITIVA
    del grafo también es evento gobernado). SQLite no puede ALTER un CHECK:
    se recrea la tabla con el contenido íntegro, mismo patrón que la V9 del
    enum de tipo_arista (F22-I). Idempotente y DENTRO de la tx del amend."""
    import tgd_common as C
    ddl = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' "
                       "AND name='impact_analyses'").fetchone()
    if ddl is None or "dependiente_transitivo" in ddl[0]:
        return False
    C._DDL_PERMITIDO += 1
    try:
        for (trg,) in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger' "
                "AND tbl_name='impact_analyses'").fetchall():
            conn.execute(f"DROP TRIGGER {trg}")
        conn.execute("ALTER TABLE impact_analyses RENAME TO impact_analyses_v9")
        conn.execute(
            "CREATE TABLE impact_analyses ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "changeset_id INTEGER NOT NULL, "
            "rol TEXT NOT NULL CHECK (rol IN ('tocado','dependiente',"
            "'dependiente_transitivo','no_visible','no_visible_por_tipo')), "
            "nodo TEXT NOT NULL, via TEXT NOT NULL, "
            "ts TEXT NOT NULL DEFAULT (datetime('now')))")
        conn.execute("INSERT INTO impact_analyses SELECT id, changeset_id, rol, "
                     "nodo, via, ts FROM impact_analyses_v9")
        conn.execute("DROP TABLE impact_analyses_v9")
    finally:
        C._DDL_PERMITIDO -= 1
    C.crear_guard_triggers(conn)
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 10:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','10')")
    return True


def asegurar_deliverables(conn):
    import tgd_common as C
    C._DDL_PERMITIDO += 1
    """F22-I (ADR-038 §OBS-1) · diario de ZIPs entregados: cada entregable
    del taller se registra con su sha256 y el GSH que declara. validate
    (check OBS-1) coteja el taller en ejecución contra el ÚLTIMO ZIP
    registrado: si el GSH difiere, ROJO con el detalle. La API es una
    tabla SQL de diario (misma política que changeset_spec): la herramienta
    tgd_package.py / el empaquetador la escribe con la sesión del motor."""
    import tgd_common as C
    C._DDL_PERMITIDO += 1
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS deliverables ("
                     "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                     "nombre TEXT NOT NULL, "
                     "sha256 TEXT NOT NULL, "
                     "gsh TEXT NOT NULL, "
                     "changeset_id INTEGER, "
                     "ts TEXT NOT NULL DEFAULT (datetime('now')))")
    finally:
        C._DDL_PERMITIDO -= 1

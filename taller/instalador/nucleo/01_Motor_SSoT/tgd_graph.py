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


def nodos_registro(conn_ro):
    """F21-G1 (#1739): universo de impacto de deudas y ssot_meta. Se lee de
    las tablas (la verdad), no de una lista fabricada; la entidad del grafo
    se deriva en la misma tx de la enmienda (_derivar_registro)."""
    nodos = {}
    for (did,) in conn_ro.execute("SELECT id FROM debts"):
        nodos[did] = "debts"
    for (clave,) in conn_ro.execute("SELECT key FROM ssot_meta"):
        nodos["ssot_meta:" + clave] = "ssot_meta"
    return nodos


def marcar_registro(op, nodos, tocados):
    """F21-G1 (#1739): tipa debt_insert/debt_update/meta_set contra su nodo
    declarado. Devuelve True si la op era del registro (y por tanto no cae en
    no_visible_por_tipo). Un nodo nuevo se pre-declara en el universo: la
    misma enmienda lo crea como entidad."""
    nombre = op.get("op")
    ids = []
    if nombre == "debt_update" and op.get("id"):
        ids.append(op["id"])
    elif nombre == "debt_insert":
        for d in op.get("debts", []) or []:
            if isinstance(d, dict) and d.get("id"):
                ids.append(d["id"])
    elif nombre == "meta_set" and op.get("key"):
        ids.append("ssot_meta:" + op["key"])
    for nid in ids:
        nodos.setdefault(nid, "debts" if nombre != "meta_set" else "ssot_meta")
        tocados.setdefault(nid, "op:" + nombre)
    return bool(ids)


def marcar_supersede(op, tocados):
    """F22-Q-V45: tipa criteria_supersede contra los CRIT: viejo y nuevo."""
    for s in op.get("supersede", []) or []:
        if isinstance(s, dict):
            for c in (s.get("code"), s.get("by")):
                if c:
                    tocados.setdefault(f"CRIT:{c}", "op:criteria_supersede")


_REGLAS_REGISTRO = (
    ("REGISTRO:DEUDAS", "Registro de deudas gobernadas", "ADR-030",
     "Nodo de registro (ADR-033-REG): agrupa las deudas gobernadas para que "
     "cada una tenga procedencia en el grafo de impacto; no aporta autoridad "
     "semantica."),
    ("REGISTRO:SSOT_META", "Registro de metadatos de estado", "ADR-033",
     "Nodo de registro (ADR-033-REG): agrupa las claves de ssot_meta para que "
     "cada una tenga procedencia en el grafo de impacto; no aporta autoridad "
     "semantica."),
)


def _ref_decision(cur, did, _set=None):
    """FK-segura: la ref solo si la decisión existe en ESTA base. Una base
    recién fundada (hijo) no hereda el historial ADR del taller de origen:
    sin esto, derivar_grafo aborta por FK al primer amend en base fresca.
    Con _set (precargado por derivar_grafo) es pertenencia en memoria."""
    if _set is not None:
        return did if did in _set else None
    if did and cur.execute("SELECT 1 FROM decisions WHERE id=?", (did,)).fetchone():
        return did
    return None


def _derivar_registro(cur, _decids=None):
    """F21-G1 (#1739): las deudas y las claves de ssot_meta son nodos
    declarados del grafo. Cada una recibe una arista 'deriva' de su registro
    (ADR-033-REG) y las aristas de autoridad de los ADR que gobiernan el
    registro; sin ellas H07 las veria huerfanas. Idempotente: INSERT OR
    IGNORE, y solo escribe fila en graph_derivations si algo nace. Devuelve
    (nodos, aristas, hechos); los hechos usan el prefijo reg: para que OBS-3
    coteje intentadas == reales sin truncar el detalle."""
    n_nodos = n_aristas = 0
    hechos = []
    # (1) deudas: id desnudo (convencion que ya usaban las 5 deudas-nodo)
    n0, a0 = n_nodos, n_aristas
    cur.execute("INSERT OR IGNORE INTO entities VALUES (?,?,?,?,?,?)",
                ("REGISTRO:DEUDAS", "almacen_logico",
                 "Registro de deudas gobernadas",
                 _REGLAS_REGISTRO[0][3], None, _ref_decision(cur, "ADR-030", _decids)))
    if cur.rowcount:
        n_nodos += 1
    if _ref_decision(cur, "ADR-030", _decids):
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,?)", ("ADR-030", "REGISTRO:DEUDAS", "autoriza"))
        if cur.rowcount:
            n_aristas += 1
    for did, categoria in cur.execute(
            "SELECT id, categoria FROM debts ORDER BY id").fetchall():
        cur.execute("INSERT OR IGNORE INTO entities VALUES (?,?,?,?,?,?)",
                    (did, "almacen_logico", f"Deuda gobernada {did}",
                     f"Nodo declarado (ADR-033-REG): deuda categoria {categoria}; "
                     "arista deriva del registro de deudas; sin autoridad semantica.",
                     None, _ref_decision(cur, "ADR-030", _decids)))
        if cur.rowcount:
            n_nodos += 1
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,?)", ("REGISTRO:DEUDAS", did, "deriva"))
        if cur.rowcount:
            n_aristas += 1
    if (n_nodos, n_aristas) != (n0, a0):
        hechos.append("reg:REGISTRO:DEUDAS")
    # (2) metadatos: prefijo ssot_meta: para no colisionar con ids de entidad
    n1, a1 = n_nodos, n_aristas
    cur.execute("INSERT OR IGNORE INTO entities VALUES (?,?,?,?,?,?)",
                ("REGISTRO:SSOT_META", "almacen_logico",
                 "Registro de metadatos de estado",
                 _REGLAS_REGISTRO[1][3], None, _ref_decision(cur, "ADR-033", _decids)))
    if cur.rowcount:
        n_nodos += 1
    if _ref_decision(cur, "ADR-033", _decids):
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,?)", ("ADR-033", "REGISTRO:SSOT_META", "autoriza"))
        if cur.rowcount:
            n_aristas += 1
    for (clave,) in cur.execute("SELECT key FROM ssot_meta ORDER BY key").fetchall():
        nid = "ssot_meta:" + clave
        cur.execute("INSERT OR IGNORE INTO entities VALUES (?,?,?,?,?,?)",
                    (nid, "almacen_logico", f"Metadato de estado {clave}",
                     "Nodo declarado (ADR-033-REG): clave de ssot_meta; arista "
                     "deriva del registro de metadatos; sin autoridad semantica.",
                     None, _ref_decision(cur, "ADR-033", _decids)))
        if cur.rowcount:
            n_nodos += 1
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,?)", ("REGISTRO:SSOT_META", nid, "deriva"))
        if cur.rowcount:
            n_aristas += 1
    if (n_nodos, n_aristas) != (n1, a1):
        hechos.append("reg:REGISTRO:SSOT_META")
    if hechos:
        cs_id = cur.execute("SELECT MAX(id) FROM changesets").fetchone()[0] or 0
        cur.execute("INSERT INTO graph_derivations "
                    "(changeset_id, regla, nodos, aristas, detalle) "
                    "VALUES (?,?,?,?,?)",
                    (int(cs_id), "ADR-033-REG", n_nodos, n_aristas,
                     _detalle_corto(hechos)))
    return n_nodos, n_aristas, hechos


def _detalle_corto(hechos):
    """Detalle del diario sin truncar a media palabra (BATOPT, OBS-2 #2148):
    cortar en limite de token y marcarlo; el marcador no es un nodo."""
    texto = " ".join(hechos)
    if len(texto) <= 2000:
        return texto
    corte = texto[:2000]
    corte = corte.rsplit(" ", 1)[0] if " " in corte else corte
    return corte + " +TRUNCADO"


def derivar_grafo(cur, spec, _out_esperadas=None):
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
    # F22-Q-V62 (1.10): decisiones precargadas una vez para _ref_decision.
    _decids = {r[0] for r in cur.execute("SELECT id FROM decisions")}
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
                             None, _ref_decision(cur, cr.get("decision_id"), _decids)))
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
        _ents = {r[0] for r in cur.execute("SELECT id FROM entities")}
        for ruta, refs, conex in cur.execute(
                "SELECT ruta_archivo, refs_nivel1, conexiones FROM contracts"
                " ORDER BY ruta_archivo").fetchall():
            base = ruta.split("/")[-1]
            existe = base in _ents
            autores = [a for a in (refs or "").split() if a.startswith(("ADR-", "PDR-"))]
            if not existe:
                cur.execute("INSERT OR IGNORE INTO entities VALUES (?,?,?,?,?,?)",
                             (base, "almacen_logico",
                              f"M?dulo del motor (contrato v1)",
                              "Nodo derivado (ADR-033): artefacto de c?digo contratado "
                              "(AST anclado por el scan, drift vigilado por P24.8); "
                              f"refs_nivel1: {' '.join(autores) or 'ninguna'}",
                              None, _ref_decision(cur, autores[0] if autores else "ADR-010", _decids)))
                if cur.rowcount:
                    n_nodos += 1
                _ents.add(base)
            # aristas autoriza (refs) y usa (imports) — no-huérfano por
            # construcción: sin refs NI conexiones, el enlace es ADR-010
            fuentes = autores or ["ADR-010"]
            for a in fuentes:
                if not _ref_decision(cur, a, _decids):
                    continue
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
                if _out_esperadas is not None:
                    _out_esperadas.add((base, imp))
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
                     _detalle_corto(sorted(hechos))))
    # F21-G1 (#1739): registro de deudas y metadatos. Va en fila propia
    # (ADR-033-REG) para que el detalle no se trunque y OBS-3 coteje exacto.
    _n_reg, _a_reg, _h_reg = _derivar_registro(cur, _decids)
    n_nodos += _n_reg
    n_aristas += _a_reg
    hechos.extend(_h_reg)
    return n_nodos, n_aristas, hechos


def reparar_derivacion_usa(cur, _esperadas=None):
    """Reconcilia el grafo usa con contracts.conexiones en ambos sentidos.

    A?ade faltantes y depreca, con motivo, aristas activas que no corresponden
    a un import AST. La historia no se borra y la reconciliaci?n entra al GSH.
    """
    # F22-Q-V62 (1.10): si derivar_grafo ya calculo las esperadas en esta tx
    # se comparten (mismo conjunto); en solitario se recalcula como siempre.
    if _esperadas is None:
        esperadas = set()
        for ruta, conex in cur.execute(
                "SELECT ruta_archivo, conexiones FROM contracts ORDER BY ruta_archivo").fetchall():
            base = ruta.split("/")[-1]
            for imp in (conex or "").split():
                esperadas.add((base, imp))
    else:
        esperadas = _esperadas
    activas = {(o, d) for o, d in cur.execute(
        "SELECT origen,destino FROM dependencies WHERE tipo_arista='usa' "
        "AND COALESCE(estado,'active')='active'")}
    n = 0
    for o, d in sorted(activas - esperadas):
        cur.execute("UPDATE dependencies SET estado='deprecated', motivo=? "
                    "WHERE origen=? AND destino=? AND tipo_arista='usa' "
                    "AND COALESCE(estado,'active')='active'",
                    ("usa sin conexi?n AST: reconciliaci?n contract_sync", o, d))
        n += cur.rowcount or 0
    for o, d in sorted(esperadas - activas):
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,'usa')", (o, d))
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
    # Conteo por extremo en UNA pasada (antes: un SELECT COUNT por token,
    # 8292 rondas medidas). Semantica identica: arista activa cuenta 1 por
    # extremo; auto-arista cuenta 1 (no 2), como el OR original.
    conteo = {}
    for _o, _d in conn.execute(
            "SELECT origen, destino FROM dependencies WHERE "
            "COALESCE(estado,'active')='active'"):
        if _o == _d:
            conteo[_o] = conteo.get(_o, 0) + 1
        else:
            conteo[_o] = conteo.get(_o, 0) + 1
            conteo[_d] = conteo.get(_d, 0) + 1
    filas = []
    for fid, cs, regla, nodos, aristas, detalle in conn.execute(
            "SELECT id, changeset_id, regla, nodos, aristas, detalle "
            "FROM graph_derivations ORDER BY id").fetchall():
        # recomputar el efecto esperado de la fila: los 'mod:'/'crit:' del
        # detalle deben existir como nodos; sus aristas activas cuentan.
        reales = 0
        for tok in (detalle or "").split():
            if tok.startswith("mod:"):
                reales += conteo.get(tok[4:], 0)
            elif tok.startswith("crit:"):
                reales += conteo.get(tok[5:], 0)
            elif tok.startswith("reg:"):
                reales += conteo.get(tok[4:], 0)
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
                     "dominio TEXT, "
                     "recibo TEXT, "
                     "estado TEXT NOT NULL DEFAULT 'NO_VERIFICADO', "
                     "ts TEXT NOT NULL DEFAULT (datetime('now')))")
    finally:
        C._DDL_PERMITIDO -= 1


def op_spec_proof_link(cur, op):
    """Reparación de trazabilidad: enlaza battery_proof al estado de un
    changeset YA aplicado (gsh == state_hash_before) sin reescribir sus
    operaciones. Uso previsto: una spec que olvidó el gsh no puede quedar
    ROJA para siempre; se repara con decisión y changeset nuevos."""
    import hashlib as _h
    import json as _j
    cid = int(op["changeset_id"])
    fila = cur.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=?",
                       (cid,)).fetchone()
    if fila is None:
        raise RuntimeError(f"SPEC_PROOF_LINK_AUSENTE: no hay spec para #{cid}")
    spec = _j.loads(fila[0])
    bp = spec.get("battery_proof") or {}
    bp["gsh"] = op["gsh"]
    bp["changeset_id"] = cid
    if op.get("log"):
        bp["log"] = op["log"]
    if op.get("log_sha256"):
        bp["log_sha256"] = op["log_sha256"]
    spec["battery_proof"] = bp
    nueva = _j.dumps(spec, ensure_ascii=False, sort_keys=True)
    cur.execute("UPDATE changeset_spec SET spec_json=?, spec_sha256=? WHERE changeset_id=?",
                (nueva, _h.sha256(nueva.encode("utf-8")).hexdigest(), cid))


def validar_traza(root, spec, conn=None):
    """R15 · prioridad 2026-12-06: reglas de trazabilidad que no dependen del
    ingenio del modelo. (a) todo spec con fase Q trae su tarea de cierre
    anclada al changeset que nace (GATE-PLAN); (b) toda necesidad insertada
    declara entidad y arista ref_decision → necesidad (H06/H07)."""
    import tgd_common as _C
    import tgd_spec_gob as _sg
    propio = conn is None
    if propio:
        conn = _C.connect(readonly=True)
    try:
        nid = (conn.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0]) + 1
        fase = _sg.fase_de_motivo(spec.get("motivo", ""))
        ops = spec.get("operations") or []
        tareas = [t for o in ops if isinstance(o, dict) and o.get("op") == "task_upsert"
                  for t in (o.get("tareas") or [])]
        # Los fixtures de batería se declaran con defecto_medido
        # BATERIA_FIXTURE_*: viven en copias desechables y su prueba es la
        # propia batería, no un changeset real. R15 protege la gobernanza viva.
        _r = spec.get("rentabilidad") or {}
        fixture = str(_r.get("defecto_medido", "")).startswith("BATERIA_FIXTURE_")
        if fase != "SIN-FASE" and not fixture:
            cierra = [t for t in tareas if int(t.get("changeset_id") or 0) == nid
                      and t.get("estado") in ("completada", "saltada_con_declaracion")]
            if not cierra:
                return False, "PREFLIGHT_CIERRE_PROPIO_AUSENTE", (
                    f"la spec declara la fase {fase} y no trae una tarea completada con "
                    f"changeset_id={nid}: todo eslabón se cierra a sí mismo (GATE-PLAN)")
        els = [e for o in ops if isinstance(o, dict) and o.get("op") == "element_insert"
               for e in (o.get("elements") or []) if e.get("formato_dominio") == "necesidad"]
        edges = [e for o in ops if isinstance(o, dict) and o.get("op") == "dependency_add"
                 for e in (o.get("edges") or [])]
        ents_spec = {e.get("id") for o in ops if isinstance(o, dict) and o.get("op") == "entity_upsert"
                     for e in (o.get("entities") or [])}
        ents_db = {r[0] for r in conn.execute("SELECT id FROM entities")}
        for e in els:
            eid, dec = e.get("id"), e.get("ref_decision")
            if eid not in ents_spec and eid not in ents_db:
                return False, "PREFLIGHT_NECESIDAD_SIN_ENTIDAD", (
                    f"la necesidad {eid} no declara entity_upsert y no existe en entities: "
                    "su arista quedaría con extremo no declarado (H06)")
            if not any(x.get("origen") == dec and x.get("destino") == eid
                       and x.get("tipo_arista") in ("autoriza", "verifica") for x in edges):
                return False, "PREFLIGHT_NECESIDAD_SIN_ARISTA", (
                    f"la necesidad {eid} no trae dependency_add {dec} -autoriza-> {eid}: "
                    "una necesidad sin arista de su decisión es un elemento suelto (H07)")
        return True, "TRAZA_OK", "cierre propio y aristas de necesidades presentes"
    finally:
        if propio:
            conn.close()


def op_entity_retire(cur, op):
    """H-Q · retiro event-sourced de una declaración de entidad redundante.
    ADR-010 prohíbe DELETE físico: la fila se renombra a
    '<id>:retirado:<changeset>' y conserva su descripción con el motivo, de
    modo que deja de ser nodo vivo del grafo sin perder su historia."""
    cid = op.get("changeset_id")
    if not cid:
        raise RuntimeError("ENTITY_RETIRE_SIN_CHANGESET: todo retiro cita el changeset que lo autoriza")
    for eid in op.get("ids") or []:
        fila = cur.execute("SELECT name, descripcion FROM entities WHERE id=?", (eid,)).fetchone()
        if fila is None:
            raise RuntimeError(f"ENTITY_RETIRE_AUSENTE: {eid} no está declarada")
        cur.execute("UPDATE entities SET id=?, name=?, descripcion=? WHERE id=?", (
            f"{eid}:retirado:{cid}", f"{fila[0]} (retirada)",
            (fila[1] or "") + " · RETIRO: " + (op.get("motivo") or ""), eid))

# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (DDL v12 y seed por la puerta)
"""C2 · registro de capacidades (ADR-074): DDL v12, seed y upsert.
Vive en el motor (01_Motor_SSoT) para que la op de la puerta y la migracion
sean ciudadanos del nucleo contratado. NO lee llaves."""

# #653 · cobertura N/N: un criterio está cubierto si se ejecutó o si es un
# TECHO_DECLARADO con razón, ventana y precedente declarados. Sin los tres
# campos el techo NO cubre: el guard y el faro lo tratan como faltante.
COBERTURA = ("(cr.superseded_by IS NULL AND (COALESCE(cr.contraejemplo_estado,'')='EJECUTADO' OR "
             "(cr.contraejemplo_estado='TECHO_DECLARADO' AND "
             "COALESCE(cr.contraejemplo_fuente,'') LIKE '%razon:%' AND "
             "COALESCE(cr.contraejemplo_fuente,'') LIKE '%ventana:%' AND "
             "COALESCE(cr.contraejemplo_fuente,'') LIKE '%precedente:%' AND "
             "(NOT EXISTS (SELECT 1 FROM exception_registry WHERE id='EXC-TECHO-ENFORCEMENT' AND estado='activa') "
             "OR EXISTS (SELECT 1 FROM exception_registry e WHERE e.alcance=cr.code "
             "AND e.estado='activa' AND e.expira>=date('now'))))))")

DDL = """
CREATE TABLE IF NOT EXISTS capabilities (
  id TEXT PRIMARY KEY, nombre TEXT, capa INTEGER, adr_autoriza TEXT,
  estado TEXT, funcional TEXT, evidencia TEXT, gsh_prueba TEXT, ventana TEXT,
  motivo_estado TEXT, elements_ref TEXT
);
CREATE TABLE IF NOT EXISTS capability_criteria (
  capability_id TEXT, criterion_code TEXT, PRIMARY KEY (capability_id, criterion_code)
);
CREATE TABLE IF NOT EXISTS capability_modules (
  capability_id TEXT, ruta_archivo TEXT, PRIMARY KEY (capability_id, ruta_archivo)
);
CREATE TABLE IF NOT EXISTS capability_ops (
  capability_id TEXT, op TEXT, PRIMARY KEY (capability_id, op)
);
CREATE TABLE IF NOT EXISTS capability_checks (
  capability_id TEXT, check_code TEXT, PRIMARY KEY (capability_id, check_code)
);
CREATE TABLE IF NOT EXISTS capability_edges (
  origen TEXT, destino TEXT, tipo TEXT, PRIMARY KEY (origen, destino, tipo)
);
CREATE TABLE IF NOT EXISTS capability_coverage (
  capability_id TEXT, lenguaje TEXT, dominio TEXT, cubierto INTEGER, total INTEGER,
  PRIMARY KEY (capability_id, lenguaje, dominio)
);
"""


def preparar_schema_v12(conn):
    """Migracion v11->v12: 7 tablas del registro + 2 columnas de negativa en criteria.
    Idempotente; la version solo sube (A12-N01)."""
    import tgd_common as _C
    cur = conn.cursor()
    # DDL sentencia a sentencia dentro de la ventana del authorizer (patron v7/v10;
    # executescript queda DENEGADO por el authorizer de tgd_common.connect()).
    _C._DDL_PERMITIDO += 1
    try:
        for _stmt in DDL.split(";"):
            _s = _stmt.strip()
            if _s:
                cur.execute(_s)
        cols = [r[1] for r in cur.execute("PRAGMA table_info(criteria)")]
        if "contraejemplo_estado" not in cols:
            cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_estado TEXT")
        if "contraejemplo_fuente" not in cols:
            cur.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_fuente TEXT")
    finally:
        _C._DDL_PERMITIDO -= 1
    v = cur.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if v is None or int(v[0]) < 12:
        cur.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','12')")


def op_criteria_supersede(cur, op):
    """F22-Q-V45 · supersede de criterios sin borrado: el criterio viejo queda
    con superseded_by y su razon/ventana/precedente; el denominador activo
    excluye los superseded. El destino debe existir y no se admite auto-
    referencia ni doble supersede (fail-closed)."""
    for s in op["supersede"]:
        old = str(s.get("code") or "").strip()
        by = str(s.get("by") or "").strip()
        if not old or not by:
            raise RuntimeError("CRITERIA_SUPERSEDE_CAMPOS: code y by son obligatorios")
        if old == by:
            raise RuntimeError("CRITERIA_SUPERSEDE_AUTORREFERENTE:" + old)
        fila = cur.execute("SELECT superseded_by FROM criteria WHERE code=?",
                           (old,)).fetchone()
        if fila is None:
            raise RuntimeError("CRITERIA_SUPERSEDE_AUSENTE:" + old)
        if fila[0]:
            raise RuntimeError("CRITERIA_YA_SUPERSEDIDA:" + old)
        if cur.execute("SELECT 1 FROM criteria WHERE code=?", (by,)).fetchone() is None:
            raise RuntimeError("CRITERIA_SUPERSEDE_DESTINO_AUSENTE:" + by)
        for k in ("razon", "ventana", "precedente"):
            if not str(s.get(k) or "").strip():
                raise RuntimeError(f"CRITERIA_SUPERSEDE_SIN_{k.upper()}:" + old)
        nota = (f" · superseded_by: {by} · razon: {s['razon']} · "
                f"ventana: {s['ventana']} · precedente: {s['precedente']}")
        cur.execute("UPDATE criteria SET superseded_by=?, "
                    "contraejemplo_fuente=COALESCE(contraejemplo_fuente,'') || ? "
                    "WHERE code=?", (by, nota, old))


def op_criteria_evidence_upsert(cur, op):
    """F22-Q-V46 · EVAL3: acredita criterios desde el seed que produjo M3.

    El seed es DATO (no una declaración del agente): cita el m3_cotejos.json
    hermano y su sha256; esta op vuelve a hashear el archivo, exige que cada
    criterio apunte a una regla cuyo EVAL3 quedó EJECUTADO y que el lado
    citado (positiva/negativa/ausencia/completa) esté OK — la negativa exige
    ROJA observada. Sin seed verificable no hay EJECUTADO. La fila ya
    EJECUTADA es idempotente; nunca se degrada un EJECUTADO.
    """
    import hashlib as _h
    import json as _j
    from pathlib import Path as _P
    base = _P(__file__).resolve().parent.parent
    ruta = (base / op["fuente"]).resolve()
    if not ruta.is_relative_to(base) or not ruta.is_file():
        raise RuntimeError("CRITERIA_EVIDENCIA_FUERA_DEL_TALLER")
    data = ruta.read_bytes()
    sha = _h.sha256(data).hexdigest()
    if sha != op["fuente_sha256"]:
        raise RuntimeError(f"CRITERIA_EVIDENCIA_SHA: {sha[:12]} != "
                           f"{str(op['fuente_sha256'])[:12]}")
    try:
        seed = _j.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise RuntimeError(f"CRITERIA_EVIDENCIA_SEED_ILEGIBLE: {exc}")
    if seed.get("schema") != "EVAL3_SEED_V1" \
            or seed.get("motor") != "tgd_criteria_runner" \
            or seed.get("eval3_ok") is not True:
        raise RuntimeError("CRITERIA_EVIDENCIA_SEED_INVALIDO")
    m3 = (ruta.parent / str(seed.get("m3_archivo") or "")).resolve()
    if m3.parent != ruta.parent or not m3.is_file():
        raise RuntimeError("CRITERIA_EVIDENCIA_M3_FUERA_DEL_SEED")
    m3_sha = _h.sha256(m3.read_bytes()).hexdigest()
    if m3_sha != seed.get("m3_sha256"):
        raise RuntimeError(f"CRITERIA_EVIDENCIA_M3_SHA: {m3_sha[:12]} != "
                           f"{str(seed.get('m3_sha256'))[:12]}")
    try:
        m3_data = _j.loads(m3.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise RuntimeError(f"CRITERIA_EVIDENCIA_M3_ILEGIBLE: {exc}")
    if m3_data.get("dominio") != seed.get("dominio"):
        raise RuntimeError("CRITERIA_EVIDENCIA_DOMINIO")
    reglas = {str(r.get("codigo")): r for r in m3_data.get("reglas", [])
              if isinstance(r, dict)}
    lados = {"positiva", "negativa", "ausencia", "completa"}
    for e in seed.get("criterios_estado") or []:
        if not isinstance(e, dict):
            raise RuntimeError("CRITERIA_EVIDENCIA_ENTRADA_INVALIDA")
        code, codigo = str(e.get("code") or "").strip(), str(e.get("codigo") or "").strip()
        lado, estado = e.get("lado"), e.get("estado")
        fuente = str(e.get("fuente") or "").strip()
        if not code or not codigo or not fuente or estado != "EJECUTADO" \
                or lado not in lados:
            raise RuntimeError(f"CRITERIA_EVIDENCIA_ENTRADA_INCOMPLETA: {code or '?'}")
        regla = reglas.get(codigo)
        ev = (regla or {}).get("eval3") or {}
        if ev.get("veredicto") != "EJECUTADO":
            raise RuntimeError(f"CRITERIA_EVIDENCIA_EVAL3_NO_EJECUTADO: {codigo}")
        ok = all(ev[k].get("ok") for k in ("positiva", "negativa", "ausencia")) \
            if lado == "completa" else bool((ev.get(lado) or {}).get("ok"))
        if lado in ("negativa", "completa") \
                and not (ev.get("negativa") or {}).get("roja_observada"):
            ok = False
        if not ok:
            raise RuntimeError(f"CRITERIA_EVIDENCIA_LADO_NO_OBSERVADO: {codigo}/{lado}")
        fila = cur.execute("SELECT contraejemplo_estado FROM criteria WHERE code=?",
                           (code,)).fetchone()
        if fila is None:
            raise RuntimeError(f"CRITERIA_EVIDENCIA_AUSENTE: {code}")
        if fila[0] == "EJECUTADO":
            continue
        cur.execute("UPDATE criteria SET contraejemplo_estado='EJECUTADO', "
                    "contraejemplo_fuente=? WHERE code=?",
                    (f"EVAL3 {lado} · {fuente} · m3 {m3_sha[:12]}", code))


def preparar_schema_v16(conn):
    """Migracion v16: criteria.superseded_by (supersede sin borrado).

    Idempotente; la version solo sube. El denominador activo del faro excluye
    los criterios con superseded_by no nulo; la fila vieja se conserva.
    """
    import tgd_common as _C
    if not conn.in_transaction:
        raise RuntimeError("CRITERIA_SUPERSEDE_TX_REQUIRED")
    cols = [r[1] for r in conn.execute("PRAGMA table_info(criteria)")]
    if "superseded_by" not in cols:
        _C._DDL_PERMITIDO += 1
        try:
            conn.execute("ALTER TABLE criteria ADD COLUMN superseded_by TEXT")
        finally:
            _C._DDL_PERMITIDO -= 1
    v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if v is None or not str(v[0]).isdigit() or int(v[0]) < 16:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','16')")


def upsert(cur, cap):
    """Inserta/actualiza una capacidad y sus junctions (N:N). No borra nada de elements.
    ON CONFLICT(id) DO UPDATE: no elimina la fila padre (el INSERT OR REPLACE
    borraba y violaba la FK de capability_criteria en la segunda siembra)."""
    cols = ("id", "nombre", "capa", "adr_autoriza", "estado", "funcional", "evidencia",
            "gsh_prueba", "ventana", "motivo_estado", "elements_ref")
    upd = ", ".join(f"{c}=excluded.{c}" for c in cols[1:])
    _prev = cur.execute("SELECT estado FROM capabilities WHERE id=?", (cap["id"],)).fetchone()
    if _prev and _prev[0] == "COMPLETA" and cap.get("estado") != "COMPLETA":
        raise RuntimeError(
            f"CAPACITY_DOWNGRADE_SIN_ADR: {cap['id']} COMPLETA -> {cap.get('estado')}")
    cur.execute(f"INSERT INTO capabilities ({', '.join(cols)}) VALUES (?,?,?,?,?,?,?,?,?,?,?) "
                f"ON CONFLICT(id) DO UPDATE SET {upd}", (
                    cap["id"], cap.get("nombre"), cap.get("capa"), ",".join(cap.get("adrs", [])),
                    cap.get("estado"), cap.get("funcional"), cap.get("evidencia"),
                    cap.get("gsh_prueba"), cap.get("ventana"), cap.get("motivo_estado"),
                    cap.get("elements_ref")))
    for c in cap.get("criteria", []):
        cur.execute("INSERT OR IGNORE INTO capability_criteria VALUES (?,?)", (cap["id"], c))
    for m in cap.get("modules", []):
        cur.execute("INSERT OR IGNORE INTO capability_modules VALUES (?,?)", (cap["id"], m))
    for o in cap.get("ops", []):
        cur.execute("INSERT OR IGNORE INTO capability_ops VALUES (?,?)", (cap["id"], o))
    for ch in cap.get("checks", []):
        cur.execute("INSERT OR IGNORE INTO capability_checks VALUES (?,?)", (cap["id"], ch))
    for e in cap.get("edges", []):
        cur.execute("INSERT OR IGNORE INTO capability_edges VALUES (?,?,?)", (cap["id"], e, "depende_de"))
    # #648 · N/N: una capacidad COMPLETA exige TODOS sus criterios EJECUTADO.
    # La declaración no acredita cobertura; el guard corre tras insertar las
    # junctions para que una siembra nueva se evalúe con sus enlaces.
    if cap.get("estado") == "COMPLETA":
        tot = cur.execute("SELECT COUNT(*) FROM capability_criteria WHERE capability_id=?",
                          (cap["id"],)).fetchone()[0]
        faltan = cur.execute(
            "SELECT cc.criterion_code FROM capability_criteria cc JOIN criteria cr "
            "ON cr.code=cc.criterion_code WHERE cc.capability_id=? AND "
            "cr.superseded_by IS NULL AND NOT " + COBERTURA,
            (cap["id"],)).fetchall()
        if tot == 0 or faltan:
            raise RuntimeError(
                f"CAPACITY_COMPLETA_SIN_N_N: {cap['id']} {tot-len(faltan)}/{tot} criterios "
                f"EJECUTADO; faltan {[f[0] for f in faltan][:6]} — una capacidad se acredita "
                f"con evidencia N/N, no con la declaración (ADR-153)")


def sembrar_criterios(cur, estados):
    """Siembra el contraejemplo_estado/fuente de los criterios existentes (212 en C2).
    `estados`: {code: [estado, fuente]} — datos de C1.7, no inventados."""
    for code, par in estados.items():
        cur.execute("UPDATE criteria SET contraejemplo_estado=?, contraejemplo_fuente=? WHERE code=?",
                    (par[0], par[1], code))


def sembrar_desde_fuente(cur, ruta, sha_esperado=None):
    """Lee el seed de un archivo de datos del taller y lo aplica. Fail-closed:
    si sha_esperado no coincide, aborta (el spec solo cita la fuente y su sha,
    nunca rutas del motor)."""
    import hashlib as _h
    import json as _j
    from pathlib import Path as _P
    base = _P(__file__).resolve().parent.parent
    p = (base / ruta).resolve()
    data = p.read_bytes()
    h = _h.sha256(data).hexdigest()
    if sha_esperado and h != sha_esperado:
        raise RuntimeError(f"CAPACIDADES_FUENTE_SHA: {ruta} sha {h[:12]} != {sha_esperado[:12]}")
    seed = _j.loads(data.decode("utf-8"))
    # #650: los estados de los criterios van ANTES de las capacidades: el guard
    # N/N de `upsert` los lee para acreditar COMPLETA. Invertir el orden hacia
    # que una siembra N/N viera estados viejos y abortara (falso ROJO).
    if seed.get("criterios_estado"):
        sembrar_criterios(cur, seed["criterios_estado"])
    for cap in seed.get("capacidades", []):
        upsert(cur, cap)

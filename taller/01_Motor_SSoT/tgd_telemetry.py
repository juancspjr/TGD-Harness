#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_telemetry.py — Telemetría gobernada de la memoria (Fase 8, ADR-019).
# Módulo propio nacido del límite F13 de tgd_amend (29 símbolos — plan
# maestro §3.2.6, precedente #41). Contiene: SCHEMA_V4/V6/V7/V8 y sus
# preparar_schema_vN; las ops tipadas pattern_usage_log / capability_retire /
# pattern_upsert (extendida F16) / absorcion_abrir / absorcion_cerrar; la
# escritura del JUEZ al cerrar cada changeset (fila changeset_outcome +
# UPDATE de las PENDING de uso, R3b).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO por la sesión del
# motor que abre tgd_amend/aplicar_spec; nunca conexión propia de escritura).
# Autoriza: ADR-019 (fase 8), ADR-018, ADR-015, ADR-027 (F16), RI-8.
import datetime
import json
import os
import sqlite3

import tgd_common as C


# ── Fase 8 (ADR-019 §5): la matemática de la confianza — CÁLCULO PURO ───────
# Viven AQUÍ y no en tgd_common porque ese módulo está exacto en el límite de
# exports del contrato F13 (30 símbolos): el gate de absorción abortó el primer
# intento (33 > 30, changeset #83 re-hecho). El compilador las importa.

def proyecto_id_anon(nombre: str) -> str:
    """Hash corto ANÓNIMO del proyecto (ADR-019 §2b.5): sha256 del nombre,
    primeros 8 hex. Jamás el nombre real (chequeo ⑦: sin dominio). Función
    PURA: el mismo nombre da siempre el mismo id en cualquier proyecto, y dos
    proyectos con el mismo nombre colisionan SIN revelar el nombre."""
    import hashlib
    return hashlib.sha256(str(nombre).encode("utf-8")).hexdigest()[:8]


def wilson_95(exitos: int, n: int):
    """Intervalo de Wilson al 95% sobre (éxitos, n) — ADR-019 §5a. Devuelve
    (lo, hi) redondeado a 4 decimales; (None, None) si n=0 (no se publica).
    z=1.959963984540054 (IC normal bilateral 95%, dos colas 0.05/2)."""
    if n <= 0:
        return None, None
    z = 1.959963984540054
    p = exitos / n
    denom = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / denom
    margen = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / denom
    return round(max(0.0, centro - margen), 4), round(min(1.0, centro + margen), 4)


def confianza_estimada_bayes(prior: float, exitos: int, n_usos: int, alpha0: float = 5.0):
    """Fase 8 (ADR-019 §5a): media de la posterior Beta(α₀·p + éxitos,
    α₀·(1−p) + fallos) = (α₀·prior + éxitos)/(α₀ + n_usos). Redondeo a 4
    decimales, determinista. Con n_usos=0 devuelve el prior intacto (R6a: no
    se degrada un patrón bueno por mala suerte inicial). El prior curado vive
    en system_patterns.confianza y NUNCA se sobrescribe — esta función es
    cálculo PURO de lectura/compilación, sin escribir nada."""
    if n_usos <= 0:
        return round(float(prior), 4)
    return round((alpha0 * float(prior) + exitos) / (alpha0 + n_usos), 4)

# ── SCHEMA_V4 (ADR-019 §1): sentencia a sentencia, NUNCA executescript (el
# COMMIT implícito rompería la atomicidad — lección del rollback v2). ──────

SCHEMA_V4 = """
CREATE TABLE IF NOT EXISTS system_pattern_usage (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  patron_id       TEXT NOT NULL,
  changeset_id    INTEGER NOT NULL,
  proyecto_id     TEXT NOT NULL,
  memoria_generacion INTEGER NOT NULL,
  n_ops           INTEGER NOT NULL,
  veredicto_final TEXT NOT NULL DEFAULT 'PENDING'
      CHECK (veredicto_final IN ('PENDING','COMMIT_VERDE','ABORT_ROJO','ABORT_ESTADO')),
  version_motor   TEXT NOT NULL,
  ultimo_uso      TEXT NOT NULL,
  estado          TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','retired')),
  created_at      TEXT NOT NULL,
  updated_at      TEXT NOT NULL,
  UNIQUE (patron_id, changeset_id)
);
CREATE TABLE IF NOT EXISTS changeset_outcome (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  changeset_id    INTEGER NOT NULL UNIQUE,
  proyecto_id     TEXT NOT NULL,
  memoria_generacion INTEGER NOT NULL DEFAULT 0,
  n_ops           INTEGER NOT NULL,
  n_usos          INTEGER NOT NULL DEFAULT 0,
  veredicto_final TEXT NOT NULL
      CHECK (veredicto_final IN ('COMMIT_VERDE','ABORT_ROJO','ABORT_ESTADO')),
  version_motor   TEXT NOT NULL,
  ts              TEXT NOT NULL
);
"""

# Claves cerradas de la spec de telemetría (fail-closed: una clave fuera de
# este conjunto aborta con USAGE_CAMPO_INESPERADO — sin amnistías).
USO_CLAVES_PERMITIDAS = frozenset({
    "op", "patron_id", "changeset_id", "n_ops", "consulto",
})


def preparar_schema_v4(conn):
    """Migración v4 (ADR-019 §1f): crea system_pattern_usage (gobernada) y
    changeset_outcome (diario del juez) si faltan, converge su guard NEW-01 y
    ancla SCHEMA_VERSION=4 en ssot_meta. Idempotente; corre DENTRO de la
    transacción de la enmienda que la invoca (patrón de preparar_schema_v3)."""
    cur = conn.cursor()
    C._DDL_PERMITIDO += 1
    try:
        for sentencia in [s.strip() for s in SCHEMA_V4.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    # Fase 12 (A12-N01): solo SUBE la versión declarada, jamás la baja.
    _v = cur.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 4:
        cur.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','4')")
    # Fase 8 (severidad/fuente_verificada, ADR-019 §6a): migración MENOR de
    # system_patterns por changeset (META-5: toda migración por changeset).
    columnas_sp = {r[1] for r in conn.execute("PRAGMA table_info(system_patterns)")}
    if "severidad" not in columnas_sp:
        C._DDL_PERMITIDO += 1
        try:
            cur.execute("ALTER TABLE system_patterns ADD COLUMN severidad TEXT "
                        "DEFAULT 'media' CHECK (severidad IN ('alta','media','baja'))")
        finally:
            C._DDL_PERMITIDO -= 1
    if "fuente_verificada" not in columnas_sp:
        C._DDL_PERMITIDO += 1
        try:
            cur.execute("ALTER TABLE system_patterns ADD COLUMN fuente_verificada TEXT")
        finally:
            C._DDL_PERMITIDO -= 1
    # Guard total (NEW-01): las dos tablas nuevas ya existen → sus 6 disparadores.
    C.crear_guard_triggers(conn)


SCHEMA_V6 = """
CREATE TABLE IF NOT EXISTS changeset_spec (
  changeset_id INTEGER PRIMARY KEY REFERENCES changesets(id),
  spec_sha256  TEXT NOT NULL,
  spec_json    TEXT NOT NULL,
  ts           TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def preparar_schema_v6(conn):
    """Migración v6 (fase 12, A11-H06/DEUDA-D11-06 — META-5: toda migración
    por changeset): el DIARIO changeset_spec persiste la spec COMPLETA de cada
    changeset aceptado o abortado (JSON canónico + sha256), cerrando el hueco
    forense de las specs aceptadas. Vive aquí por el límite de exports F13 de
    tgd_amend.py (30/30 — mismo precedente que op_pattern_usage_log en fase 8).
    Régimen TABLAS_DIARIO: guard total NEW-01, fuera del dump del GSH
    (persistir la spec no invalida el expect_hash de un agente en vuelo)."""
    C._DDL_PERMITIDO += 1
    try:
        cur = conn.cursor()
        for sentencia in [s.strip() for s in SCHEMA_V6.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    # Fase 12 (A12-N01): solo SUBE la versión declarada, jamás la baja.
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 6:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','6')")
    C.crear_guard_triggers(conn)


# Fase 13 (A13-N04, ADR-024 — META-5: toda migración por changeset): el
# DIARIO de auditoría nativo. DDL EXACTO de AUDIT_SCHEMA_PROPOSAL.md §1.1
# v13.1 (bloque verificado ejecutable 6/6 en sandbox por el Auditor 13,
# log m2_validacion_ddl.log del handoff). Regla adenda v13.1: nacimiento
# EAGER — las tablas se crean en la propia transacción del changeset, NO
# lazy como jev_evaluations (una base que nunca audite nunca materializa
# la tabla es inaceptable). Régimen TABLAS_DIARIO: guard total NEW-01,
# fuera del dump del GSH (registrar un hallazgo no invalida el
# expect_hash de un agente en vuelo — validación V1 del Auditor 13).
SCHEMA_V7 = """
CREATE TABLE IF NOT EXISTS audit_sessions (
  session_id   TEXT PRIMARY KEY,
  fase         INTEGER NOT NULL,
  rol_emisor   TEXT NOT NULL,
  agente_id    TEXT NOT NULL,
  ts_inicio    TEXT NOT NULL,
  ts_fin       TEXT,
  alcance      TEXT NOT NULL,
  veredicto    TEXT CHECK (veredicto IN ('VERDE','ROJO','PAUSA','EN_CURSO')),
  gsh_al_cierre TEXT
);

CREATE TABLE IF NOT EXISTS audit_findings (
  finding_id   TEXT PRIMARY KEY,
  session_id   TEXT NOT NULL REFERENCES audit_sessions(session_id),
  fase         INTEGER NOT NULL,
  tipo         TEXT NOT NULL CHECK (tipo IN ('hallazgo','ataque','test','mejora','techo','deuda')),
  objetivo     TEXT,
  hipotesis    TEXT NOT NULL,
  comando      TEXT NOT NULL,
  salida_hash  TEXT NOT NULL,
  resultado    TEXT NOT NULL CHECK (resultado IN ('REPRODUCIDO','REFUTADO','NO_VERIFICADO','TECHO')),
  antes        TEXT,
  despues      TEXT,
  veredicto    TEXT
);

CREATE TABLE IF NOT EXISTS audit_reasoning (
  razon_id     INTEGER PRIMARY KEY,
  finding_id   TEXT NOT NULL REFERENCES audit_findings(finding_id),
  paso         INTEGER NOT NULL,
  tipo_paso    TEXT NOT NULL CHECK (tipo_paso IN ('considerada','elegida','descartada','evidencia','resultado')),
  contenido    TEXT NOT NULL,
  referencia   TEXT
);

CREATE INDEX IF NOT EXISTS idx_findings_fase ON audit_findings(fase);
CREATE INDEX IF NOT EXISTS idx_findings_objetivo ON audit_findings(objetivo);
CREATE INDEX IF NOT EXISTS idx_reasoning_finding ON audit_reasoning(finding_id);
"""


def preparar_schema_v7(conn):
    """Migración v7 (fase 13, A13-N04/ADR-024): el diario de auditoría nativo
    — 3 tablas + 3 índices, EAGER (regla adenda v13.1), idempotente, dentro
    de la sesión del motor. La superficie de escritura vive en el módulo de
    auditoría (tgd-audit); la migración vive aquí por el límite F13 de
    exports de tgd_amend.py (mismo precedente que v4/v6)."""
    C._DDL_PERMITIDO += 1
    try:
        cur = conn.cursor()
        for sentencia in [s.strip() for s in SCHEMA_V7.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    # A12-N01 (enmienda ADR-017 fase 12): solo SUBE la versión declarada.
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 7:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','7')")
    C.crear_guard_triggers(conn)


# ── Fase 16 (ADR-027 §1/§8, SCHEMA_V8): la memoria de formas ──────────────────
# 11 columnas nuevas en system_patterns (tabla GOBERNADA: entra al dump y al
# GSH — la forma de una op es ley de gobierno) + 2 tablas DIARIAS
# (pattern_proposals, pattern_absorptions — régimen TABLAS_DIARIO, decisión
# N5 de la R4: fuera del dump canónico y del GSH, guard total NEW-01 con sus
# 3 disparadores por tabla; precedentes #156 y #131). Sin reloj en ninguna
# columna nueva (C4: first_seen_cs/last_success_cs son ids de changeset, el
# orden temporal es el orden de la cadena). El DDL ejecutable entra por esta
# migración dentro del changeset de motor de F16 (META-5: toda migración por
# changeset; la pared pedagógica prohíbe SQL en los strings de una spec).
SCHEMA_V8_ALTERS = [
    "ALTER TABLE system_patterns ADD COLUMN pattern_type TEXT NOT NULL DEFAULT 'operation' "
    "CHECK (pattern_type IN ('operation','procedure'))",
    "ALTER TABLE system_patterns ADD COLUMN operation_type TEXT",
    "ALTER TABLE system_patterns ADD COLUMN canonical_shape TEXT",
    "ALTER TABLE system_patterns ADD COLUMN semantic_rules TEXT",
    "ALTER TABLE system_patterns ADD COLUMN hash_codigo TEXT",
    "ALTER TABLE system_patterns ADD COLUMN success_count INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE system_patterns ADD COLUMN first_seen_cs INTEGER",
    "ALTER TABLE system_patterns ADD COLUMN last_success_cs INTEGER",
    "ALTER TABLE system_patterns ADD COLUMN scope TEXT NOT NULL DEFAULT 'proyecto' "
    "CHECK (scope IN ('universal','proyecto'))",
    "ALTER TABLE system_patterns ADD COLUMN proyecto_id TEXT",
    "ALTER TABLE system_patterns ADD COLUMN requiere_revalidacion INTEGER NOT NULL "
    "DEFAULT 0 CHECK (requiere_revalidacion IN (0,1))",
]

SCHEMA_V8_DIARIAS = """
CREATE TABLE IF NOT EXISTS pattern_proposals (
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  proposal         TEXT NOT NULL,
  estado           TEXT NOT NULL DEFAULT 'pendiente'
                   CHECK (estado IN ('pendiente','aceptada','rechazada')),
  changeset_origen INTEGER NOT NULL,
  motivo_rechazo   TEXT,
  scope            TEXT NOT NULL DEFAULT 'proyecto'
                   CHECK (scope IN ('universal','proyecto')),
  proyecto_id      TEXT
);
CREATE TABLE IF NOT EXISTS pattern_absorptions (
  id                      INTEGER PRIMARY KEY AUTOINCREMENT,
  absorcion_id            TEXT NOT NULL UNIQUE,
  proyecto_origen_id      TEXT NOT NULL,
  changeset_absorcion     INTEGER NOT NULL,
  estado                  TEXT NOT NULL DEFAULT 'abierta'
                          CHECK (estado IN ('abierta','cerrada')),
  patrones_heredados      INTEGER NOT NULL DEFAULT 0,
  patrones_aceptados      INTEGER NOT NULL DEFAULT 0,
  patrones_rechazados     INTEGER NOT NULL DEFAULT 0,
  ops_dominio_verificadas INTEGER NOT NULL DEFAULT 0,
  changeset_cierre        INTEGER,
  CHECK (patrones_aceptados + patrones_rechazados <= patrones_heredados)
);
"""


def preparar_schema_v8(conn):
    """Fase 16 (ADR-027 §1/§8, META-5): migración V8 — 11 columnas de forma +
    los dos diarios del registro de formas + el índice único de patron_id
    (D-01). Idempotente, sentencia a sentencia (jamás executescript), dentro
    del changeset de motor de F16; guard 87 -> 93 disparadores."""
    cur = conn.cursor()
    columnas = {r[1] for r in conn.execute("PRAGMA table_info(system_patterns)")}
    C._DDL_PERMITIDO += 1
    try:
        for sentencia in SCHEMA_V8_ALTERS:
            # idempotente por columna: ALTER ya aplicado se salta
            col = sentencia.split("ADD COLUMN ")[1].split()[0]
            if col in columnas:
                continue
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    C._DDL_PERMITIDO += 1
    try:
        cur2 = conn.cursor()
        for sentencia in [s.strip() for s in SCHEMA_V8_DIARIAS.split(";") if s.strip()]:
            cur2.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    # F16 (desviación D-01): índice único de patron_id que la fase 7.5 solo
    # creaba al AÑADIR la columna (el taller la tenía de nacimiento y nunca lo
    # materializó) — sin él, el INSERT OR REPLACE de pattern_upsert duplica
    # filas silenciosamente. Idempotente; 0 duplicados verificados.
    C._DDL_PERMITIDO += 1
    try:
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_system_patterns_patron_id "
                    "ON system_patterns(patron_id)")
    finally:
        C._DDL_PERMITIDO -= 1
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 8:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','8')")
    C.crear_guard_triggers(conn)


def version_motor_sello(conn) -> str:
    """Version del motor para la fila de uso (ADR-019 §2b.6): recalculada del
    inventario de disparadores, no declarada — 'SCHEMA_V4+' + hash corto."""
    return "SCHEMA_V4+" + C.hash_inventario_guard(conn)[:12]


def _n_ops_spec(spec: dict) -> int:
    """Número de operaciones de la spec del changeset (trivialidad auditable,
    R3c). Fall-closed: una spec sin lista de operations no es una spec."""
    ops = spec.get("operations")
    if not isinstance(ops, list):
        raise RuntimeError("USAGE_N_OPS_INVALIDO: la spec no trae lista de "
                           "operations (entero ≥0 exigido, ADR-019 §2b.6)")
    return len(ops)


def _meta_valor(cur, clave: str):
    fila = cur.execute("SELECT value FROM ssot_meta WHERE key=?", (clave,)).fetchone()
    return fila[0] if fila else None


def _memoria_generacion(cur) -> int:
    v = _meta_valor(cur, "MEMORIA_GENERACION")
    try:
        return int(v) if v is not None else 0
    except (TypeError, ValueError):
        return 0


def _proyecto_nombre_actual(cur) -> str:
    """Nombre del proyecto para el hash anónimo: el basename canónico del
    paquete (RAIZ). Si el meta PROYECTO_ID ya está anclado, se reutiliza — el
    hash de un proyecto NO cambia entre corridas (telemetría comparable)."""
    anclado = _meta_valor(cur, "PROYECTO_ID")
    if anclado:
        return anclado
    raiz = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), ".."))
    return os.path.basename(raiz)


def proyecto_id_de(cur) -> str:
    """Calcula (y NO escribe) el proyecto_id anónimo de la base actual: si el
    meta PROYECTO_ID existe lo respeta; si no, deriva del basename del paquete.
    El anclaje real lo hace la op meta_set de la enmienda V4 (changeset #83)."""
    anclado = _meta_valor(cur, "PROYECTO_ID")
    if anclado and len(anclado) == 8:
        return anclado
    return proyecto_id_anon(_proyecto_nombre_actual(cur))


# ── La PUERTA: operación tipada pattern_usage_log (ADR-019 §2b) ─────────────

def op_pattern_usage_log(cur, op):
    """Inserta UNA fila de uso por (patrón, changeset) con validación
    fail-closed completa. RI-8 intacto: esta op SOLO se ejecuta dentro de la
    sesión del motor que abre tgd_amend (guard NEW-01); el Buscador jamás la
    toca — delega la spec completa por subproceso, igual que --semilla.
    Reglas (todas abortan con código estable, cero amnistías):
      1. patron_id existe y está active en system_patterns
         (USAGE_PATRON_INVALIDO — anti-veneno, igual que PATTERN_ORIGEN_GOBERNADO).
      2. changeset_id existe en changesets (aplicado/abortado) O es el changeset
         que esta propia transacción creará (telemetría en curso: la op corre
         DENTRO del changeset que acompaña) (USAGE_CHANGESET_INVALIDO).
      3. UNIQUE(patron_id, changeset_id): segundo intento → USAGE_DOUBLE_LOG.
      4. veredicto_final PROHIBIDO en la spec del agente (USAGE_VEREDICTO_JUEZ):
         la columna nace PENDING y solo el juez la fija.
      5. proyecto_id lo calcula este módulo (jamás literal del agente).
      6. n_ops entero ≥0 (o derivado de la spec del changeset si viene vacío).
      7. Claves cerradas (USAGE_CAMPO_INESPERADO)."""
    # Regla 4 PRIMERO (ADR-019 §2b.4, P24.3): veredicto_final y proyecto_id son
    # COLUMNAS SOLO-JUEZ — su presencia en la spec del agente aborta con el
    # código ESPECÍFICO (USAGE_VEREDICTO_JUEZ) antes del cotejo genérico de
    # claves cerradas: la señal difícil de falsificar se nombra por su nombre.
    if "veredicto_final" in op or "proyecto_id" in op:
        raise RuntimeError("USAGE_VEREDICTO_JUEZ: veredicto_final/proyecto_id NO viajan "
                           "en la spec del agente — veredicto_final es columna solo-juez "
                           "y proyecto_id lo calcula el motor (ADR-019 §2b.4/5)")
    inesperadas = sorted(set(op) - USO_CLAVES_PERMITIDAS)
    if inesperadas:
        raise RuntimeError(f"USAGE_CAMPO_INESPERADO: la spec de telemetría trae claves "
                           f"fuera del esquema cerrado ({', '.join(inesperadas)}) — "
                           "sin amnistías (ADR-019 §2b.7)")
    patron_id = op.get("patron_id")
    if not patron_id or not isinstance(patron_id, str):
        raise RuntimeError("USAGE_PATRON_INVALIDO: patron_id ausente o no string")
    fila = cur.execute(
        "SELECT estado FROM system_patterns WHERE patron_id=? OR id=?",
        (patron_id, patron_id if str(patron_id).isdigit() else -1)).fetchone()
    if fila is None:
        raise RuntimeError(f"USAGE_PATRON_INVALIDO: patrón {patron_id!r} no existe en "
                           "system_patterns — la telemetría solo loguea memoria real "
                           "(anti-veneno, ADR-019 §2b.1)")
    if fila[0] != "active":
        raise RuntimeError(f"USAGE_PATRON_INVALIDO: patrón {patron_id!r} está {fila[0]}: "
                           "solo se loguea uso de memoria activa")
    changeset_id = op.get("changeset_id")
    cs_previsto = op.get("changeset_previsto")
    if changeset_id is None:
        changeset_id = cs_previsto
    fila_max = cur.execute("SELECT COALESCE(MAX(id), 0) FROM changesets").fetchone()
    max_cs = int(fila_max[0])
    if changeset_id is not None:
        try:
            changeset_id = int(changeset_id)
        except (TypeError, ValueError):
            raise RuntimeError(f"USAGE_CHANGESET_INVALIDO: changeset_id {op.get('changeset_id')!r} "
                               "no es entero")
        if changeset_id <= max_cs:
            existe = cur.execute("SELECT 1 FROM changesets WHERE id=?",
                                 (changeset_id,)).fetchone()
            if existe is None:
                raise RuntimeError(f"USAGE_CHANGESET_INVALIDO: changeset #{changeset_id} no existe "
                                   "en el diario — la telemetría se ancla a transacciones reales "
                                   "(ADR-019 §2b.2)")
        elif changeset_id > max_cs + 2:
            # changeset PREVISTO: solo se admite hasta 2 adelante (el changeset
            # de esta propia spec de telemetría + el changeset REAL que el
            # agente aplicará después de confirmar la consulta). Un id lejano
            # es una spec mal construida, no telemetría (fail-closed).
            raise RuntimeError(f"USAGE_CHANGESET_INVALIDO: changeset #{changeset_id} está más "
                               f"allá del previsto ({max_cs + 2}): la telemetría referencia el "
                               "changeset REAL inmediato (esta spec + la que el agente "
                               "aplicará), no un id arbitrario (ADR-019 §2b.2)")
        # changeset_id en (max_cs+1, max_cs+2] = PREVISTO (en curso): la fila
        # nace PENDING y el juez la fija cuando ese changeset cierre; si el
        # agente nunca lo aplica, la fila queda PENDING VISIBLE — telemetría
        # negativa (consulta sin commit), no fila falsa.
    else:
        # sin changeset_id: telemetría EMBEBIDA en la changespec real — el
        # changeset que ESTA transacción creará (patrón diferido normal).
        changeset_id = max_cs + 1
    # doble log: el UNIQUE del DDL + verificación explícita con código estable
    ya = cur.execute(
        "SELECT 1 FROM system_pattern_usage WHERE patron_id=? AND changeset_id=?",
        (patron_id, changeset_id)).fetchone()
    if ya is not None:
        raise RuntimeError(f"USAGE_DOUBLE_LOG: el par (patrón {patron_id!r}, changeset "
                           f"#{changeset_id}) ya está logueado — un evento de uso es UNA "
                           "fila por (patrón, changeset), sin inflar n_usos (R3, "
                           "ADR-019 §2b.3)")
    n_ops = op.get("n_ops")
    if n_ops is None:
        n_ops = 0
    try:
        n_ops = int(n_ops)
    except (TypeError, ValueError):
        raise RuntimeError("USAGE_N_OPS_INVALIDO: n_ops debe ser entero ≥0")
    if n_ops < 0:
        raise RuntimeError("USAGE_N_OPS_INVALIDO: n_ops debe ser entero ≥0")
    ahora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    proyecto_id = proyecto_id_de(cur)
    gen = _memoria_generacion(cur)
    version = version_motor_sello(cur.connection)
    # adjudicación (ADR-019 §2d): si el changeset referido YA está cerrado, la
    # fila nace con el veredicto HISTÓRICO del juez (telemetría retroactiva,
    # lección ExpeL); si está en curso (el que esta transacción creará), nace
    # PENDING y el juez la fija al cerrar.
    # Fase 9 (A9-B01, ADR-020 §1.1/§1.3): el retroactivo es CONVERGENTE — el
    # veredicto de la fila nace del outcome del juez cuando existe (ABORT_ESTADO
    # vs ABORT_ROJO ya clasificados; el estado del diario es solo fallback) y el
    # denominador del changeset referido se recalcula ABAJO, en la misma
    # transacción (el motor recalcula, no declara, ADR-019 §2c/ADR-002).
    veredicto = "PENDING"
    estado_cs = cur.execute("SELECT estado FROM changesets WHERE id=?",
                            (changeset_id,)).fetchone()
    if estado_cs is not None:
        outcome = cur.execute(
            "SELECT veredicto_final FROM changeset_outcome WHERE changeset_id=?",
            (changeset_id,)).fetchone()
        veredicto = (outcome[0] if outcome is not None
                     else ("COMMIT_VERDE" if estado_cs[0] == "aplicado" else "ABORT_ROJO"))
    cur.execute(
        "INSERT INTO system_pattern_usage (patron_id, changeset_id, proyecto_id, "
        "memoria_generacion, n_ops, veredicto_final, version_motor, ultimo_uso, "
        "estado, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?, 'active', ?, ?)",
        (patron_id, changeset_id, proyecto_id, gen, n_ops, veredicto, version,
         ahora, ahora, ahora))
    if estado_cs is not None:
        # Fase 9 (A9-B01, ADR-020 §1.1): el retroactivo RE-CONVERGE el
        # denominador del changeset referido EN LA MISMA TRANSACCIÓN — el motor
        # recalcula, no declara (ADR-019 §2c/ADR-002). Pre-V4 sin fila outcome:
        # el UPDATE no matchea y no se inventa nada (fail-closed, DEUDA-H24).
        cur.execute(
            "UPDATE changeset_outcome SET n_usos = "
            "(SELECT COUNT(*) FROM system_pattern_usage WHERE changeset_id = ?), "
            "ts = datetime('now') WHERE changeset_id = ?",
            (changeset_id, changeset_id))


def op_capability_retire(cur, op):
    """Fase 9 (A9-D08, ADR-020 §4): retiro gobernado de una capacidad
    absorbida — el complemento de capability_declare (event sourcing: el ciclo
    de vida cierra por la puerta, no borrando el archivo a mano). Reglas:
      1. exige 'autoriza' (decisión accepted): sin ella el abort es
         ESTRUCTURADO con el código del criterio (ABSORPTION_GATE_BYPASS),
         la misma regla que declare — retirar una capacidad también es
         absorber un cambio con impacto.
      2. fail-closed de coherencia física: si el archivo SIGUE presente en el
         motor → CAPABILITY_STILL_PRESENT — el par archivo-contrato se retira
         JUNTO (borrar solo el contrato dejaría el archivo sin ancla; borrar
         solo el archivo deja CONTRACT_ORPHAN permanente en el scan).
      3. borra la fila de contracts del archivo (DELETE en sesión del motor)
         y decae la arista 'autoriza' con motivo (event sourcing,
         dependency_deprecate como referencia de estilo).
      4. sin huérfanos (H07): la entidad lógica de la herramienta conserva
         una arista ACTIVA — el enum de tipo_arista es cerrado
         ('autoriza','implementa','valida','afecta','deriva') y esta fase NO
         lo extiende: se REUSA 'afecta' con motivo explícito (la decisión de
         retiro AFECTA a la herramienta retirada), decisión documentada en
         ADR-020 §4."""
    import os as _os
    import tgd_contract_scan as _S
    for cap in op["capabilities"]:
        if not cap.get("autoriza"):
            raise RuntimeError("ABSORPTION_GATE_BYPASS: capability_retire sin 'autoriza' — "
                               "todo retiro de capacidad absorbida exige la decisión "
                               "accepted de Nivel 1 que lo autoriza (ADR-011/ADR-013, "
                               "NEW-J, ADR-020 §4)")
        ruta = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), cap["archivo"])
        if _os.path.isfile(ruta):
            raise RuntimeError(f"CAPABILITY_STILL_PRESENT: {cap['archivo']!r} sigue presente "
                               "en el motor — retirar el archivo y el contrato en el MISMO "
                               "changeset (el par se retira junto, ADR-020 §4)")
        fila = cur.execute("SELECT estado FROM decisions WHERE id=?",
                           (cap["autoriza"],)).fetchone()
        if fila is None or fila[0] != "accepted":
            raise RuntimeError(f"capability_retire: autoriza {cap['autoriza']!r} no es una "
                               "decisión accepted — todo retiro exige autorización de "
                               "Nivel 1 (ADR-011, NEW-J, ADR-020 §4)")
        # la clave de contracts es la ruta relativa a la BASE (la misma forma
        # que extraer_contrato usa al declarar/sincronizar: ../01_Motor_SSoT/x.py)
        clave = _S.C.canon(_os.path.relpath(ruta, _os.path.dirname(_S.C.DB_PATH)))
        borradas = cur.execute("DELETE FROM contracts WHERE ruta_archivo=?", (clave,)).rowcount
        if borradas == 0:
            raise RuntimeError(f"capability_retire: {cap['archivo']!r} no tiene contrato "
                               "almacenado — declarar la capacidad antes de retirarla "
                               "(fail-closed)")
        motivo = cap.get("motivo", "retiro de capacidad absorbida (ADR-020 §4)")
        # decaer la arista de autorización (event sourcing: no se borra)
        cur.execute(
            "UPDATE dependencies SET estado='deprecated', motivo=? "
            "WHERE origen=? AND destino=? AND tipo_arista='autoriza' "
            "AND COALESCE(estado,'active')='active'",
            (motivo, cap["autoriza"], cap["archivo"]))
        # arista de retiro ACTIVA: reusa 'afecta' (enum cerrado, ADR-020 §4)
        cur.execute(
            "INSERT OR IGNORE INTO dependencies (origen, destino, tipo_arista, estado, "
            "motivo) VALUES (?,?, 'afecta', 'active', ?)",
            (cap["autoriza"], cap["archivo"],
             f"retira_decision: {motivo}"))


# ── F16 (ADR-027 §9/§7): las ops del registro de formas ──────────────────────
# Viven aquí (límite F13 de tgd_amend.py, 30/30 exports) y se registran en la
# puerta con su nombre tipado — precedentes #84 (pattern_usage_log) y #97
# (capability_retire). op_pattern_upsert ES la de la fase 7.5 EXTENDIDA con
# las 11 columnas V8: todo campo nuevo es opcional en la spec (los patrones
# clásicos y las siembras siguen pasando) pero validado fail-closed al usarse.

# F16 (C5/F16-RULES-EXEC): cotejo ejecutable — sql:<SELECT> o regex:<patrón>
def _cotejo_valido(cotejo: str) -> bool:
    c = str(cotejo or "")
    if c.startswith("sql:"):
        import re as _re
        cuerpo = c[4:].strip()
        if not cuerpo.lower().startswith("select") or ";" in cuerpo[:-1]:
            return False
        for prohibida in ("insert", "update", "delete", "drop", "alter", "create",
                          "pragma", "attach"):
            if prohibida in cuerpo.lower():
                return False
        return True
    if c.startswith("regex:"):
        try:
            import re as _re
            _re.compile(c[6:])
            return True
        except _re.error:
            return False
    return False


def op_pattern_upsert(cur, op):
    """Fase 7.5 (ADR-018) EXTENDIDA por F16 (ADR-027 §1): alta/actualización
    gobernada con la forma V8 — validación heredada fail-closed MÁS:
    canonical_shape JSON {requeridos, opcionales, subcampos}; semantic_rules
    [{regla, cotejo}] con cotejo EJECUTABLE sql:/regex: (C5); hashCodigo
    hex-64 anclado del módulo VIVO si la spec no lo trae; battery_proof
    {prueba, log} OBLIGATORIA para procedures (F16-PROC-ARBITER: P29/P30).
    success_count/first_seen/last_success son SOLO-MOTOR (C8)."""
    import json as _json
    import tgd_common as _C
    for p in op["patrones"]:
        pid = p.get("id", p.get("patron_id"))
        if not pid: raise RuntimeError("pattern_upsert: id")
        cat = p["categoria"]
        tipos_cat = _C.TAXONOMIA_CERRADA.get(cat)
        if tipos_cat is None:
            raise RuntimeError(f"pattern_upsert: categoria {cat!r} fuera de la taxonomía "
                               "cerrada (ADR-018; la taxonomía solo crece por enmienda)")
        if p["tipo"] not in tipos_cat:
            raise RuntimeError(f"pattern_upsert: tipo {p['tipo']!r} no pertenece a {cat}")
        ref = p["ref_decision"]
        fila = cur.execute("SELECT estado FROM decisions WHERE id=?", (ref,)).fetchone()
        if fila is None or fila[0] != "accepted":
            raise RuntimeError(f"pattern_upsert: ref_decision {ref!r} no existe o no está "
                               "accepted — todo patrón nace con autorización de Nivel 1 "
                               "(PATTERN_ORIGEN_GOBERNADO, ADR-018)")
        claves_ap = ("causa", "efecto")
        try:
            _obj_ap = _json.loads(p["antipatron"])
            if isinstance(_obj_ap, dict) and "ataque" in _obj_ap:
                claves_ap = ("ataque", "defensa_actual")
        except (ValueError, KeyError):
            pass
        for campo, claves in (("disparador", ("evento", "code", "hipotesis")),
                               ("antipatron", claves_ap),
                               ("solucion", ("macro_accion", "pasos", "verificacion")),
                               ("origen", ("fuente", "ref"))):
            try:
                obj = _json.loads(p[campo])
                if not isinstance(obj, dict):
                    raise ValueError("no es objeto")
            except ValueError as exc:
                raise RuntimeError(f"pattern_upsert: {campo} no es JSON de objeto válido "
                                   f"({exc}) — sin lenguaje humano en la memoria (ADR-018)")
            if campo == "disparador":
                usadas = [k for k in claves if k in obj]
                if len(usadas) != 1:
                    raise RuntimeError("pattern_upsert: disparador debe traer exactamente una "
                                       f"de {claves} (trajo {usadas})")
                continue
            faltan = [k for k in claves if k not in obj]
            if faltan:
                raise RuntimeError(f"pattern_upsert: {campo} falta las claves {faltan}")
        estado = p.get("estado", "active")
        if estado not in ("active", "refutado", "deprecated"):
            raise RuntimeError(f"pattern_upsert: estado {estado!r} inválido")
        confianza = p.get("confianza", 0.5)
        if not (isinstance(confianza, (int, float)) and 0.0 <= confianza <= 1.0):
            raise RuntimeError("pattern_upsert: confianza debe estar en [0,1]")
        severidad = p.get("severidad", "media")
        if severidad not in _C.PATRON_SEVERIDADES:
            raise RuntimeError(f"pattern_upsert: severidad {severidad!r} ∉ "
                               f"{list(_C.PATRON_SEVERIDADES)} (enum cerrado, curación "
                               "humana — ADR-019 §6a)")
        fuente = p.get("fuente_verificada")
        if fuente is not None:
            try:
                obj_fv = _json.loads(fuente) if isinstance(fuente, str) else fuente
                if not isinstance(obj_fv, dict):
                    raise ValueError("no es objeto")
            except (ValueError, TypeError) as exc:
                raise RuntimeError(f"pattern_upsert: fuente_verificada no es JSON de "
                                   f"objeto válido ({exc}) — ADR-019 §6a")
            claves_fv = set(obj_fv)
            if claves_fv != {"changeset_id", "ref_decision", "evidencia_ruta"}:
                raise RuntimeError("pattern_upsert: fuente_verificada exige EXACTAMENTE "
                                   f"{{changeset_id, ref_decision, evidencia_ruta}} (trajo "
                                   f"{sorted(claves_fv)}) — claves cerradas, ADR-019 §6a")
            cs_fv = obj_fv["changeset_id"]
            try:
                cs_fv = int(cs_fv)
            except (TypeError, ValueError):
                raise RuntimeError("pattern_upsert: fuente_verificada.changeset_id debe "
                                   "ser entero existente en el diario")
            if cur.execute("SELECT 1 FROM changesets WHERE id=?", (cs_fv,)).fetchone() is None:
                raise RuntimeError(f"pattern_upsert: fuente_verificada.changeset_id #{cs_fv} "
                                   "no existe en el diario — la procedencia exige "
                                   "transacción real (ADR-019 §6a)")
            ref_fv = obj_fv["ref_decision"]
            fila_ref = cur.execute("SELECT estado FROM decisions WHERE id=?",
                                   (ref_fv,)).fetchone()
            if fila_ref is None or fila_ref[0] != "accepted":
                raise RuntimeError(f"pattern_upsert: fuente_verificada.ref_decision "
                                   f"{ref_fv!r} no existe o no está accepted — "
                                   "procedencia con autorización de Nivel 1 (ADR-019 §6a)")
            ruta_ev = str(obj_fv["evidencia_ruta"])
            if ("/" in ruta_ev or "\\" in ruta_ev or ".." in ruta_ev
                    or ruta_ev.strip() == ""):
                raise RuntimeError("pattern_upsert: fuente_verificada.evidencia_ruta debe "
                                   "ser el NOMBRE CANÓNICO del archivo de log (sin barras "
                                   "ni ..): la ruta cruda NO viaja en la bóveda "
                                   "(chequeo ⑦, ADR-019 §6a)")
            base_ev = os.path.abspath(os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "04_Evidencia_Correcciones"))
            if not os.path.isfile(os.path.join(base_ev, ruta_ev)):
                raise RuntimeError(f"pattern_upsert: fuente_verificada.evidencia_ruta "
                                   f"{ruta_ev!r} no existe bajo 04_Evidencia_Correcciones/ "
                                   "— declarar evidencia REAL (fail-closed)")
            fuente = _json.dumps({"changeset_id": cs_fv, "ref_decision": ref_fv,
                                  "evidencia_ruta": ruta_ev}, ensure_ascii=False)
        # ── F16: las 11 columnas V8 (todas opcionales en spec, validadas al usarse)
        pattern_type = p.get("pattern_type", "operation")
        if pattern_type not in ("operation", "procedure"):
            raise RuntimeError(f"pattern_upsert: pattern_type {pattern_type!r} ∉ "
                               "('operation','procedure') (ADR-027 §1.1)")
        operation_type = p.get("operation_type")
        if pattern_type == "procedure" and operation_type is not None:
            raise RuntimeError("pattern_upsert: operation_type NULL si procedure (§1.2)")
        canonical_shape = p.get("canonical_shape")
        if canonical_shape is not None:
            try:
                cs_obj = _json.loads(canonical_shape) if isinstance(canonical_shape, str) \
                    else canonical_shape
                if not isinstance(cs_obj, dict):
                    raise ValueError("no es objeto")
                for k in cs_obj:
                    if k not in ("requeridos", "opcionales", "subcampos"):
                        raise ValueError(f"clave inesperada {k!r}")
                for lista in ("requeridos", "opcionales"):
                    if lista in cs_obj and not isinstance(cs_obj[lista], list):
                        raise ValueError(f"{lista} no es lista")
                for campo, esq in (cs_obj.get("subcampos") or {}).items():
                    if not isinstance(esq, dict) or "requeridos" not in esq \
                            or "opcionales" not in esq:
                        raise ValueError(f"subcampo {campo!r} malformado")
            except (ValueError, TypeError) as exc:
                raise RuntimeError(f"pattern_upsert: canonical_shape de {p['id']!r} "
                                   f"inválido ({exc}) — ADR-027 §1.3")
            canonical_shape = _json.dumps(cs_obj, ensure_ascii=False, sort_keys=True)
        semantic_rules = p.get("semantic_rules")
        if semantic_rules is not None:
            try:
                sr_obj = _json.loads(semantic_rules) if isinstance(semantic_rules, str) \
                    else semantic_rules
                if not isinstance(sr_obj, list):
                    raise ValueError("no es lista")
                for r in sr_obj:
                    if not isinstance(r, dict) or set(r) != {"regla", "cotejo"}:
                        raise ValueError("regla sin {regla, cotejo} exactas")
                    if not _cotejo_valido(r["cotejo"]):
                        raise ValueError(f"cotejo no ejecutable: {r['cotejo']!r}")
            except (ValueError, TypeError) as exc:
                raise RuntimeError(f"pattern_upsert: semantic_rules de {p['id']!r} "
                                   f"inválida ({exc}) — {{regla, cotejo}} con cotejo "
                                   "sql:/regex: (C5, F16-RULES-EXEC)")
            semantic_rules = _json.dumps(sr_obj, ensure_ascii=False)
        hash_codigo = p.get("hash_codigo")
        if hash_codigo is not None and not (isinstance(hash_codigo, str)
                and len(hash_codigo) == 64
                and all(ch in "0123456789abcdef" for ch in hash_codigo)):
            raise RuntimeError("pattern_upsert: hash_codigo debe ser sha256 hex-64 del "
                               "módulo donde vive op_<name> (drift — ADR-027 §1.5)")
        # F16: la procedencia NO es declarable — sin hash en la spec, la op lo
        # ancla del módulo VIVO donde vive op_<name> (recalculado; el drift es
        # detectable desde el nacimiento del patrón)
        if hash_codigo is None and pattern_type == "operation" and operation_type:
            import tgd_pattern_arbiter as _arb
            hash_codigo = C.file_sha256(_arb.modulo_de_op(operation_type))
        scope = p.get("scope", "proyecto")
        if scope not in ("universal", "proyecto"):
            raise RuntimeError(f"pattern_upsert: scope {scope!r} ∉ "
                               "('universal','proyecto') (N3, ADR-027 §1.9)")
        requiere = p.get("requiere_revalidacion", 0)
        if requiere not in (0, 1, True, False):
            raise RuntimeError("pattern_upsert: requiere_revalidacion ∈ (0,1) (N1)")
        # F16-PROC-ARBITER (C7): un procedimiento solo se acepta con PRUEBA DE
        # BATERÍA que re-ejecute el procedimiento y verifique sus postcondiciones
        # (P29: A y B con el mismo hash o aborta; P30: orden batería→FIX_REPORT→
        # publicación). Sin prueba, el alta del procedimiento aborta.
        if pattern_type == "procedure":
            bp = p.get("battery_proof")
            if not isinstance(bp, dict) or "prueba" not in bp or "log" not in bp:
                raise RuntimeError("pattern_upsert: pattern_type='procedure' exige "
                                   "battery_proof {prueba, log} — prueba de batería que "
                                   "re-ejecuta el procedimiento (F16-PROC-ARBITER, §5)")
            ruta_bp = os.path.abspath(os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "04_Evidencia_Correcciones", str(bp["log"])))
            if not os.path.isfile(ruta_bp):
                raise RuntimeError(f"pattern_upsert: battery_proof.log {bp['log']!r} no "
                                   "existe bajo 04_Evidencia_Correcciones/ (fail-closed)")
            with open(ruta_bp, encoding="utf-8") as f:
                contenido = f.read()
            if f"[CONFORME] {bp['prueba']}" not in contenido:
                raise RuntimeError(f"pattern_upsert: {bp['log']!r} no registra "
                                   f"[CONFORME] {bp['prueba']!r} (fail-closed)")
        cur.execute(
            "INSERT OR REPLACE INTO system_patterns (patron_id, categoria, tipo, "
            "disparador, antipatron, solucion, origen, confianza, frecuencia, estado, "
            "severidad, fuente_verificada, pattern_type, operation_type, canonical_shape, "
            "semantic_rules, hash_codigo, scope, requiere_revalidacion) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (pid, cat, p["tipo"], p["disparador"], p["antipatron"],
             p["solucion"], p["origen"], confianza, p.get("frecuencia", 1), estado,
             severidad, fuente, pattern_type, operation_type, canonical_shape,
             semantic_rules, hash_codigo, scope, int(bool(requiere))))


def _verificar_baseline_n0(cur):
    """N1 (PDR-008): el gate de absorción solo opera sobre una línea base N0
    congelada y firmada. La base vive en ssot_meta como JSON + sha256; toda
    adición o retiro posterior se declara en 'enmiendas' dentro de la MISMA
    línea base, de modo que el gate sea transaccional y fail-closed. No hay
    ventana de amnistía: sin base, la absorción no arranca."""
    import hashlib as _h
    raw = cur.execute("SELECT value FROM ssot_meta WHERE key='N0_BASELINE_JSON'"
                      ).fetchone()
    sha = cur.execute("SELECT value FROM ssot_meta WHERE key='N0_BASELINE_SHA256'"
                      ).fetchone()
    if not raw or not sha:
        raise RuntimeError("N1_BASELINE_MISSING: no hay línea base N0 congelada "
                           "(N0_BASELINE_JSON/SHA256); gobernar sobre terreno "
                           "desconocido está prohibido (PDR-008)")
    if _h.sha256(raw[0].encode("utf-8")).hexdigest() != sha[0]:
        raise RuntimeError("N1_BASELINE_MISSING: el sha256 de la línea base no "
                           "coincide con N0_BASELINE_SHA256 — la base fue mutada "
                           "sin enmienda (PDR-008)")
    base = json.loads(raw[0])
    actual = {
        "skills": [r[0] for r in cur.execute(
            "SELECT id FROM capabilities ORDER BY id")],
        "decisiones": [r[0] for r in cur.execute(
            "SELECT id FROM decisions WHERE estado='accepted' ORDER BY id")],
    }
    herr = [os.path.basename(r[0]) for r in cur.execute(
        "SELECT ruta_archivo FROM contracts WHERE generador='capability_declare' "
        "ORDER BY ruta_archivo")]
    if base.get("herramientas_sha256") != _h.sha256(
            "\n".join(herr).encode("utf-8")).hexdigest():
        raise RuntimeError("N1_BASELINE_MISSING: el conjunto de herramientas "
                           "declaradas cambió sin enmienda (PDR-008)")
    enm = {}
    for e in base.get("enmiendas", []):
        enm.setdefault(e.get("clase"), set()).add(e.get("id"))
    for clase, ids in actual.items():
        congelado = set(base.get(clase, []))
        extra = sorted(set(ids) - congelado - enm.get(clase, set()))
        faltan = sorted(congelado - set(ids))
        if extra or faltan:
            raise RuntimeError(
                f"N1_BASELINE_MISSING: {clase} fuera de la línea base "
                f"(nuevos={extra[:4]}, retirados={faltan[:4]}); declarar la "
                f"enmienda en N0_BASELINE_JSON dentro del MISMO changeset "
                f"(PDR-008)")


def op_absorcion_abrir(cur, op):
    """F16 (ADR-027 §7): ABRE la absorción de un legacy — cada patrón heredado
    entra como pattern_proposal PENDIENTE (la confianza se re-deriva, no se
    copia); changeset_absorcion = el changeset de ESTA transacción (C4)."""
    _verificar_baseline_n0(cur)
    absorcion_id = op["absorcion_id"]
    proyecto_origen = op["proyecto_origen_id"]
    patrones = op["patrones"]
    if not patrones:
        raise RuntimeError("absorcion_abrir: sin patrones heredados no hay absorción "
                           "(fail-closed, ADR-027 §7)")
    cs_previsto = int(cur.execute("SELECT COALESCE(MAX(id), 0) FROM changesets"
                                  ).fetchone()[0]) + 1
    ya = cur.execute("SELECT 1 FROM pattern_absorptions WHERE absorcion_id=?",
                     (absorcion_id,)).fetchone()
    if ya is not None:
        raise RuntimeError(f"absorcion_abrir: {absorcion_id!r} ya existe (fail-closed)")
    cur.execute(
        "INSERT INTO pattern_absorptions (absorcion_id, proyecto_origen_id, "
        "changeset_absorcion, estado, patrones_heredados) VALUES (?,?,?, 'abierta', ?)",
        (absorcion_id, proyecto_origen, cs_previsto, len(patrones)))
    import json as _json
    for p in patrones:
        if not isinstance(p, dict) or not p.get("patron_id"):
            raise RuntimeError("absorcion_abrir: cada patrón es dict con patron_id")
        proposal = {"patron_id": p["patron_id"], "absorcion_id": absorcion_id,
                    "categoria": p.get("categoria"), "tipo": p.get("tipo"),
                    "pattern_type": p.get("pattern_type", "operation"),
                    "operation_type": p.get("operation_type"),
                    "canonical_shape": p.get("canonical_shape"),
                    "semantic_rules": p.get("semantic_rules"),
                    "disparador": p.get("disparador"), "antipatron": p.get("antipatron"),
                    "solucion": p.get("solucion"), "origen": p.get("origen"),
                    "ref_decision": p.get("ref_decision"),
                    "scope": p.get("scope", "proyecto")}
        cur.execute(
            "INSERT INTO pattern_proposals (proposal, changeset_origen, scope, "
            "proyecto_id) VALUES (?,?,?,?)",
            (_json.dumps(proposal, ensure_ascii=False, sort_keys=True), cs_previsto,
             "proyecto", proyecto_id_de(cur)))


def op_absorcion_cerrar(cur, op):
    """F16 (ADR-027 §7): CIERRA la absorción — fail-closed: abierta; ≥3 ops
    tipadas aplicadas desde la apertura (umbral normativo); toda propuesta
    resuelta por el arbiter. Contadores recalculados (ADR-002), cierre por
    id de changeset (C4)."""
    absorcion_id = op["absorcion_id"]
    fila = cur.execute(
        "SELECT estado, changeset_absorcion, patrones_heredados FROM pattern_absorptions "
        "WHERE absorcion_id=?", (absorcion_id,)).fetchone()
    if fila is None or fila[0] != "abierta":
        raise RuntimeError(f"absorcion_cerrar: {absorcion_id!r} no existe o ya está "
                           f"{fila[0] if fila else 'ausente'} (fail-closed)")
    cs_apertura = int(fila[1])
    # F16 (desviación D-02): el umbral cuenta OPS TIPADAS del dominio en specs
    # APLICADAS post-apertura (el texto exige "3 ops tipadas mínimas", no 3
    # changesets) — el motor recalcula del diario, no declara
    ops_dominio = 0
    for (_sj,) in cur.execute(
            "SELECT spec_json FROM changeset_spec s JOIN changesets c "
            "ON c.id=s.changeset_id WHERE c.estado='aplicado' AND c.id>?",
            (cs_apertura,)).fetchall():
        try:
            _sp = json.loads(_sj)
        except ValueError:
            continue
        ops_dominio += sum(1 for o in _sp.get("operations", [])
                           if isinstance(o, dict) and o.get("op"))
    if ops_dominio < 3:
        raise RuntimeError(f"absorcion_cerrar: ops del dominio {ops_dominio} < 3 — umbral "
                           "normativo no alcanzado (ADR-027 §7)")
    import json as _json
    pendientes = 0
    aceptadas = rechazadas = 0
    for (prop_s,) in cur.execute(
            "SELECT proposal FROM pattern_proposals WHERE changeset_origen>=?",
            (cs_apertura,)).fetchall():
        try:
            prop = _json.loads(prop_s)
        except ValueError:
            continue
        if prop.get("absorcion_id") != absorcion_id:
            continue
        est = cur.execute("SELECT estado FROM pattern_proposals WHERE proposal=?",
                          (prop_s,)).fetchone()
        if est is None or est[0] == "pendiente":
            pendientes += 1
        elif est[0] == "aceptada":
            aceptadas += 1
        else:
            rechazadas += 1
    if pendientes:
        raise RuntimeError(f"absorcion_cerrar: {pendientes} propuesta(s) pendiente(s) — "
                           "arbitrar primero (tgd_pattern_arbiter.py --resolver, §3 ii)")
    cs_cierre = int(cur.execute("SELECT COALESCE(MAX(id), 0) FROM changesets"
                                ).fetchone()[0]) + 1
    cur.execute(
        "UPDATE pattern_absorptions SET estado='cerrada', patrones_aceptados=?, "
        "patrones_rechazados=?, ops_dominio_verificadas=?, changeset_cierre=? "
        "WHERE absorcion_id=?",
        (aceptadas, rechazadas, ops_dominio, cs_cierre, absorcion_id))


# ── El JUEZ: veredicto final y denominador (ADR-019 §2c/§2d) ────────────────

def veredicto_por_estado(estado_changeset: str) -> str:
    """Traduce el estado del diario de changesets al veredicto de telemetría:
    aplicado → COMMIT_VERDE; abortado → ABORT_ROJO (abort de check/validación)
    o ABORT_ESTADO (STATE_OUTDATED/TOCTOU: re-redactar, no un fallo del patrón).
    El detalle del motivo decide entre ROJO y ESTADO."""
    if estado_changeset == "aplicado":
        return "COMMIT_VERDE"
    return "ABORT_ROJO"


def veredicto_abort(detalle: str) -> str:
    """Abortado: clasifica ROJO (el changeset falló por sus datos/checks) vs
    ESTADO (el estado cambió debajo: STATE_OUTDATED / carrera de escritores —
    el uso no cuenta contra el patrón)."""
    d = str(detalle or "")
    if "STATE_OUTDATED" in d or "STATE_CHANGED_MID_VALIDATION" in d:
        return "ABORT_ESTADO"
    return "ABORT_ROJO"


def juez_cerrar_changeset(cur, changeset_id: int, estado: str, detalle: str = "",
                          n_ops: int = 0, spec=None):
    """Escritura del JUEZ al cerrar cada transacción (COMMIT o ABORT):
      1. UPDATE de las filas de uso PENDING de este changeset → veredicto final.
      2. INSERT de la fila changeset_outcome (denominador completo R3a) con el
         n_usos real (filas de uso de este changeset).
    Corre en sesión del motor, dentro de la MISMA transacción del changeset (o
    de la sesión de abort). El agente nunca invoca esto: lo llama aplicar_spec.
    n_ops: número de operaciones de la spec (spec es la fuente preferida).
    Base pre-V4 (tablas aún no creadas — p. ej. el ROLLBACK de la propia
    migración que las crea): no hay dónde escribir telemetría y NO se inventa:
    se omite sin tocar nada (fail-closed: cero filas falsas; DEUDA-H24)."""
    if not (C.tabla_existe(cur.connection, "system_pattern_usage")
            and C.tabla_existe(cur.connection, "changeset_outcome")):
        return
    if spec is not None:
        n_ops = _n_ops_spec(spec)
    veredicto = (veredicto_por_estado(estado) if estado == "aplicado"
                 else veredicto_abort(detalle))
    cur.execute(
        "UPDATE system_pattern_usage SET veredicto_final=?, updated_at="
        "datetime('now') WHERE changeset_id=? AND veredicto_final='PENDING'",
        (veredicto, changeset_id))
    # n_usos REAL: filas de uso (activas o retiradas) de este changeset — el
    # motor recalcula, no declara (ADR-002).
    fila = cur.execute("SELECT COUNT(*) FROM system_pattern_usage WHERE changeset_id=?",
                       (changeset_id,)).fetchone()
    n_usos_real = int(fila[0]) if fila else 0
    proyecto_id = proyecto_id_de(cur)
    gen = _memoria_generacion(cur)
    version = version_motor_sello(cur.connection)
    ahora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cur.execute(
        "INSERT OR REPLACE INTO changeset_outcome (changeset_id, proyecto_id, "
        "memoria_generacion, n_ops, n_usos, veredicto_final, version_motor, ts) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (changeset_id, proyecto_id, gen, n_ops, n_usos_real, veredicto, version, ahora))


def op_capability_upsert(cur, op):
    """C2 (ADR-074): siembra el registro de capacidades desde el archivo de datos
    (fuente + sha en la spec; jamas rutas del motor en la spec). Op en tgd_telemetry
    por el techo de exports (precedente #84/#97)."""
    import tgd_capability_registry as _reg
    _reg.sembrar_desde_fuente(cur, op["fuente"], op.get("fuente_sha256"))

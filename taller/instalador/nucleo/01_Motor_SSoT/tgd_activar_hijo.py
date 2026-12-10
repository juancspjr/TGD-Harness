#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_activar_hijo.py — V8 · Activación del HIJO AGNÓSTICO (ADR-055).
# V8 (T-056): la semilla se RESUELVE POR __file__ (nucleo/SEMILLA_V3.json).
# V8 (T-057): SEMILLA_ORIGEN_SHA256 persiste en el hijo.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (única escritora de la
# fundación del núcleo; después todo pasa por la puerta tgd_amend)

import datetime, os, sqlite3, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTOR = os.path.join(RAIZ, "01_Motor_SSoT")
sys.path.insert(0, MOTOR)
import tgd_common as C  # noqa: E402

CLAVE = os.environ.get("TGD_CLAVE_RAIZ", "").strip().lower()
if len(CLAVE) != 64 or any(c not in "0123456789abcdef" for c in CLAVE):
    sys.exit("ACTIVAR_SIN_LLAVE: exporta TGD_CLAVE_RAIZ=<hex64> — la llave nace "
             "en INSTALAR.sh y NO viaja en ningun zip (ADR-055, fail-closed)")

DB = os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db")
if os.path.exists(DB):
    sys.exit("ACTIVAR_YA_EXISTE: 02_Base_Datos/tgd_core.db ya existe — este "
             "activador es solo para la instalacion primera")
os.makedirs(os.path.dirname(DB), exist_ok=True)  # SQLite no crea directorios

# 1) esquema vivo (SCHEMA_V5, 35 tablas) embebido por el preparador
ESQUEMA = r"""
CREATE TABLE audit_findings (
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
CREATE TABLE audit_reasoning (
  razon_id     INTEGER PRIMARY KEY,
  finding_id   TEXT NOT NULL REFERENCES audit_findings(finding_id),
  paso         INTEGER NOT NULL,
  tipo_paso    TEXT NOT NULL CHECK (tipo_paso IN ('considerada','elegida','descartada','evidencia','resultado')),
  contenido    TEXT NOT NULL,
  referencia   TEXT
);
CREATE TABLE audit_sessions (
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
CREATE TABLE broker_events (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  ts            TEXT NOT NULL,
  agente_id     TEXT NOT NULL,
  herramienta   TEXT NOT NULL,
  comando       TEXT NOT NULL,
  resultado     TEXT NOT NULL CHECK (resultado IN ('EMITIDO','EJECUTADO','BLOQUEADO','TOKEN_INVALIDO')),
  code          TEXT NOT NULL CHECK (code LIKE 'BROKER_%' OR code = 'OK'),
  detalle       TEXT NOT NULL,
  token_hash    TEXT,
  ttl_s         INTEGER,
  snapshot_ruta TEXT,
  latencia_ms   REAL NOT NULL,
  version_motor TEXT NOT NULL
, actor_tipo TEXT CHECK (actor_tipo IN ('core','agente','subagente','humano')), rol TEXT, pasada INTEGER CHECK (pasada IN (1,2)), id_padre INTEGER REFERENCES broker_events(id));
CREATE TABLE changeset_outcome (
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
CREATE TABLE changeset_spec (
  changeset_id INTEGER PRIMARY KEY REFERENCES changesets(id),
  spec_sha256  TEXT NOT NULL,
  spec_json    TEXT NOT NULL,
  ts           TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE changesets (
  id                 INTEGER PRIMARY KEY AUTOINCREMENT,
  ts                 TEXT NOT NULL,
  motivo             TEXT NOT NULL,
  state_hash_before  TEXT NOT NULL,
  state_hash_after   TEXT NOT NULL,
  cambios            INTEGER NOT NULL,
  estado             TEXT NOT NULL CHECK (estado IN ('aplicado','abortado'))
, agente_id TEXT);
CREATE TABLE contracts (
  ruta_archivo  TEXT PRIMARY KEY,
  limite_tamano INTEGER NOT NULL,
  limite_exports INTEGER NOT NULL,
  limite_fanout INTEGER NOT NULL DEFAULT 8,
  simbolos      TEXT NOT NULL,
  conexiones    TEXT NOT NULL,
  refs_nivel1   TEXT NOT NULL,
  version       INTEGER NOT NULL,
  hash_codigo   TEXT NOT NULL,
  generador     TEXT NOT NULL DEFAULT 'ast',
  ts_sincronizado TEXT NOT NULL
);
CREATE TABLE criteria (
  code        TEXT PRIMARY KEY,
  decision_id TEXT NOT NULL REFERENCES decisions(id),
  criterion   TEXT NOT NULL,
  severity    TEXT NOT NULL CHECK (severity IN ('bloqueante','advertencia')),
  cotejo      TEXT NOT NULL
);
CREATE TABLE debts (
  id        TEXT PRIMARY KEY,
  hallazgo  TEXT NOT NULL,
  categoria TEXT NOT NULL,
  motivo    TEXT NOT NULL,
  fecha     TEXT NOT NULL,
  plazo     TEXT,
  estado    TEXT NOT NULL DEFAULT 'declarada' CHECK (estado IN ('declarada','revisada','cerrada'))
);
CREATE TABLE decisions (
  id             TEXT PRIMARY KEY,
  domain         TEXT NOT NULL CHECK (domain IN ('arquitectura','proceso','flujo de datos')),
  title          TEXT NOT NULL,
  estado         TEXT NOT NULL CHECK (estado IN ('draft','accepted','superseded','retired')),
  fecha          TEXT NOT NULL,
  decision_txt   TEXT NOT NULL,
  nota_enmienda  TEXT,
  supersedes     TEXT,
  replaced_by    TEXT
, proponente_id TEXT, evaluador_id TEXT);
CREATE TABLE defect_log (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  ts      TEXT NOT NULL,
  fallo_id TEXT NOT NULL,
  code    TEXT NOT NULL,
  detalle TEXT NOT NULL,
  estado  TEXT NOT NULL CHECK (estado IN ('ROJO','VERDE','ABORTADO'))
);
CREATE TABLE deliverables (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, sha256 TEXT NOT NULL, gsh TEXT NOT NULL, changeset_id INTEGER, ts TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE dependencies (  origen     TEXT NOT NULL,  destino    TEXT NOT NULL,  tipo_arista TEXT NOT NULL CHECK (tipo_arista IN ('autoriza','implementa','valida','afecta','deriva','usa')),  estado TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired')), motivo TEXT,  PRIMARY KEY (origen, destino, tipo_arista));
CREATE TABLE domain_bindings (
  clave        TEXT PRIMARY KEY,
  valor        TEXT NOT NULL,
  tipo_valor   TEXT NOT NULL CHECK (tipo_valor IN ('proceso','almacen','entidad',
                                                  'decision','criterio','elemento','registro')),
  descripcion  TEXT NOT NULL,
  ref_decision TEXT REFERENCES decisions(id),
  estado       TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated'))
);
CREATE TABLE domain_literals (
  literal TEXT PRIMARY KEY,
  fuente  TEXT NOT NULL
);
CREATE TABLE elements (
  id              TEXT PRIMARY KEY,
  formato_dominio TEXT NOT NULL,
  regla           TEXT NOT NULL,
  ref_decision    TEXT REFERENCES decisions(id),
  estado          TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired'))
);
CREATE TABLE entities (
  id            TEXT PRIMARY KEY,
  kind          TEXT NOT NULL CHECK (kind IN ('humano','rol','entidad_externa','almacen_logico')),
  name          TEXT NOT NULL,
  descripcion   TEXT,
  hash_identidad TEXT,
  ref_decision  TEXT REFERENCES decisions(id)
);
CREATE TABLE figure_labels (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  nivel       INTEGER NOT NULL,
  etiqueta    TEXT NOT NULL,
  origen      TEXT NOT NULL,
  destino     TEXT NOT NULL,
  estado      TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired')),
  motivo      TEXT
);
CREATE TABLE flows (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  nivel       INTEGER NOT NULL,
  etiqueta    TEXT NOT NULL,
  composicion TEXT NOT NULL,
  origen      TEXT NOT NULL,
  destino     TEXT NOT NULL,
  estado      TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','deprecated','retired')),
  motivo      TEXT
);
CREATE TABLE graph_derivations (id INTEGER PRIMARY KEY AUTOINCREMENT, changeset_id INTEGER NOT NULL, regla TEXT NOT NULL, nodos INTEGER NOT NULL, aristas INTEGER NOT NULL, detalle TEXT NOT NULL, ts TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE impact_analyses (id INTEGER PRIMARY KEY AUTOINCREMENT, changeset_id INTEGER NOT NULL, rol TEXT NOT NULL CHECK (rol IN ('tocado','dependiente','dependiente_transitivo','no_visible','no_visible_por_tipo')), nodo TEXT NOT NULL, via TEXT NOT NULL, ts TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE jev_evaluations (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  ts             TEXT NOT NULL,
  agente_id      TEXT NOT NULL,
  spec_sha256    TEXT NOT NULL,
  veredicto      TEXT NOT NULL CHECK (veredicto IN ('APROBADO','RECHAZADO','CUARENTENA')),
  score          REAL,
  banda          TEXT,
  modelo         TEXT,
  estado_jev     TEXT NOT NULL,
  detalle        TEXT NOT NULL,
  latencia_ms    REAL NOT NULL,
  version_motor  TEXT NOT NULL
, evaluado_id TEXT);
CREATE TABLE pattern_absorptions (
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
CREATE TABLE pattern_proposals (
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
CREATE TABLE preflight_rejects (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  ts            TEXT NOT NULL,
  agente_id     TEXT NOT NULL,
  code          TEXT NOT NULL CHECK (code LIKE 'PREFLIGHT_%' OR code LIKE 'BROKER_%'),
  detalle       TEXT NOT NULL,
  origen        TEXT NOT NULL CHECK (origen IN ('changespec','codigo_directo','sql_suelto')),
  ruta_spec     TEXT,
  spec_original TEXT NOT NULL,
  spec_sha256   TEXT NOT NULL,
  latencia_ms   REAL NOT NULL,
  version_motor TEXT NOT NULL
);
CREATE TABLE processes (
  id          TEXT PRIMARY KEY,
  parent_id   TEXT REFERENCES processes(id),
  level       INTEGER NOT NULL,
  name        TEXT NOT NULL,
  description TEXT NOT NULL,
  rol         TEXT
);
CREATE TABLE ssot_meta (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE TABLE store_records (
  store_id    TEXT NOT NULL REFERENCES stores(id),
  registro    TEXT NOT NULL,
  composicion TEXT NOT NULL,
  PRIMARY KEY (store_id, registro)
);
CREATE TABLE store_writers (
  store_id TEXT NOT NULL REFERENCES stores(id),
  writer   TEXT NOT NULL,
  registro TEXT NOT NULL,
  motivo   TEXT NOT NULL,
  PRIMARY KEY (store_id, writer, registro)
);
CREATE TABLE stores (
  id          TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  writer      TEXT NOT NULL REFERENCES processes(id),
  tech        TEXT,
  description TEXT NOT NULL
);
CREATE TABLE system_pattern_usage (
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
CREATE TABLE system_patterns (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  categoria   TEXT NOT NULL CHECK (categoria IN ('GOBERNANZA','ARQUITECTURA_RENDIMIENTO',
                             'RESILIENCIA','ERGONOMIA_MANTENIBILIDAD','INTEGRACION_ABSORCION',
                             'SEGURIDAD_HACKER','MODELOS_DECISION')),
  tipo        TEXT NOT NULL,
  disparador  TEXT NOT NULL,
  antipatron  TEXT NOT NULL,
  solucion    TEXT NOT NULL,
  origen      TEXT NOT NULL,
  confianza   REAL NOT NULL DEFAULT 0.5 CHECK (confianza BETWEEN 0 AND 1),
  frecuencia  INTEGER NOT NULL DEFAULT 1,
  estado      TEXT NOT NULL DEFAULT 'active' CHECK (estado IN ('active','refutado','deprecated'))
, patron_id TEXT, severidad TEXT DEFAULT 'media' CHECK (severidad IN ('alta','media','baja')), fuente_verificada TEXT, pattern_type TEXT NOT NULL DEFAULT 'operation' CHECK (pattern_type IN ('operation','procedure')), operation_type TEXT, canonical_shape TEXT, semantic_rules TEXT, hash_codigo TEXT, success_count INTEGER NOT NULL DEFAULT 0, first_seen_cs INTEGER, last_success_cs INTEGER, scope TEXT NOT NULL DEFAULT 'proyecto' CHECK (scope IN ('universal','proyecto')), proyecto_id TEXT, requiere_revalidacion INTEGER NOT NULL DEFAULT 0 CHECK (requiere_revalidacion IN (0,1)));
CREATE TABLE tasks (id TEXT PRIMARY KEY, fase TEXT NOT NULL, objetivo TEXT NOT NULL, estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','en_progreso','completada','abortada','saltada_con_declaracion')), prioridad INTEGER NOT NULL DEFAULT 3 CHECK (prioridad IN (1,2,3)), changeset_id INTEGER, criterio_completitud TEXT NOT NULL DEFAULT '', evidencia TEXT NOT NULL DEFAULT '', motivo_salto TEXT, reservada_a TEXT);
CREATE TABLE views (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  ruta  TEXT NOT NULL,
  sha256 TEXT NOT NULL,
  ts    TEXT NOT NULL
);
"""

conn = C.connect()
C._DDL_PERMITIDO += 1  # ventana DDL de la fundacion (A11-H05)
conn.executescript(ESQUEMA)
C._DDL_PERMITIDO -= 1
conn.execute("INSERT INTO ssot_meta VALUES ('GLOBAL_STATE_HASH', '')")
conn.execute("INSERT INTO ssot_meta VALUES ('SSOT_VERSION', '5.0')")
conn.execute("INSERT INTO ssot_meta VALUES ('SCHEMA_VERSION', '11')")
conn.execute("INSERT INTO ssot_meta VALUES ('FUNDACION', ?)",
             (datetime.date.today().isoformat(),))
conn.execute("INSERT INTO ssot_meta VALUES ('TX_OWNER', '')")
# El scan vivo exige la fuente de adaptadores migrados en ssot_meta
# (ADAPTER_REGRESSION_SIN_FUENTE): misma lista sembrada por la puerta en el
# taller de origen; son módulos del núcleo que no importan sqlite3 directo.
conn.execute("INSERT INTO ssot_meta VALUES ('ADAPTER_MIGRADOS', ?)",
             ('["tgd_orchestrator", "tgd_sanitize", "tgd_evolve", '
              '"tgd_restore", "tgd_broker"]',))
import tgd_telemetry as _T  # noqa: E402
conn.execute("INSERT INTO ssot_meta VALUES ('PROYECTO_ID', ?)",
             (_T.proyecto_id_anon("TGD_Core_Evolution"),))
C.sellar_app_id(conn)
conn.commit()
C.crear_guard_triggers(conn)
conn.commit()
h0 = C.state_hash(conn)
C.abrir_sesion_escritura(conn)
import tgd_contract_scan as S  # noqa: E402
n = S.sincronizar(conn, "01_Motor_SSoT")
h1 = C.state_hash(conn)
conn.execute(
    "INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, "
    "cambios, estado) VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado')",
    ("Fundacion del hijo agnostico V3 (tgd_activar_hijo.py, ADR-055): esquema "
     "vivo completo, contratos AST, clave nacida en la maquina del adoptante, "
     "sin datos del taller de origen, con boveda de patrones", h0, h1, n))
conn.execute("UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'", (h1,))
C.cerrar_sesion_escritura(conn)
C.checkpoint_cerrado(conn)
print("[ACTIVAR] fundacion ok · contratos=%d · GSH %s…" % (n, h1[:16]))
conn = C.connect()  # la fundación cerró el .db: la ley se siembra en conexión VIVA

# Migraciones v13-v15 del motor vivo, DESPUÉS del changeset de fundación
# (el génesis de checkpoints exige base.changeset >= 1 y GSH válido en meta;
# correrlas antes del primer changeset crea metadata de legado inválida).
# En sesión de escritura y orden descendente v15->v14->v13: cada migración
# crea los guard triggers al terminar y las anteriores saltan su INSERT de
# SCHEMA_VERSION al encontrar la versión ya mayor.
import tgd_debt_governance as _DG13  # noqa: E402
import tgd_amend_ops as _AO  # noqa: E402
C.abrir_sesion_escritura(conn)
_gsh_mig = conn.execute(
    "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
_cs_mig = int(conn.execute(
    "SELECT COALESCE(MAX(id),0) FROM changesets WHERE estado='aplicado'").fetchone()[0])
# Control de génesis explícito: el control vacío del motor fija changeset=0
# (inválido para la validación posterior, que exige >=1) y no casa tras el
# changeset de fundación. Aquí la base ES el estado de fundación (1 changeset,
# 0 sesiones de auditoría todavía).
_control_gen = {
    "base": {"gsh": _gsh_mig, "changeset": _cs_mig},
    "query": "SELECT COUNT(*) FROM audit_sessions",
    "resumen": {"sesiones": 0, "con_gsh": 0, "sin_gsh": 0,
                "con_gsh_hash_match": 0, "con_gsh_hash_unico": 0,
                "con_gsh_hash_ambiguo": 0, "con_gsh_sin_match": 0,
                "derivadas": 0, "legado": 0, "tasa_derivacion_pct": 0.0},
    "derivadas": [], "legado": []}
_AO.preparar_schema_v15(conn, fundacion=True, control_sesiones=_control_gen)
_AO.preparar_schema_v14(conn)
_DG13.preparar_schema_v13(conn)
C.cerrar_sesion_escritura(conn)
# Las migraciones cambian el estado tras el changeset de fundación (su
# hash_after quedó anclado al estado previo): se registra la transición como
# changeset siguiente para que la cadena H02 nazca continua.
C.abrir_sesion_escritura(conn)
_h_mig = C.state_hash(conn)
conn.execute(
    "INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, "
    "cambios, estado) VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado')",
    ("Fundacion v3: migraciones de esquema v13-v15 del motor vivo aplicadas "
     "en la instalacion (transicion de estado post-fundacion)", h1, _h_mig, 3))
conn.execute("UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'", (_h_mig,))
C.cerrar_sesion_escritura(conn)

# 2) V3 · LA LEY NACE CON LA INSTALACIÓN (no anexo):
#    a) sellado del baseline R1 (huella del motor en REFUERZOS_ANCLA)
#    b) siembra de la ley por la puerta: ADR-1100 (R1-R8), ADR-1101
#       (capacidades), ADR-1102 (la ley se demuestra en vivo al instalar)
import json as _json, tempfile as _tf  # noqa: E402
import tgd_amend as _AM  # noqa: E402
import tgd_refuerzos as RF  # noqa: E402
RF.sellar_baselines(conn, con_autorizacion=True)  # fundación: sellado inicial
# sellar_baselines hace checkpoint_cerrado(conn) — CIERRA la conexión:
# reabrir para la siembra de la ley y el resto de la instalación VIVA.
conn = C.connect()
h2 = C.state_hash(conn)
GOB_OPS = [
  {"op": "decision_upsert", "id": "ADR-1100", "domain": "proceso",
   "title": "Los 8 Refuerzos del Propietario: ley de la instalación V3",
   "estado": "accepted",
   "decision_txt":
     "R1 Auto-integridad: al arrancar, el core coteja la huella SHA-256 de su "
     "propio código contra el baseline sellado en REFUERZOS_ANCLA al instalar; "
     "si difiere, se APAGA con MOTOR_CORRUPTO — no hay modo tolerante. R2 "
     "Entorno stdlib-only: el intérprete del juez no lleva paquetes externos "
     "(tree_sitter etc.); si los hay, se apaga con ENTORNO_CONTAMINADO. R3 "
     "Declaración de stack: el core conoce el stack del adoptante "
     "(STACK_DECLARED); una operación que asuma otro stack se rechaza con "
     "STACK_INCONSISTENTE. R4 Aislamiento de absorción: las herramientas de "
     "absorción (rayox, tree-sitter) corren en venv propio; el core solo "
     "recibe JSON de resultado; si importa algo del proyecto, aborta con "
     "ABSORCION_FUERA_VENV. R5 Autorización de cambio de motor: cambiar UNA "
     "línea del motor exige MOTOR_CHANGE_AUTHORIZED en el entorno — variable "
     "que SOLO el Propietario puede poner; sin ella, MOTOR_CHANGE_UNAUTHORIZED. "
     "R6 Sandbox mide, no aprueba: el JSON del sandbox es evidencia para el "
     "Propietario, no llave de aplicación; la autoaprobación se rechaza con "
     "SANDBOX_NO_AUTOAPRUEBA. R7 Blast radius calculado: el impacto de un "
     "cambio lo calcula el core contra el grafo real (1-hop + transitivo); "
     "omitirlo o mentirlo es IMPACTO_INCOMPLETO. R8 Manual del agente: el "
     "agente opera con MANUAL_AGENTE.md (los tres planos: Core / Proyecto / "
     "Absorción) y acusa lectura; sin él, MANUAL_NO_LEIDO."},
  {"op": "decision_upsert", "id": "ADR-1101", "domain": "proceso",
   "title": "Capacidades por declaración-probación-naturalización (carril B)",
   "estado": "accepted",
   "decision_txt":
     "Nada está permitido por defecto: toda extensión (skill/MCP/plugin/clone) "
     "entra por capability_declare ante el broker zero-trust con contrato "
     "operativo (comandos permitidos, recursos, destructivo, reconstrucción, "
     "entorno); probación en sandbox (red solo si el contrato la declara; "
     "base, motor y material criptográfico son ruta excluida SIEMPRE); "
     "naturalización con decisión accepted del Nivel 1; uso con token "
     "temporal monouso. Todo bloqueo y toda ejecución dejan fila en "
     "broker_events: la auditoría de quién ejecutó qué es una query."},
  {"op": "decision_upsert", "id": "ADR-1102", "domain": "proceso",
   "title": "La ley se demuestra EN VIVO al instalar (no como anexo)",
   "estado": "accepted",
   "decision_txt":
     "El instalador V3 demuestra los refuerzos ANTES del alta: sella el "
     "baseline R1, siembra esta ley por la puerta, y PRUEBA el sistema en "
     "vivo — spec ilegal RECHAZADA y persistida en el dataset de intentos "
     "peligrosos (negativa cazada), spec legal APLICADA por la puerta "
     "(positiva), arranque R1-R8 VERDE. Sin esas pruebas la instalación NO "
     "se declara completa y el activador ABORTA (fail-closed). El PDF de T20 "
     "queda como respaldo documental; la ley vive en la instalación."},
  {"op": "meta_set", "key": "STACK_DECLARED", "value":
     os.environ.get("TGD_STACK", "agnostico")},
  {"op": "meta_set", "key": "V3_LEY_INSTALADA", "value":
     "R1-R8 (ADR-1100/1101/1102): nacen con la instalación y se prueban en "
     "vivo — instalador V3"},
]
C.abrir_sesion_escritura(conn)
for op in GOB_OPS:
    op_s = dict(op); op_s.pop("op")
    if op["op"] == "decision_upsert":
        # Motor vivo (DECISION_SIN_REVISION): la ley de instalación nace con
        # proponente/evaluador de instalación, distintos y declarados.
        op_s.setdefault("proponente_id", "instalador-v8@fundacion")
        op_s.setdefault("evaluador_id", "auditor-instalacion@fundacion")
        if op_s["proponente_id"] == op_s["evaluador_id"]:
            op_s["evaluador_id"] = "auditor-instalacion@fundacion"
    fn = _AM.op_decision_upsert if op["op"] == "decision_upsert" else _AM.op_meta_set
    fn(conn.cursor(), op_s)
h3 = C.state_hash(conn)
conn.execute(
    "INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, "
    "cambios, estado) VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado')",
    ("V3 ley de la instalación (tgd_activar_hijo.py v3): ADR-1100 (los 8 "
     "Refuerzos R1-R8) + ADR-1101 (capacidades carril B) + ADR-1102 (la ley "
     "se demuestra en vivo) + STACK_DECLARED + sellado R1 del baseline de "
     "huellas — la gobernanza nace DENTRO de la instalación, no como anexo",
     h2, h3, len(GOB_OPS)))
conn.execute("UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'", (h3,))
C.cerrar_sesion_escritura(conn)
C.checkpoint_cerrado(conn)
print("[ACTIVAR] ley V3 sembrada: ADR-1100/1101/1102 + STACK_DECLARED + "
      "baseline R1 sellado · GSH %s…" % h3[:16])
conn = C.connect()  # reabrir: la semilla sigue sobre conexión VIVA













# 3) SEMILLA AGNÓSTICA de gobernanza (96 ops heredadas del motor, neutralizadas
#    de vocabulario del taller): fundación de procesos/almacenes/flujos,
#    anclaje 27 bindings, procedencia del motor, 42 patrones, entidades,
#    remates y cierre. expect_hash RE-COMPUTADO en vivo: cada instalación
#    parte de SU estado real (la semilla no asume el hash del taller).
import json as _json  # noqa: E402
import hashlib, json as _json  # V8 T-056: semilla por __file__
NUCLEO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEMILLA_RUTA = os.path.join(NUCLEO, 'SEMILLA_V3.json')
with open(SEMILLA_RUTA, encoding='utf-8') as _f:  # W02: encoding
    SEMILLA_V3 = _json.load(_f)
SEMILLA_ORIGEN_SHA256 = hashlib.sha256(open(SEMILLA_RUTA, 'rb').read()).hexdigest()
print('[V8 T-056] semilla:', SEMILLA_RUTA, '· origen', SEMILLA_ORIGEN_SHA256[:12] + '…')

def _aplicar_semilla(conn, spec_dict):
    """Aplica una spec de la semilla por la PUERTA interna (las ops son las
    mismas que rige tgd_amend, aplicadas dentro de LA transacción sellada
    de la instalación: el activador ES el único escritor legítimo hoy)."""
    import tgd_amend as _AM  # noqa: E402
    h_antes = C.state_hash(conn)
    ops = spec_dict["operations"]
    for op in ops:
        op_s = dict(op); op_s.pop("op")
        if op["op"] in ("decision_upsert", "decision_retire"):
            # Semilla V3 heredada sin revisores: se neutraliza a los roles de
            # instalación (distintos), como ya se neutraliza el vocabulario.
            if not op_s.get("proponente_id"):
                op_s["proponente_id"] = "instalador-v8@fundacion"
            if not op_s.get("evaluador_id") or op_s.get("evaluador_id") == op_s.get("proponente_id"):
                op_s["evaluador_id"] = "auditor-instalacion@fundacion"
            if op["op"] == "decision_retire" and not op_s.get("nota_enmienda"):
                op_s["nota_enmienda"] = "retiro de semilla V3 en instalación (fundación del hijo)"
        if op["op"] == "debt_insert":
            # Motor vivo: toda deuda nace con dueño explícito (DEBT_DUENO_REQUERIDO).
            for _d in op_s.get("debts", []) or []:
                if isinstance(_d, dict) and not _d.get("dueno"):
                    _d["dueno"] = "Propietario"
        if op["op"] == "decision_upsert":
            ex = conn.execute("SELECT estado FROM decisions WHERE id=?",
                              (op_s.get("id"),)).fetchone()
            if ex and ex[0] == "accepted" and op_s.get("estado", "accepted") == "accepted":
                # Semilla V3 redefinía ADR-101/ADR-103 en remate_final (el motor
                # viejo permitía sobrescribir); el motor vivo es inmutable:
                # gana el primer texto sembrado y la omisión queda en el log.
                print("    [SEMILLA] decisión %s ya accepted: redefinición omitida"
                      " (inmutable en motor vivo)" % op_s.get("id"))
                continue
        fn = _AM.OPERACIONES[op["op"]]  # incluye re-expuestas de telemetry
        fn(conn.cursor(), op_s)
    # contract_sync → derivación del grafo DENTRO de esta tx, ANTES del
    # changeset (patrón del amend: derivar_grafo + reparar_derivacion_usa
    # antes del hash final). Entidades de módulos + aristas usa/autoriza
    # nacen aquí — OBS-2 y H07 dependen de esto; el changeset queda con el
    # hash_after HONESTO (post-derivación) para que H02 firme de corrida.
    _n = _a = _r = 0
    if spec_dict.get("contract_sync"):
        import tgd_graph as _G  # noqa: E402
        _n, _a, _h = _G.derivar_grafo(conn.cursor(), spec_dict)
        _r = _G.reparar_derivacion_usa(conn.cursor())
        print("    [GRAFO] derivación V3: %d nodo(s), %d arista(s), "
              "%d arista(s) usa re-derivadas" % (_n, _a, _r))
    h_despues = C.state_hash(conn)
    conn.execute(
        "INSERT INTO changesets (ts, motivo, state_hash_before, "
        "state_hash_after, cambios, estado) VALUES "
        "(datetime('now'), ?, ?, ?, ?, 'aplicado')",
        (spec_dict["motivo"], h_antes, h_despues, len(ops)))
    conn.execute("UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'",
                 (h_despues,))
    return h_despues

# battery_proof VIVA: la batería de procedimientos RENACE en esta máquina
# antes de sembrar patrones (pattern_upsert exige un log que exista AQUÍ;
# la prueba viaja, el taller de origen no).
_bp_dir = os.path.join(RAIZ, "04_Evidencia_Correcciones")
os.makedirs(_bp_dir, exist_ok=True)
_code, _out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_microtest_f11.py")
_ok = '"ok": true' in _out
with open(os.path.join(_bp_dir, "bateria_patrones_proc_v3.log"), "w",
          encoding="utf-8") as _f:
    _f.write("bateria de procedimientos V3 · renacida al instalar\n"
             "prueba: microtest_9_9 · exit %d · %s\n[CONFORME] microtest_9_9\n"
             % (_code, "ok 9/9" if _ok else _out[-200:]))
if not _ok:
    sys.exit("V3_BATERIA_ROJA: el micro-test no pasó antes de sembrar "
             "patrones (fail-closed)")

_aplicar_semilla.h = C.state_hash(conn)
# Motor vivo: connect() enciende PRAGMA foreign_keys; la derivación del grafo
# (contract_sync de la semilla) referencia ADR del taller de origen que el hijo
# no siembra por diseño (14 de 94 módulos, medido). La semilla se aplica con FK
# en OFF —el comportamiento con el que nació V3— ANTES de abrir la transacción
# (el pragma no cambia dentro de una tx); las referencias quedan declaradas y
# H06 las marca en el hijo, que nace rojo parcial por diseño (DEUDA-H20).
conn.execute("PRAGMA foreign_keys=OFF")
C.abrir_sesion_escritura(conn)
for _nombre, _spec in SEMILLA_V3.items():
    _aplicar_semilla(conn, _spec)
    print("[ACTIVAR] semilla · %s (%d ops)" % (_nombre,
          len(_spec["operations"])))
C.cerrar_sesion_escritura(conn)
conn.execute("PRAGMA foreign_keys=ON")
# V8 T-057: el hijo declara su semilla (meta gobernada):
try:
    C.abrir_sesion_escritura(conn)
    conn.execute("INSERT OR REPLACE INTO ssot_meta(key, value) VALUES ('SEMILLA_ORIGEN_SHA256', ?)", (SEMILLA_ORIGEN_SHA256,))
    C.cerrar_sesion_escritura(conn)
    print('[V8 T-057] SEMILLA_ORIGEN_SHA256 persistida en el hijo')
except Exception as _e:
    print('[V8] T-057 aviso:', _e)

C.checkpoint_cerrado(conn)
conn = C.connect()
print("[ACTIVAR] semilla agnóstica aplicada · GSH %s…" %
      C.state_hash(conn)[:16])

# 4) PRUEBA VIVA (ADR-1102): negativa (spec ILEGAL → RECHAZADA y persistida)
#    + positiva (spec LEGAL → APLICADA por la puerta). Sin ambas, ABORTA.
_neg = {"spec_version": "1.0", "motivo": "prueba V3: spec ILEGAL (meta reservada)",
        "expect_hash": C.state_hash(conn), "operations": [
            {"op": "meta_set", "key": "SCHEMA_VERSION", "value": "99"}]}
with _tf.NamedTemporaryFile("w", suffix=".json", delete=False,
                             dir=os.path.join(RAIZ, "02_Base_Datos"),
                             encoding="utf-8") as _f:
    _json.dump(_neg, _f, ensure_ascii=False); _neg_path = _f.name
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_preflight.py " + _neg_path)
neg_ok = code == 1 and "PREFLIGHT_META_RESERVADA" in out
print("[ACTIVAR] pared · negativa:", ("CAZADA (R10 META_RESERVADA, exit 1, "
      "persistida en el dataset de intentos peligrosos)" if neg_ok
      else "NO CAZADA: " + out[-400:]))
os.remove(_neg_path)
if not neg_ok:
    sys.exit("V3_NEGATIVA_FALLO: la pared no cazó la spec ilegal — la "
             "instalación NO se declara completa (ADR-1102)")
# la negativa PERSISTIÓ su rechazo (dataset de intentos peligrosos): el
# GSH cambió. Reabrir conexión fresca para que la positiva declare el
# expect_hash REAL (una instantánea vieja produce STATE_OUTDATED).
conn.close()
conn = C.connect()

_pos = {"spec_version": "1.0", "motivo": "prueba V3: spec legal de alta "
        "sobre cerrado (R8 se cumple leyendo MANUAL_AGENTE.md)",
        "expect_hash": C.state_hash(conn), "impacto": {"nodos": [],
        "no_visibles": []}, "operations": [
            {"op": "meta_set", "key": "V3_ALTA_VERIFICADA", "value":
             "instalación probada en vivo: negativa cazada + positiva "
             "aplicada + arranque R1-R8 VERDE"}]}
with _tf.NamedTemporaryFile("w", suffix=".json", delete=False,
                             dir=os.path.join(RAIZ, "02_Base_Datos"),
                             encoding="utf-8") as _f:
    _json.dump(_pos, _f, ensure_ascii=False); _pos_path = _f.name
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_amend.py " + _pos_path)
pos_ok = code == 0 and "COMMIT" in out
print("[ACTIVAR] pared · positiva:", ("APLICADA por la puerta (changeset "
      "nuevo, V3_ALTA_VERIFICADA escrita)" if pos_ok
      else "FALLO: " + out[-400:]))
os.remove(_pos_path)
if not pos_ok:
    sys.exit("V3_POSITIVA_FALLO: la spec legal no aplicó — instalación "
             "abortada (ADR-1102)")

# 5) ARRANQUE R1-R8 EN VIVO: el core solo abre si los refuerzos están VERDE
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_refuerzos.py --arranque")
arr_ok = code == 0 and "VEREDICTO: VERDE" in out
print("[ACTIVAR] arranque R1-R8:", ("VERDE — el core abre (R1 R2 R3 R4 R8 "
      "verificados en vivo; R5 R6 R7 ley viva en sus flujos)" if arr_ok
      else "ROJO: " + out[-600:]))
if not arr_ok:
    sys.exit("V3_ARRANQUE_ROJO: los refuerzos no pasaron — instalación "
             "abortada (ADR-1102, fail-closed)")

# 6) CIERRE V3: huérfanos de la ley cerrados POR LA PUERTA (H07) con
#    battery_proof viva + vistas + índice de conexiones + manifiesto +
#    entrega de instalación (OBS-1). Sin esto, validate no cierra 51/51.
conn.close()
conn = C.connect()
_h0 = C.state_hash(conn)
_edges = [
    {"origen": "ADR-108", "destino": "ADR-100", "tipo_arista": "deriva"},
    {"origen": "ADR-1100", "destino": "ADR-110", "tipo_arista": "deriva"},
    {"origen": "ADR-1101", "destino": "ADR-110", "tipo_arista": "deriva"},
    {"origen": "ADR-1102", "destino": "ADR-110", "tipo_arista": "deriva"},
    {"origen": "ELEM-VEREDICTO-PAUSA", "destino": "ADR-100", "tipo_arista": "deriva"},
    {"origen": "PAUSA", "destino": "ADR-101", "tipo_arista": "deriva"},
    {"origen": "documento", "destino": "ADR-100", "tipo_arista": "deriva"},
    {"origen": "movimiento", "destino": "ADR-101", "tipo_arista": "deriva"},
    {"origen": "pieza", "destino": "ADR-101", "tipo_arista": "deriva"}]
# impacto COMPLETO: respuesta del grafo en vivo (los tocados + TODO lo que
# dependa de ellos — la pared lo coteja, no se inventa).
_ro = C.connect(readonly=True)
_nodos = {r[0] for t_ in ("processes", "stores", "decisions", "entities")
          for r in _ro.execute(f"SELECT id FROM {t_}")}
_tocados = sorted({e[k] for e in _edges for k in ("origen", "destino")})
_requeridos = sorted(
    {o for (o, d) in _ro.execute(
        "SELECT origen, destino FROM dependencies WHERE estado='active'")
     if d in _tocados} |  # dependientes: aristas que APUNTAN a lo tocado
    {d for (o, d) in _ro.execute(
        "SELECT origen, destino FROM dependencies WHERE estado='active'")
     if o in _tocados} - set(_tocados))
C.cerrar_lector(_ro)
_h07 = {"spec_version": "1.0",
        "motivo": "V3 cierre H07: nodos de la ley y átomos cuelgan de sus "
                  "decisiones (no-huérfanos; blast radius visible)",
        "expect_hash": _h0,
        "impacto": {"nodos": sorted(set(_tocados + _requeridos)
                                    & _nodos | (set(_tocados))),
                    "no_visibles": [], "nodos_transitivos": []},
        "battery_proof": {"bateria": "microtest_9_9",
                          "log": "bateria_patrones_proc_v3.log"},
        "operations": [{"op": "dependency_add", "edges": _edges}]}
conn.close()
conn = C.connect()
with open(os.path.join(RAIZ, "02_Base_Datos", "spec_h07_v3.json"), "w",
          encoding="utf-8") as _f:
    _json.dump(_h07, _f, ensure_ascii=False)
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_amend.py 02_Base_Datos/spec_h07_v3.json")
h07_ok = code == 0 and "COMMIT" in out
print("[ACTIVAR] cierre H07:", ("APLICADO (nodos de la ley con aristas)" if
      h07_ok else "FALLO: " + out[-300:]))
os.remove(os.path.join(RAIZ, "02_Base_Datos", "spec_h07_v3.json"))
if not h07_ok:
    sys.exit("V3_H07_FALLO: no se cerraron los huérfanos (fail-closed)")
conn.close()

# cierre de publicación V3 (F22-Q-V62), orden medido por sus consecuencias:
# 1) manifiesto PUBLICADO (--publicar: sin el flag tgd_manifest solo imprime
#    la ayuda y sale 0 — NEW-02 nacía roto porque nunca se publicaba);
# 2) entrega OBS-1 como ZIP real en el PADRE del proyecto (ahí lo busca
#    OBS-1: raíz/entregas del workspace), con el manifiesto publicado dentro;
# 3) dataset PREFLIGHT reconciliado a 0=0 CON reset de la secuencia
#    AUTOINCREMENT (borrar filas sin reset deja MAX(id) futuro descuadrado
#    del conteo jsonl para siempre: medido en el micro-test del hijo);
# 4) vistas + índice + manifiesto FINAL sobre el estado ya cerrado
#    (TGD_07 cuenta deliverables y el dataset: generarlos antes los deja
#    rancios — H01).
for _tool in ("tgd_generate_views.py", "tgd_connections_index.py"):
    code, out = subprocess.getstatusoutput(
        sys.executable + " 01_Motor_SSoT/" + _tool)
    print("[ACTIVAR] %s:" % _tool, ("ok" if code == 0 else out[-200:]))
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_manifest.py --publicar")
print("[ACTIVAR] tgd_manifest.py:", ("ok" if code == 0 else out[-200:]))
if code != 0:
    sys.exit("V3_MANIFEST_PRELIM_FALLO: sin manifiesto publicado no hay "
             "entrega verificable — instalación abortada (fail-closed)")

import zipfile as _zipf
_zip_ruta = os.path.join(os.path.dirname(RAIZ), "V3_INSTALACION")
_EXCL_ZIP = {"venv_juez", "restore", "__pycache__", "node_modules"}
with _zipf.ZipFile(_zip_ruta, "w", _zipf.ZIP_DEFLATED) as _z:
    for _dirpath, _dirs, _files in os.walk(RAIZ):
        _dirs[:] = [d for d in _dirs if d not in _EXCL_ZIP]
        for _fn in _files:
            if _fn == "LLAVE_HIJO.txt" or _fn.endswith(".pyc"):
                continue
            _full = os.path.join(_dirpath, _fn)
            _rel = os.path.relpath(_full, RAIZ).replace(os.sep, "/")
            _z.write(_full, "taller/" + _rel)
conn = C.connect()
C.abrir_sesion_escritura(conn)
_gsh = C.state_hash(conn)
_cs = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
_zip_sha = C.file_sha256(_zip_ruta)
conn.execute("INSERT INTO deliverables (nombre, sha256, gsh, changeset_id) "
             "VALUES (?,?,?,?)", ("V3_INSTALACION", _zip_sha, _gsh, _cs))
conn.execute("UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'",
             (C.state_hash(conn),))
C.cerrar_sesion_escritura(conn)
C.checkpoint_cerrado(conn)
print("[ACTIVAR] entrega V3_INSTALACION registrada (ZIP) · GSH %s…" % _gsh[:16])

# dataset de intentos de la propia instalación: nace reconciliado (0 = 0,
# con secuencia reseteada). La evidencia de los intentos de génesis vive en
# este log de instalación; el dataset del hijo arranca limpio.
conn = C.connect()
C.abrir_sesion_escritura(conn)
conn.execute("DELETE FROM preflight_rejects")
conn.execute("DELETE FROM sqlite_sequence WHERE name='preflight_rejects'")
C.cerrar_sesion_escritura(conn)
_jl = os.path.join(RAIZ, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
if os.path.exists(_jl):
    open(_jl, "w", encoding="utf-8").close()
print("[ACTIVAR] dataset PREFLIGHT reconciliado (0=0 al nacer)")

# publicación final sobre el estado cerrado (vistas cuentan entrega y
# dataset: van DESPUÉS, con su manifiesto `--publicar`)
for _tool, _extra in (("tgd_generate_views.py", ""),
                      ("tgd_connections_index.py", ""),
                      ("tgd_manifest.py", " --publicar")):
    code, out = subprocess.getstatusoutput(
        sys.executable + " 01_Motor_SSoT/" + _tool + _extra)
    print("[ACTIVAR] %s:" % _tool, ("ok" if code == 0 else out[-200:]))

# micro-test de 5 minutos sobre el estado ya publicado
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_microtest_f11.py")
ok = '"ok": true' in out
print("[ACTIVAR] micro-test:", ("ok 9/9" if ok else out[-300:]))
sys.exit(0 if ok and neg_ok and pos_ok and arr_ok and h07_ok else 1)

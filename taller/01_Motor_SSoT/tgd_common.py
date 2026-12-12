#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_common.py — Núcleo compartido del motor SSoT del TGD (Taller 3.0).
# Cabecera de conexiones (Ley del Código, ADR-003):
#   - sqlite3 -> tgd_core.db (única escritura por sesión de motor: tgd_amend.py /
#     tgd_apply_change.py / diarios designados; resto: lectura con query_only)
#   - hashlib/hmac -> GLOBAL_STATE_HASH, token TX_OWNER y firma del manifiesto (ADR-015)
# Autoriza: ADR-010 (SSoT), ADR-001 (formato canónico), ADR-012 (guard TX_OWNER),
#   ADR-015 (raíz de confianza: guard total 18 tablas, token nonce:HMAC, sello
#   application_id y manifiesto firmado — NEW-01/NEW-02).
# Implementa el proceso: P1 (acceso a D1-lógico) y P6 (cotejo determinista).
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from pathlib import Path, PurePath


# ── F22-Q-V8.2 (ADR-068): frontera identidad/acceso — una función, un lugar ──
# IDENTIDAD es lo que el sistema RECUERDA (claves de BD: contracts.ruta_archivo,
# dependencies, entities, views, deliverables, ssot_meta con ruta): siempre
# POSIX, invariante al SO. ACCESO es cómo ALCANZA el disco: separador nativo.
# Hardcodear = colapsar identidad y acceso en una sola constante (H3 medido:
# relpath/join nativo → en Windows la clave lleva '\' → 43+43 = 86 defectos).

def canon(p) -> str:
    """IDENTIDAD: siempre POSIX, invariante al SO. Va a la BD (claves, nodos, rutas)."""
    return PurePath(str(p).replace('\\', '/')).as_posix()


def disco(p):
    """ACCESO: separador nativo. Va al filesystem, jamás a una clave de BD."""
    return Path(str(p).replace('\\', '/'))


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ── F22-Q-V8.3 (pliego §3.3): resolución de raíz por MARCADORES, no rutas ──

def descubrir_raiz(inicio=None):
    """Sube desde __file__ o cwd buscando los marcadores del taller/paquete.
    Nunca una ruta absoluta escrita en el código. Devuelve None si no halla
    → el caller emite NO_VERIFICADO con las rutas que buscó."""
    import pathlib as _pl
    p = _pl.Path(inicio or __file__).resolve()
    for c in [p, *p.parents]:
        if (c / "02_Base_Datos" / "tgd_core.db").exists():          # taller
            return c
        if (c / "LLAVES").is_dir() and (c / "ESTADO_CUSTODIA.json").exists():  # paquete
            return c
        # forma del paquete V8.2/V8.3: motor_* junto a hijo_generado/ e LLAVES
        if (c / "hijo_generado").is_dir() and (c / "LLAVES").is_dir():
            return c
    return None
# Layout canónico del paquete de auditoría: la base vive en 02_Base_Datos/.
# El layout original de desarrollo (base junto al motor) queda como respaldo.
# H13: se prefiere el layout del paquete; el resolutor ya no "prefiere la
# ubicación antigua" al sembrar desde cero.
_CANDIDATOS_DB = [
    os.path.abspath(os.path.join(BASE_DIR, "..", "02_Base_Datos", "tgd_core.db")),
    os.path.abspath(os.path.join(BASE_DIR, "..", "tgd_core.db")),
    os.path.abspath(os.path.join(BASE_DIR, "tgd_core.db")),
]
DB_PATH = next((p for p in _CANDIDATOS_DB if os.path.exists(p)), _CANDIDATOS_DB[0])

# Orden canónico de tablas para el dump determinista ( blast radius / hash de estado ).
# SOLO estado gobernado: los diarios (defect_log, changesets, views) y ssot_meta
# quedan FUERA — registrar un veredicto no puede invalidar el trabajo en curso
# de un agente que recibió el hash inyectado. Su integridad la garantiza el
# guard total de ADR-015 (disparadores + firma del manifiesto), no el hash.
TABLES = [
    ("decisions", "id"),
    ("criteria", "code"),
    ("processes", "id"),
    ("stores", "id"),
    ("elements", "id"),
    ("store_records", "store_id, registro"),
    ("domain_literals", "literal"),
    ("flows", "id"),
    ("figure_labels", "id"),
    ("dependencies", "origen, destino, tipo_arista"),
    ("contracts", "ruta_archivo"),
    ("entities", "id"),
    ("store_writers", "store_id, writer"),
    ("debts", "id"),
    ("domain_bindings", "clave"),
    ("system_patterns", "id"),
    # Fase 8 (ADR-019, SCHEMA_V4): telemetría de uso de la memoria — GOBERNADA
    # (entra al dump canónico, al GLOBAL_STATE_HASH y al ancla de contadores del
    # manifiesto): un evento de uso es una fila por (patrón, changeset).
    ("system_pattern_usage", "id"),
    # F22-L (TAREA 2, ADR-039): gobernanza de tareas — GOBERNADA por las mismas
    # tres razones que system_patterns_usage (dump canónico + GSH + ancla de
    # contadores + guard): una tarea es ESTADO del taller, no registro de
    # trabajo en curso (los diarios son para lo que crece sin invalidar el
    # expect_hash de un agente en vuelo; una tarea pendiente que no invalida
    # al agente es una tarea que nadie gobierna — F22-L la hace exigible).
    ("tasks", "id"),
    # Correcciones append-only de enlaces tarea→changeset: conservan el original
    # abortado y el aplicado equivalente sin reescribir la tarea.
    ("task_link_corrections", "id"),
    # F22-Q-V45: registro de capacidades GOBERNADO (guard de escritura + GSH).
    # Antes: 0 triggers trg_guard_*, mutables por SQL directo sin TX_OWNER, y
    # capabilities/capability_criteria fuera del dump canonico.
    ("capabilities", "id"),
    ("capability_criteria", "capability_id, criterion_code"),
    ("capability_modules", "capability_id, ruta_archivo"),
    ("capability_ops", "capability_id, op"),
    ("capability_checks", "capability_id, check_code"),
    ("capability_edges", "origen, destino, tipo"),
    # capability_coverage retirada en C2 (2026-12-11): 0 escritores en todo
    # el arbol; una tabla gobernada sin productor no es cobertura de nada.
    # El DROP vive en la migracion v18 del amend (tgd_amend.aplicar_spec).
]
# Diarios y metadatos (ADR-015, NEW-01): también llevan guard de disparadores.
# Fase 8 (ADR-019): changeset_outcome es un DIARIO DEL JUEZ (una fila por
# changeset cerrado, con o sin consulta de memoria — denominador R3a): crece con
# cada transacción cerrada y NO debe invalidar el hash de estado de un agente
# trabajando, igual que changesets. Por eso NO va a TABLES.
# Fase 11 (changeset #120, D-03): preflight_rejects es el DIARIO del Dataset de
# Intentos Peligrosos (carril A — misma lógica: registrar un rechazo no puede
# invalidar el expect_hash de un agente en vuelo). Segunda línea permitida sin
# cambio de lógica en este archivo, siguiendo el precedente V4 de fase 8.
# Fase 12: dos diarios más bajo guard total — changeset_spec (A11-H06: la
# spec aceptada se persiste) y jev_evaluations (A12-N02: la migración v5c
# declaraba "régimen TABLAS_DIARIO, guard total" pero nunca se añadió aquí —
# el diario de JEV era escribible por SQL crudo sin traza, AT-16/AT-16c).
TABLAS_DIARIO = ("ssot_meta", "changesets", "views", "defect_log", "changeset_outcome",
                 "preflight_rejects", "broker_events", "changeset_spec", "jev_evaluations",
                 # Fase 13 (A13-N04, ADR-024): diario de auditoría nativo — 3
                 # tablas EAGER (regla adenda v13.1). Guard total NEW-01
                 # (78+9=87 disparadores sobre 29 tablas), fuera del GSH.
                 "audit_sessions", "audit_findings", "audit_reasoning",
                 # Fase 16 (ADR-027 §8, decisión N5 de la R4): dos diarios más
                 # — propuestas del extractor y absorciones de proyectos legacy.
                 # Guard total 87 -> 93 disparadores / 29 -> 31 tablas; FUERA del
                 # dump canónico y del GSH (registrar trabajo en curso no
                 # invalida el expect_hash de un agente en vuelo; precedentes
                 # #156 y #131). TABLES no se toca.
                 "pattern_proposals", "pattern_absorptions",
                 # F21 (ADR-031 §registro): diario del análisis de impacto —
                 # el motor escribe por changeset la RESPUESTA del grafo
                 # (tocados, dependientes, no visibles), no la afirmación de
                 # la spec. Guard total 93 -> 96 disparadores / 31 -> 32
                 # tablas; FUERA del dump canónico y del GSH (mismo régimen
                 # que los diarios de fase 16: registrar el análisis no
                 # invalida el expect_hash de un agente en vuelo).
                 "impact_analyses",
                  # Bloques append-only de diarios/evidencia (ADR-CHECKPOINT-BLOCKS-1244).
                  "checkpoint_blocks", "checkpoint_coverage", "checkpoint_artifacts",
                 # F22-I (ADR-038 §OBS-1): registro de ZIPs entregados — el
                 # taller sabe cuál es su último estado entregado y validate
                 # lo coteja (DELIVERED == RUNNING). Guard total 96 → 99
                 # disparadores / 32 → 33 tablas; FUERA del GSH (registrar
                 # una entrega no invalida el expect_hash de un agente en
                 # vuelo; mismos precedentes #131/#156/impact_analyses).
                 "deliverables",
                 "graph_derivations",
                 # Excepciones/techos tipados, firmados y caducos.
                 "exception_registry", "cache_entries", "cache_access",
                 # Ciclo C1 calidad (2026-12-11, decision del Propietario):
                 # jev_receipts_v2 es el DIARIO del juez externo (81 recibos,
                 # unica etiqueta externa del dataset) — misma historia que
                 # jev_evaluations en Fase 12: declarada diario y nunca anadida
                 # aqui; escribible por SQL crudo sin traza hasta hoy. Guard
                 # total +3 disparadores / 51 -> 52 tablas en regimen diario;
                 # FUERA del GSH (registrar un recibo no invalida el
                 # expect_hash de un agente en vuelo).
                 "jev_receipts_v2")

# ── Fase 7.5 (ADR-017, Oleada C — NEW-F/META-3) ─────────────────────────────
# BINDINGS_REQUERIDOS: mapa check → tupla de claves que ese check de dominio
# exige sembradas y activas en domain_bindings. EL INVARIANTE VIVE EN EL
# CÓDIGO; EL NOMBRE VIVE EN LA BASE: cada check conserva la RELACIÓN (quien
# calcula ≠ quien firma; el derivado se reconstruye desde su fuente…) y lee de
# aquí QUÉ nodos del proyecto cumplen cada rol. NEW-04 (DOMINIO_ANCLADO) lo
# verifica fail-closed: falta de binding → ROJO DOMINIO_SIN_ANCLAR.
BINDINGS_REQUERIDOS = {
    "F03": ("decision_absorcion",),
    "F04": ("decision_grafo", "criterio_fail_closed"),
    "F05": ("almacen_evidencia", "almacen_derivado"),
    "F06": ("decision_despliegue",),
    "F07": ("proceso_gate", "proceso_juez", "almacen_acta"),
    "F08": ("almacen_registro_canonico", "proceso_escritor_unico"),
    "F10": ("proceso_generador_readme", "proceso_publicador"),
    "F11": ("almacen_acta", "registro_acta"),
    "F12": ("almacen_cola_humana",),
    "F13": ("decision_limites_contrato", "criterio_fanout"),
    "F14": ("proceso_notificador_pausa", "entidad_propietario"),
    "A01": ("decision_tests_efimeros",),
    "A02": ("almacen_grafo", "proceso_sincronizador"),
    "A03": ("decision_sla", "criterio_sla"),
    "A04": ("proceso_cotejo", "criterio_gate_objeciones"),
    "DFD-3": ("elemento_veredicto",),
}
# Resolución tipo_valor → (tabla, columna) donde el valor debe existir
# (NEW-04 regla 2: cada valor resuelve a un nodo EXISTENTE del tipo declarado).
TIPO_VALOR_TABLA = {
    "proceso": ("processes", "id"),
    "almacen": ("stores", "id"),
    "entidad": ("entities", "id"),
    "decision": ("decisions", "id"),
    "criterio": ("criteria", "code"),
    "elemento": ("elements", "id"),
    "registro": ("store_records", "registro"),
}

# ── Fase 7.5 (ADR-018, Oleada E — META-7) ────────────────────────────────────
# TAXONOMIA_CERRADA de system_patterns: clasifica por TIPO DE PROBLEMA DE
# GOBIERNO, jamás por tecnología o dominio (el motor no sabe que existen
# "React" ni "3D"). Solo crece por enmienda a ADR-018.
TAXONOMIA_CERRADA = {
    "GOBERNANZA": ("concurrencia", "cadena_estado", "integridad_contratos",
                   "refactor_sobre_limite", "cableado_dominio", "escritura_gobernada",
                   # Fase 16 (ADR-027 §12, enmienda ADR-018 changeset #176): la
                   # forma canónica de operaciones y procedimientos de spec pasa
                   # a ser problema de gobierno registrable (memoria de formas).
                   "forma_operacion", "forma_procedimiento"),
    "ARQUITECTURA_RENDIMIENTO": ("capacidad_guard", "fanout_proceso", "indice_datos"),
    "RESILIENCIA": ("rollback_por_constraint", "manejo_errores", "fallo_externo",
                    "publicacion_una_corrida"),
    "ERGONOMIA_MANTENIBILIDAD": ("documentacion_ejecutable", "estructura_adr",
                                 "division_archivos"),
    "INTEGRACION_ABSORCION": ("sandbox_herramienta", "adaptacion_esquema",
                              "onboarding_proyecto"),
    "SEGURIDAD_HACKER": ("fuga_secretos", "entropia_insuficiente", "siembra_ajena",
                         "absorcion_sin_puerta", "desincronizacion_publicaciones",
                         "reprogramacion_instrucciones", "carrera_escritores"),
    "MODELOS_DECISION": ("verdad_antes_que_codigo", "prohibicion_amnistia",
                         "deuda_declarada"),
}

# ── Fase 7.5 (META-5, fail-closed de versiones de esquema) ───────────────────
# Versión de esquema que ESTE código soporta. Debe coincidir con ssot_meta
# SCHEMA_VERSION de la base sobre la que opera; una base con versión MAYOR es
# de un motor futuro y se rechaza antes de cualquier veredicto o escritura
# (SCHEMA_FUTURE_REJECTED, ADR-017). Cada preparar_schema_vN exige changeset.
# Fase 11 (changeset #120, D-03): SCHEMA_V5 — diario preflight_rejects (el
# motor ya soporta la base que su propio preflight migra). Línea declarada sin
# cambio de lógica, mismo precedente que el salto 4 de fase 8.
# Fase 12 (A11-H06): SCHEMA_V6 — diario changeset_spec (la spec aceptada se
# persiste íntegra; misma línea declarada, mismo precedente v4/v5).
# Fase 13 (A13-N04, ADR-024): SCHEMA_V7 — diario de auditoría nativo
# (audit_sessions/audit_findings/audit_reasoning, EAGER). El motor que
# introduce la migración soporta lo que migra.
# Fase 16 (ADR-027 §1/§8, SCHEMA_V8): 11 columnas de forma en system_patterns
# + los diarios pattern_proposals y pattern_absorptions. El motor que
# introduce la migración soporta lo que migra.
# F22-I (ADR-037): SCHEMA_V9 — el enum de tipo_arista gana 'usa'
# (recreada la tabla: SQLite no puede ALTER de un CHECK). El motor que
# introduce la migración soporta lo que migra (precedente v4–v8).
# F22-C (CS-B, ADR-035): SCHEMA_V10 — el enum de rol de impact_analyses
# gana 'dependiente_transitivo' (misma técnica de tabla recreada).
# Calidad C2 (2026-12-11): SCHEMA_V18 — retiro de capability_coverage
# (tabla gobernada sin escritor; DROP en la TX del amend, v17->v18).
SCHEMA_VERSION_SOPORTADA = 18

# ── Raíz de confianza (ADR-015) ──────────────────────────────────────────────
# Sello de procedencia: marca el archivo como producido por este motor. Lo fijan
# SOLO las puertas de escritura (tgd_amend.py, tgd_init.py al sembrar y
# tgd_apply_change.py en su papel histórico); los lectores lo verifican.
APP_ID = 0x54474433  # 'T','G','D','3' = 1413956659
# v17 (DECISIÓN DEL PROPIETARIO firmada — mitigación ⑤b, enmienda ADR-022):
# la clave raíz vive en la variable de entorno TGD_CLAVE_RAIZ del proceso,
# NUNCA en el código — el ataque «leer el zip y encontrar la llave» queda
# bloqueado; «leer el proceso» sigue posible (mismo usuario/root) y HSM/KMS
# queda diferido con trigger T5 (primer cliente pagando o requisito de
# compliance). La deuda DEUDA-H15 sale del código sin cerrar la discusión de
# fondo (ADR-014). Firma el manifiesto (NEW-02) y los tokens de sesión
# (NEW-01); sin clave, el motor no arranca (fail-closed).
CLAVE_RAIZ = os.environ.get("TGD_CLAVE_RAIZ", "").encode()
if not CLAVE_RAIZ:
    raise RuntimeError("TGD_CLAVE_RAIZ ausente en el entorno del proceso: el motor "
                       "no arranca sin clave raíz (fail-closed, v17 — mitigación "
                       "⑤b, enmienda ADR-022)")

# ── Conjunto canónico de vistas (ADR-015 (7), NEW-C fase 6) ──────────────────
# La biyección de publicaciones exige TRES conjuntos idénticos: lo publicado en
# la tabla views, lo regenerable por tgd_generate_views.generar_contenidos y los
# archivos presentes en 03_Documentacion_Vistas. Esta lista ES el conjunto
# regenerable declarado por el motor (fail-closed: tgd_generate_views aborta si
# generar_contenidos no produce EXACTAMENTE estas rutas). Las rutas son
# relativas al directorio de vistas, con prefijo de subdirectorio explícito.
VISTAS_CANONICAS = frozenset({
    "TGD_01_ADRs.md",
    "TGD_02_PDRs.md",
    "TGD_03_DFDs.md",
    "TGD_07_SSoT_DB.md",
    "README.md",
    "mermaid/nivel0.mmd",
    "mermaid/nivel1.mmd",
    "mermaid/nivel2.mmd",
    "mermaid/nivel3.mmd",
    "mermaid/er_ssot.mmd",
    "mermaid/nivel4_gobernanza.mmd",
    "mermaid/nivel5_linaje.mmd",
    "mermaid/mapa_capacidades.mmd",
    "mermaid/mapa_deudas.mmd",
    "mermaid/mapa_patrones.mmd",
    "mermaid/flujo_puerta.mmd",
})


def ruta_publicada_canonica(ruta: str) -> str:
    """Normaliza una ruta del registro `views` a la ruta canónica relativa al
    directorio de vistas. Acepta los layouts históricos ('vistas/x',
    '../03_Documentacion_Vistas/x', absolutos del layout de desarrollo) y
    devuelve 'x.md' o 'mermaid/x.mmd'. Fase 6 (auto-superación, colisión de
    clave): la normalización NO colapsa rutas anidadas extrañas —
    'mermaid/mermaid/nivel0.mmd' se devuelve TAL CUAL y queda fuera del
    conjunto canónico: en la v5, _clave_vista la colapsaba a 'mermaid/nivel0.mmd'
    y una vista fantasma anidada publicaba contenido falso bajo clave canónica
    con los tres cotejos en VERDE."""
    p = str(ruta).replace("\\", "/").strip()
    if os.path.isabs(p):
        base = os.path.abspath(os.path.join(os.path.dirname(DB_PATH), "..",
                                            "03_Documentacion_Vistas"))
        try:
            p = os.path.relpath(p, base).replace(os.sep, "/")
        except ValueError:
            return p
    partes = [s for s in p.split("/") if s not in ("", ".")]
    while partes and partes[0] == "..":
        partes = partes[1:]
    while len(partes) > 1 and partes[0] in ("vistas", "03_Documentacion_Vistas"):
        partes = partes[1:]
    return "/".join(partes)


def vista_ruta_valida(ruta) -> int:
    """Función SQL `tgd_vista_ruta_valida` (fase 6, NEW-C): 1 si la ruta de la
    publicación resuelve a una vista canónica del motor. La registra SOLO
    connect(); el guard de la tabla views la exige en INSERT/UPDATE: publicar
    una ruta no canónica aborta EN LA BASE (PUERTA_NO_CANONICA), fail-closed en
    la puerta y no solo en el check."""
    try:
        return 1 if ruta_publicada_canonica(str(ruta)) in VISTAS_CANONICAS else 0
    except Exception:
        return 0
_NONCE_RE = re.compile(r"[0-9a-f]{32}\Z")
_MAC_RE = re.compile(r"[0-9a-f]{64}\Z")


def _mac(mensaje: str) -> str:
    return hmac.new(CLAVE_RAIZ, mensaje.encode("utf-8"), hashlib.sha256).hexdigest()


def nuevo_token_tx() -> str:
    """Token de sesión no adivinable: par nonce:HMAC-SHA256 del motor (ADR-015).
    Sustituye a la cadena predecible 'tgd_amend' que el auditor falsificó (NEW-01)."""
    nonce = secrets.token_hex(16)
    return f"{nonce}:{_mac('TX_OWNER:' + nonce)}"


def token_valido(valor) -> int:
    """Función SQL `tgd_tx_valid`: 1 si valor es un par nonce:HMAC firmado por el
    motor. La registra SOLO connect(): una conexión ajena no puede ni evaluar el
    guard y aborta (fail-closed, NEW-01)."""
    try:
        nonce, mac = str(valor).split(":", 1)
    except Exception:
        return 0
    if not _NONCE_RE.fullmatch(nonce) or not _MAC_RE.fullmatch(mac):
        return 0
    return 1 if hmac.compare_digest(_mac("TX_OWNER:" + nonce), mac) else 0


def firmar_manifiesto(json_canonico: str) -> str:
    """Firma HMAC-SHA256 del JSON canónico del manifiesto (NEW-02, ADR-015)."""
    return _mac("MANIFEST:" + json_canonico)


def verificar_firma_manifiesto(json_canonico: str, digest: str) -> bool:
    return hmac.compare_digest(firmar_manifiesto(json_canonico), str(digest))


def sellar_app_id(conn: sqlite3.Connection):
    """Fija el sello de procedencia. Solo las puertas de escritura lo invocan."""
    conn.execute(f"PRAGMA application_id = {APP_ID}")


def verificar_sello(conn: sqlite3.Connection) -> bool:
    return conn.execute("PRAGMA application_id").fetchone()[0] == APP_ID


# ── Fase 12 (A11-H05, defensa en profundidad): authorizer de conexiones ──────
# TODA conexión abierta por connect() deniega DDL (CREATE/DROP de tablas,
# índices, disparadores y vistas, ALTER, ATTACH/DETACH) y PRAGMA writable_schema
# por defecto. Las migraciones por changeset (preparar_schema_vN) y la
# convergencia del guard abren su ventana subiendo el contador _DDL_PERMITIDO
# (anidable). Cierra el flanco DDL de las conexiones PROPIAS del motor (uso
# confuso o inyección futura); la conexión sqlite3 cruda del atacante sigue
# fuera (límite ⑤ del ADR-014: detección post-hoc por validate ROJO y por el
# manifiesto que rehusa firmar). Sin nuevos exports: contrato F13 a 30/30.
_DDL_ACCIONES = frozenset({
    sqlite3.SQLITE_CREATE_INDEX, sqlite3.SQLITE_CREATE_TABLE,
    sqlite3.SQLITE_CREATE_TEMP_INDEX, sqlite3.SQLITE_CREATE_TEMP_TABLE,
    sqlite3.SQLITE_CREATE_TEMP_TRIGGER, sqlite3.SQLITE_CREATE_TEMP_VIEW,
    sqlite3.SQLITE_CREATE_TRIGGER, sqlite3.SQLITE_CREATE_VIEW,
    sqlite3.SQLITE_DROP_INDEX, sqlite3.SQLITE_DROP_TABLE,
    sqlite3.SQLITE_DROP_TEMP_INDEX, sqlite3.SQLITE_DROP_TEMP_TABLE,
    sqlite3.SQLITE_DROP_TEMP_TRIGGER, sqlite3.SQLITE_DROP_TEMP_VIEW,
    sqlite3.SQLITE_DROP_TRIGGER, sqlite3.SQLITE_DROP_VIEW,
    sqlite3.SQLITE_ALTER_TABLE, sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH,
})
_DDL_PERMITIDO = 0


def connect(db_path: str = None, readonly: bool = False) -> sqlite3.Connection:
    """Abre la base con integridad referencial activa (ADR-009).

    Toda conexión del motor registra tgd_tx_valid (ADR-015): sin ella, los
    disparadores del guard total ni siquiera evalúan y el SQL ajeno aborta.
    Con readonly=True la conexión se abre con PRAGMA query_only (H02): un
    lector del motor no puede mutar nada, ni por accidente.
    """
    # F15 (D13P-08, ADR-026 §3): DB_PATH_GUARD — el motor solo toca la base
    # del árbol DONDE VIVE (ruta relativa al módulo) y exige correr desde la
    # raíz de ese árbol: un comando apuntado al taller equivocado por cadena
    # de shell aborta aquí. TGD_RAIZ declara la intención explícita del
    # operador (misma raíz que el módulo) para invocaciones legítimas.
    _raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _cwd = os.getcwd()
    _declarado = os.environ.get("TGD_RAIZ")
    if _cwd != _raiz and _declarado != _raiz:
        raise RuntimeError(
            f"DB_PATH_GUARD: el motor corre desde {_cwd!r} pero el taller vive "
            f"en {_raiz!r} — correr desde la raíz del taller (o exportar "
            "TGD_RAIZ=<raíz> si la invocación es legítima) (D13P-08, ADR-026 §3)")
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.create_function("tgd_tx_valid", 1, token_valido, deterministic=True)
    # Fase 6 (NEW-C, PUERTA_NO_CANONICA): el guard de la tabla views exige esta
    # función; sin registro la publicación ni siquiera evalúa y aborta.
    conn.create_function("tgd_vista_ruta_valida", 1, vista_ruta_valida, deterministic=True)
    # Fase 12 (A11-H05): el authorizer vive en TODA conexión del motor (la
    # ventana de DDL es el contador _DDL_PERMITIDO, definido más arriba).
    def _autoriza(accion, arg1, arg2, base, fuente):
        if accion == sqlite3.SQLITE_PRAGMA and str(arg1).lower() == "writable_schema":
            return sqlite3.SQLITE_DENY
        if accion in _DDL_ACCIONES and _DDL_PERMITIDO == 0:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    conn.set_authorizer(_autoriza)
    if readonly:
        conn.execute("PRAGMA query_only = ON")
    else:
        conn.execute("PRAGMA journal_mode = WAL")
    return conn


def abrir_sesion_escritura(conn: sqlite3.Connection):
    """Sesión de escritura del motor para diarios designados (defect_log, views,
    changesets de abort): BEGIN IMMEDIATE + token TX_OWNER no adivinable."""
    conn.execute("BEGIN IMMEDIATE")
    conn.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'", (nuevo_token_tx(),))


def cerrar_sesion_escritura(conn: sqlite3.Connection):
    """Devuelve la marca TX_OWNER a '' DENTRO de la transacción y confirma."""
    conn.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
    conn.commit()


def dump_canonico(conn: sqlite3.Connection, _stream: bool = False):
    """Serializa el estado lógico completo en un orden total determinista.

    El hash se calcula sobre ESTE dump, nunca sobre el archivo binario:
    mismas filas => mismo hash en cualquier máquina (GATE_NONDETERMINISTIC queda
    cubierto por construcción: el veredicto es función pura del estado lógico).
    Con _stream=True devuelve el generador de partes (mismos bytes, sin
    materializar el dump entero; lo usa state_hash, F22-Q-V62).
    """
    def _partes():
        for tabla, orden in TABLES:
            try:
                n = conn.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
                cur = conn.execute(f"SELECT * FROM {tabla} ORDER BY {orden}")
            except sqlite3.OperationalError:
                continue  # tabla aún no creada (fases tempranas del despliegue)
            columnas = [d[0] for d in cur.description]
            yield f"## {tabla} ({n})"
            for fila in cur:
                campos = "\x1f".join("" if v is None else str(v) for v in fila)
                yield f"{tabla}|{campos}"
            yield f"# columnas {tabla}: {','.join(columnas)}"

    if _stream:
        return _partes()
    return "\x1e".join(_partes())


def proof_log_anclado(conn, nombre):
    """O3: changeset_id que ya cita este battery_proof.log, o None."""
    import json as _j
    import os as _o
    for cid, sj in conn.execute("SELECT changeset_id, spec_json FROM changeset_spec"):
        try:
            bp = (_j.loads(sj) or {}).get("battery_proof") or {}
        except ValueError:
            continue
        if _o.path.basename(str(bp.get("log", ""))) == nombre:
            return cid
    return None


def state_hash(conn: sqlite3.Connection) -> str:
    """GLOBAL_STATE_HASH: sha256 del dump canónico. Se inyecta a los agentes;
    si la DB cambia mientras un agente trabaja, su guardado se rechaza (STATE_OUTDATED)."""
    # F22-Q-V62: mismo digest sin materializar el dump entero.
    # F22-Q-V62 (1.11): memo solo en snapshot readonly (ver hash_tabla_where);
    # el recalculo TOCTOU fuera de la transaccion nunca se memoriza.
    _dv = None
    if conn.in_transaction:
        try:
            if conn.execute("PRAGMA query_only").fetchone()[0]:
                _dv = conn.execute("PRAGMA data_version").fetchone()[0]
        except sqlite3.Error:
            _dv = None
    _clave = ("__state_hash__", _dv) if _dv is not None else None
    if _clave is not None and _clave in _MEMO_HASH:
        return _MEMO_HASH[_clave]
    h = hashlib.sha256()
    primero = True
    for parte in dump_canonico(conn, _stream=True):
        if not primero:
            h.update(b"\x1e")
        primero = False
        h.update(parte.encode("utf-8"))
    _digest = h.hexdigest()
    if _clave is not None:
        if len(_MEMO_HASH) > 64:
            _MEMO_HASH.clear()
        _MEMO_HASH[_clave] = _digest
    return _digest


def hash_tabla(conn: sqlite3.Connection, tabla: str, orden: str) -> str:
    """sha256 del contenido COMPLETO de una tabla (diarios incluidos): ancla el
    diario de transacciones al manifiesto firmado (NEW-02, ADR-015)."""
    return hash_tabla_where(conn, tabla, orden, "1=1")


def hash_tabla_where(conn: sqlite3.Connection, tabla: str, orden: str, where: str,
                     params=()) -> str:
    """sha256 del contenido de las filas que cumplen `where` (misma serialización
    canónica que hash_tabla). Fase 5 (ancla de diarios, ADR-015 enmendado): el
    manifiesto firma el PREFIJO append-only del diario del juez (defect_log con
    id <= hasta_id) y ssot_meta excluyendo la fila transitoria TX_OWNER."""
    # F22-Q-V62 (1.11): memo solo-lectura dentro de la transaccion snapshot
    # (query_only + in_transaction + data_version en la clave): el snapshot
    # esta congelado, el valor memoizado es el del snapshot; fuera de ese
    # regimen (escritura/publicacion) nunca se memoriza.
    _dv = None
    if conn.in_transaction:
        try:
            if conn.execute("PRAGMA query_only").fetchone()[0]:
                _dv = conn.execute("PRAGMA data_version").fetchone()[0]
        except sqlite3.Error:
            _dv = None
    _clave = (tabla, orden, where, tuple(params), _dv) if _dv is not None else None
    if _clave is not None and _clave in _MEMO_HASH:
        return _MEMO_HASH[_clave]
    # F22-Q-V62: streaming por filas (mismos bytes: prefijo + filas unidas
    # por \x1e, campos por \x1f); sin materializar la carga entera ni la
    # query extra LIMIT 0 para las columnas.
    cur = conn.execute(f"SELECT * FROM {tabla} WHERE {where} ORDER BY {orden}",
                       params)
    columnas = [d[0] for d in cur.description]
    h = hashlib.sha256(f"{tabla}|{','.join(columnas)}|".encode("utf-8"))
    primero = True
    for fila in cur:
        if not primero:
            h.update(b"\x1e")
        primero = False
        h.update("\x1f".join("" if v is None else str(v) for v in fila).encode("utf-8"))
    _digest = h.hexdigest()
    if _clave is not None:
        if len(_MEMO_HASH) > 64:
            _MEMO_HASH.clear()
        _MEMO_HASH[_clave] = _digest
    return _digest


# F22-Q-V62 (1.8): cache en proceso por (ruta, mtime_ns, tamano) — mismo
# patron aceptado en _AST_CACHE; una reescritura cambia mtime_ns o tamano y
# recomputa (la ventana residual es identica a la de la cache AST vigente).
_FILE_SHA_CACHE = {}

# F22-Q-V62 (1.11): memo de hashes solo dentro de transacciones readonly
# (query_only + snapshot BEGIN abierto), invalidado por PRAGMA data_version
# en la clave. Fuera de ese regimen nunca se memoriza (ver hash_tabla_where).
_MEMO_HASH = {}


def file_sha256(path: str) -> str:
    _abs = os.path.abspath(path)
    try:
        _st = os.stat(_abs)
        _clave = (_abs, _st.st_mtime_ns, _st.st_size)
    except OSError:
        _clave = None
    if _clave is not None and _clave in _FILE_SHA_CACHE:
        return _FILE_SHA_CACHE[_clave]
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    _digest = h.hexdigest()
    if _clave is not None:
        _FILE_SHA_CACHE[_clave] = _digest
    return _digest


def checkpoint_cerrado(conn: sqlite3.Connection):
    """Checkpoint WAL y cierre limpio: el .db entregado es autocontenido."""
    try:
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        conn.close()


def cerrar_lector(conn: sqlite3.Connection):
    """Cierra una conexión de solo lectura: nunca escribió, no hay nada que
    hacer checkpoint (los lectores abren con PRAGMA query_only, H02)."""
    conn.close()


def registrar_defecto(conn, fallo_id: str, code: str, detalle: str, estado: str):
    """Event sourcing del veredicto: cada observación ROJO/VERDE queda fechada.
    El caller debe estar en sesión de escritura (guard total, ADR-015)."""
    conn.execute(
        "INSERT INTO defect_log (ts, fallo_id, code, detalle, estado) "
        "VALUES (datetime('now'), ?, ?, ?, ?)",
        (fallo_id, code, detalle, estado),
    )


def tabla_existe(conn: sqlite3.Connection, tabla: str) -> bool:
    fila = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
                        (tabla,)).fetchone()
    return fila is not None


# ── Fase 7.5 (ADR-017/META-5): versión de esquema, fail-closed ───────────────

def verificar_version_esquema(conn: sqlite3.Connection) -> int:
    """SCHEMA_VERSION de la base (ssot_meta, dato anclado) con fail-closed
    hacia adelante (META-5, criterio SCHEMA_FUTURE_REJECTED). Devuelve la
    versión leída: 0 si no hay ssot_meta; las bases pre-v7.5 sin la fila se
    tratan como esquema 2 (la última versión anterior), nunca como
    'desconocido' que dejaría pasar una base futura. Una base con esquema
    MAYOR que el soportado por ESTE código se rechaza antes de cualquier
    veredicto o escritura; una con esquema MENOR es legítima (motor nuevo
    sobre base vieja: la migración va por changeset)."""
    if not tabla_existe(conn, "ssot_meta"):
        return 0
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    v = 2 if fila is None else fila[0]
    try:
        v = int(v)
    except (TypeError, ValueError):
        v = 0
    if v > SCHEMA_VERSION_SOPORTADA:
        raise RuntimeError(
            f"SCHEMA_FUTURE_REJECTED: la base declara esquema v{v} y este motor soporta "
            f"hasta v{SCHEMA_VERSION_SOPORTADA} (ssot_meta.SCHEMA_VERSION, META-5/ADR-017) — "
            "usar el motor de la versión que produjo la base")
    return v


# ── Fase 7.5 (ADR-017): consulta de bindings para los checks de dominio ──────

def bindings_activos(conn: sqlite3.Connection) -> dict:
    """{clave: valor} de los bindings activos. Si la tabla aún no existe
    (núcleo recién nacido antes de su onboarding), devuelve {} — NEW-04
    convierte ese vacío en ROJO DOMINIO_SIN_ANCLAR, no en un crash."""
    if not tabla_existe(conn, "domain_bindings"):
        return {}
    return {clave: valor for clave, valor in conn.execute(
        "SELECT clave, valor FROM domain_bindings WHERE estado='active'")}


# ── Fase 8 (ADR-019, SCHEMA_V4): telemetría gobernada de la memoria ──────────
# VEREDICTO_FINAL de la telemetría: valores CERRADOS. La fila nace PENDING y SOLO
# el juez la fija al cerrar el changeset (o la adjudicación inmediata retroactiva
# lee el estado real de un changeset ya cerrado — ADR-019 §2d).
USO_VEREDICTOS = ("PENDING", "COMMIT_VERDE", "ABORT_ROJO", "ABORT_ESTADO")
# SEVERIDAD curada por humano (ADR-019 §6a): enum cerrado, no se deriva del texto.
PATRON_SEVERIDADES = ("alta", "media", "baja")
# Las FUNCIONES de la fase 8 (proyecto_id_anon, wilson_95, confianza_estimada_
# bayes) viven en tgd_telemetry.py: este módulo está EXACTO en el límite de
# exports del contrato F13 (30 símbolos) y el gate de absorción abortó el
# primer intento de añadirlas aquí (33 > 30, changeset #83 re-hecho — el
# fail-closed también gobierna al Diseñador, plan maestro §3.2.6).


# ── Guard total de disparadores (ADR-015, NEW-01) ────────────────────────────
# 14 tablas gobernadas + 4 diarios/metadatos, 3 operaciones cada una. El SQL de
# esta función es la ÚNICA verdad del inventario: el check NEW-01 compara
# sqlite_master contra ella (el motor no confía en la DB para validarse).

def _sql_guard(tabla: str, op: str) -> str:
    """Guard estándar: aborta salvo sesión del motor con token TX_OWNER válido."""
    return (f"CREATE TRIGGER trg_guard_{tabla}_{op} BEFORE {op} ON {tabla} FOR EACH ROW BEGIN\n"
            f"  SELECT CASE WHEN tgd_tx_valid((SELECT COALESCE(value,'') FROM ssot_meta "
            f"WHERE key='TX_OWNER')) = 0 THEN RAISE(ABORT, 'IMPACT_FLOW_BYPASSED: {op} en "
            f"{tabla} fuera de sesión del motor (token TX_OWNER ausente o no firmado) — la "
            f"única puerta es tgd_amend.py / tgd_apply_change.py (PDR-011, H02, ADR-015)') END;\n"
            f"END")


def _sql_guard_ssot_meta(op: str) -> str:
    """Guard del propio marcador: fuera de sesión solo se permite el ciclo de vida
    de TX_OWNER ('' → token válido → ''). Poner, commitear y borrar una marca
    falsa aborta (NEW-01: el auditor lo demostró con la cadena predecible)."""
    if op == "INSERT":
        cond = ("tgd_tx_valid((SELECT COALESCE(value,'') FROM ssot_meta WHERE key='TX_OWNER')) = 1\n"
                "    OR (NEW.key = 'TX_OWNER' AND (tgd_tx_valid(NEW.value) = 1 OR NEW.value = ''))")
    elif op == "UPDATE":
        cond = ("tgd_tx_valid((SELECT COALESCE(value,'') FROM ssot_meta WHERE key='TX_OWNER')) = 1\n"
                "    OR (NEW.key = 'TX_OWNER' AND OLD.key = 'TX_OWNER' AND tgd_tx_valid(NEW.value) = 1)\n"
                "    OR (NEW.key = 'TX_OWNER' AND OLD.key = 'TX_OWNER' "
                "AND tgd_tx_valid(OLD.value) = 1 AND NEW.value = '')")
    else:  # DELETE
        cond = "tgd_tx_valid((SELECT COALESCE(value,'') FROM ssot_meta WHERE key='TX_OWNER')) = 1"
    return (f"CREATE TRIGGER trg_guard_ssot_meta_{op} BEFORE {op} ON ssot_meta FOR EACH ROW BEGIN\n"
            f"  SELECT CASE WHEN NOT (\n    {cond}\n  ) THEN RAISE(ABORT, 'IMPACT_FLOW_BYPASSED: "
            f"{op} en ssot_meta fuera de sesión del motor — TX_OWNER solo admite el par nonce:HMAC "
            f"firmado por el motor (ADR-015, NEW-01)') END;\n"
            f"END")


def _sql_guard_views(op: str) -> str:
    """Guard de la tabla views (fase 6, NEW-C — PUERTA_NO_CANONICA): además de
    la sesión del motor, INSERT/UPDATE exigen que la ruta de la publicación
    resuelva a una vista canónica (tgd_vista_ruta_valida, registrada solo por
    connect()). El registro de publicaciones deja de aceptar entradas de rutas
    ajenas al conjunto regenerable: la puerta deja de mentir aunque el atacante
    use una sesión legítima del motor (vector D1 del Auditor 6). DELETE sigue
    el guard estándar (el diario es append-only por convención de la puerta,
    no por DDL)."""
    base = _sql_guard("views", op)
    if op == "DELETE":
        return base
    extra = ("  SELECT CASE WHEN tgd_vista_ruta_valida(NEW.ruta) = 0 THEN RAISE(ABORT, "
             "'PUERTA_NO_CANONICA: la tabla views solo registra publicaciones de rutas "
             "canónicas del motor (biyección NEW-C, ADR-015 (7)) — INSERT/UPDATE de una ruta "
             "no regenerable aborta en la base') END;\n")
    return base.replace("  SELECT CASE WHEN", extra + "  SELECT CASE WHEN", 1)


def guard_esperado() -> dict:
    """{(tabla, operacion): SQL} del guard total. Las tablas que aún no existen
    (siembra reproducible) quedan a cargo de la próxima sesión del motor."""
    esperado = {}
    for tabla in list(TABLAS_DIARIO) + [t for t, _orden in TABLES]:
        for op in ("INSERT", "UPDATE", "DELETE"):
            if tabla == "ssot_meta":
                esperado[(tabla, op)] = _sql_guard_ssot_meta(op)
            elif tabla == "views" and op != "DELETE":
                esperado[(tabla, op)] = _sql_guard_views(op)
            else:
                esperado[(tabla, op)] = _sql_guard(tabla, op)
    return esperado


def inventario_guard(conn: sqlite3.Connection) -> dict:
    """{nombre: SQL} de los disparadores trg_guard_% presentes en la base."""
    return {fila[0]: fila[1] for fila in conn.execute(
        "SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'trg_guard_%' "
        "ORDER BY name")}


def hash_inventario_guard(conn: sqlite3.Connection) -> str:
    inv = inventario_guard(conn)
    carga = "\x1e".join(f"{nombre}\x1f{sql}" for nombre, sql in sorted(inv.items()))
    return hashlib.sha256(carga.encode("utf-8")).hexdigest()


def crear_guard_triggers(conn: sqlite3.Connection):
    """Converge el inventario de disparadores al guard total de ADR-015:
    crea los que faltan (o difieren) y retira los trg_guard_% obsoletos.
    Idempotente: reafirma el guard en cada sesión del motor. Las tablas aún no
    creadas (siembra pre-v2 reproducible) quedan cubiertas cuando la enmienda
    las cree dentro de su transacción."""
    global _DDL_PERMITIDO
    _DDL_PERMITIDO += 1
    try:
        esperado = guard_esperado()
        presentes = inventario_guard(conn)
        for (tabla, op), sql in esperado.items():
            nombre = f"trg_guard_{tabla}_{op}"
            if presentes.get(nombre) == sql:
                continue
            if nombre in presentes:
                conn.execute(f"DROP TRIGGER {nombre}")
            if tabla_existe(conn, tabla):
                conn.execute(sql)
        nombres_esperados = {f"trg_guard_{t}_{op}" for (t, op) in esperado}
        for nombre in sorted(set(presentes) - nombres_esperados):
            conn.execute(f"DROP TRIGGER {nombre}")
    finally:
        _DDL_PERMITIDO -= 1

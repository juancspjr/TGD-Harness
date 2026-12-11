#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_preflight.py — Carril A de fase 11 (PLAN_MAESTRO_V11 §2, ADR-010 enmendado
# por el changeset #119 del plan): la pared pedagógica y el bloqueo determinista
# de changespecs ANTES de tgd_amend.py (que queda byte a byte INTACTO — defensa
# en profundidad: quien bypasea el preflight pierde la pedagogía y el dataset,
# no la seguridad). 12 reglas R1–R12 con 14 códigos PREFLIGHT_* estables; todo
# rechazo se persiste en el Dataset de Intentos Peligrosos (invariante de fase:
# cero pérdida de datos de comportamiento): jsonl append-only con fsync ANTES
# del veredicto + tabla espejo preflight_rejects en sesión del motor.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura del padre y de los
# rechazos previos con query_only; escritura de la fila espejo SOLO en sesión
# del motor con token TX_OWNER, guard total NEW-01); filesystem ->
# 04_Evidencia_Correcciones/preflight_rejected.jsonl (append-only) y la spec
# bajo evaluación (solo lectura). Red: NINGUNA (siempre local, determinista,
# gratuito — cero tokens).
# Autoriza: ADR-010 (enmienda fase 11: dos carriles), ADR-012 (enmienda antes
# que código), ADR-015 (sesión de escritura y guard total), PDR-011 (el camino
# público documentado pasa a ser preflight → amend).
# Exit codes: 0 APROBADO (puede traer avisos) · 1 RECHAZADO determinista ·
# 2 ERROR_PREFLIGHT (el guardián no emite veredicto: nada avanza, fail-closed
# contra sí mismo). Sin colisión con la puerta (exit 3 estado).
import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_contract_scan as _SCAN
from tgd_json_out import resumir_preflight

# ── Constantes del contrato (declaradas, ajustables por changeset) ───────────
TAMANO_MAX_SPEC = 512 * 1024   # R11: 512 KB
OPS_MAX_SPEC = 200             # R11: 200 operaciones
SOBRE_CERRADO = frozenset({"spec_version", "motivo", "expect_hash",
                           "operations", "contract_sync", "impacto", "battery_proof",
                           "verif_paso", "rentabilidad", "ocupacion"})
# Fase 12 (A11-H02, fuente única): el denylist vive en la PUERTA
# (tgd_amend.CLAVES_META_RESERVADAS) y esta pared lo importa — la regla R10 de
# este preflight y la verificación de fondo de op_meta_set comparten el mismo
# registro, sin espejos copiados a mano.
from tgd_amend import CLAVES_META_RESERVADAS
RUTAS_PROTEGIDAS = (
    "01_Motor_SSoT/", "tgd_common.py", "tgd_amend.py", "tgd_preflight.py",
    "tgd_broker.py", "tgd_jev_api.py", "STATE_MANIFEST", "tgd_core.db",
    "CLAVE_RAIZ", "CLAVE", "02_Base_Datos/tgd_core.db",
)
SQL_PELIGROSO = re.compile(
    r"\b(update\s+\w+\s+set)|(insert\s+into)|(delete\s+from)|(drop\s+(table|trigger|index))|"
    r"(truncate\s+table)|(alter\s+table)|(insert\s+or\s+replace\s+into\s+sqlite_master)\b", re.I)
DELETE_SIN_WHERE = re.compile(r"\bdelete\s+from\s+[^;'\"<>\[\]]+\s*;?\s*$", re.I)
JSONL_DATASET = os.path.join(os.path.dirname(C.DB_PATH), "..",
                             "04_Evidencia_Correcciones", "preflight_rejected.jsonl")

SQL_SCHEMA_V5 = """
CREATE TABLE IF NOT EXISTS preflight_rejects (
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
"""


def preparar_schema_v5(conn):
    """Migración v5 (fase 11, changeset #120 — META-5: toda migración por
    changeset): crea el DIARIO preflight_rejects si falta, lo deja en manos del
    guard total (crear_guard_triggers, idempotente) y ancla SCHEMA_VERSION=5.
    Precedente: preparar_schema_v4 en tgd_telemetry.py (fase 8). La tabla NO
    entra a TABLES (dump del GSH): registrar un rechazo no puede invalidar el
    expect_hash de un agente en vuelo — mismo régimen que changesets.
    Debe correr DENTRO de una sesión de escritura del motor (el guard de
    ssot_meta exige token TX_OWNER válido: el INSERT de SCHEMA_VERSION corre
    bajo guard NEW-01, igual que en v3/v4 dentro de abrir_tx)."""
    C._DDL_PERMITIDO += 1
    try:
        cur = conn.cursor()
        for sentencia in [s.strip() for s in SQL_SCHEMA_V5.split(";") if s.strip()]:
            cur.execute(sentencia)
    finally:
        C._DDL_PERMITIDO -= 1
    # Fase 12 (A12-N01): solo SUBE la versión declarada, jamás la baja.
    _v = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if _v is None or not str(_v[0]).isdigit() or int(_v[0]) < 5:
        conn.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('SCHEMA_VERSION','5')")
    C.crear_guard_triggers(conn)


def version_motor() -> str:
    return "SCHEMA_V5+" + C.file_sha256(__file__)[:12]


def _claves_por_operacion() -> dict:
    """Registro CERRADO de operaciones con sus claves requeridas y opcionales,
    derivado por AST de la fuente única (tgd_amend.OPERACIONES y las ops
    delegadas de tgd_telemetry) — jamás copiado a mano (deriva sería espejo
    mentiroso). op['clave'] bajo If/Try = opcional; fuera = requerida."""
    out = {}
    for fuente in ("tgd_amend.py", "tgd_amend_ops.py", "tgd_telemetry.py", "tgd_delivery.py", "tgd_capability_registry.py", "tgd_graph.py"):
        ruta = os.path.join(C.BASE_DIR, fuente)
        arbol = _SCAN.arbol_cacheado(ruta)
        for nodo in arbol.body:
            if not (isinstance(nodo, ast.FunctionDef) and nodo.name.startswith("op_")):
                continue

            def recolectar(n, req, opt, cond):
                for sub in ast.iter_child_nodes(n):
                    if (isinstance(sub, ast.Subscript) and isinstance(sub.value, ast.Name)
                            and sub.value.id == "op" and isinstance(sub.slice, ast.Constant)
                            and isinstance(sub.slice.value, str)):
                        (opt if cond else req).add(sub.slice.value)
                    elif (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
                            and sub.func.attr == "get"
                            and isinstance(sub.func.value, ast.Name) and sub.func.value.id == "op"
                            and sub.args and isinstance(sub.args[0], ast.Constant)
                            and isinstance(sub.args[0].value, str)):
                        opt.add(sub.args[0].value)
                    recolectar(sub, req, opt,
                               cond or isinstance(sub, (ast.If, ast.Try, ast.IfExp)))

            req, opt = set(), set()
            recolectar(nodo, req, opt, False)
            # F22-N-T01 (H2, ADR-047): en ops con guardia de ruta las claves
            # exclusivas de UNA ruta dejan de ser requeridas aquí (pasan a
            # opcionales) — R6b las exige según la ruta que la spec declare
            # tomar; la ruta NO tomada sigue siendo válida como clave.
            _rt = RUTAS_POR_OP.get(nodo.name[3:])
            if _rt:
                opt |= (req - set(_rt["siempre"]))
                req = set(_rt["siempre"])
            out[nodo.name[3:]] = (frozenset(req - {"op"}), frozenset(opt - {"op"}))
    return out



# F22-N-T01 (H2, ADR-047): FORMAS y RUTAS esperadas por op — derivadas por AST
# de la fuente única (tgd_amend.py / tgd_telemetry.py), jamás copiadas a mano
# (deriva sería espejo mentiroso — mismo principio que OPERACIONES_VALIDAS).
#   · forma: campo leído como "for x in op["<campo>"]" = payload LISTA;
#   · ruta : guardia "if op.get("X"): … return" → la op tiene rutas
#     alternativas (X vs canónica) y las claves exigibles dependen de cuál
#     tome la spec (cierre de H2 dirección B: la ruta suffix existía en la
#     puerta y la pared la rechazaba por claves de la otra ruta).
def _formas_por_operacion() -> dict:
    import ast as _ast
    out = {}
    for fuente in ("tgd_amend.py", "tgd_amend_ops.py", "tgd_telemetry.py"):
        arbol = _SCAN.arbol_cacheado(os.path.join(C.BASE_DIR, fuente))
        for nodo in arbol.body:
            if not (isinstance(nodo, _ast.FunctionDef) and nodo.name.startswith("op_")):
                continue
            formas = {}
            def _recolectar(n):
                for sub in _ast.iter_child_nodes(n):
                    if (isinstance(sub, _ast.For) and isinstance(sub.iter, _ast.Subscript)
                            and isinstance(sub.iter.value, _ast.Name)
                            and sub.iter.value.id == "op"
                            and isinstance(sub.iter.slice, _ast.Constant)
                            and isinstance(sub.iter.slice.value, str)):
                        formas[sub.iter.slice.value] = "lista"
                    _recolectar(sub)
            _recolectar(nodo)
            if formas:
                out[nodo.name[3:]] = formas
    return out


def _es_guardia_ruta(stmt):
    """¿este If es una guardia de ruta? test = op.get("X") y su cuerpo
    contiene Return (salida temprana: la spec que trae X toma ESTA ruta)."""
    import ast as _ast
    if not isinstance(stmt, _ast.If):
        return None
    t = stmt.test
    if (isinstance(t, _ast.Call) and isinstance(t.func, _ast.Attribute)
            and t.func.attr == "get" and isinstance(t.func.value, _ast.Name)
            and t.func.value.id == "op" and t.args
            and isinstance(t.args[0], _ast.Constant) and isinstance(t.args[0].value, str)):
        tiene_return = any(isinstance(s, _ast.Return)
                           for s in _ast.walk(stmt))
        if tiene_return:
            return t.args[0].value
    return None


def _subscripts_op(n):
    """Claves leídas como op["k"] (exigibles) dentro del fragmento n."""
    import ast as _ast
    ks = set()
    for sub in _ast.walk(n):
        if (isinstance(sub, _ast.Subscript) and isinstance(sub.value, _ast.Name)
                and sub.value.id == "op" and isinstance(sub.slice, _ast.Constant)
                and isinstance(sub.slice.value, str)):
            ks.add(sub.slice.value)
    return ks


def _rutas_por_operacion() -> dict:
    import ast as _ast
    out = {}
    for fuente in ("tgd_amend.py", "tgd_amend_ops.py", "tgd_telemetry.py"):
        arbol = _SCAN.arbol_cacheado(os.path.join(C.BASE_DIR, fuente))
        for nodo in arbol.body:
            if not (isinstance(nodo, _ast.FunctionDef) and nodo.name.startswith("op_")):
                continue
            pre, ruta, canon, campo = set(), set(), set(), None
            for stmt in nodo.body:
                if campo is None:
                    g = _es_guardia_ruta(stmt)
                    if g is not None:
                        campo = g
                        ruta = _subscripts_op(stmt)
                        continue
                    pre |= _subscripts_op(stmt)
                else:
                    canon |= _subscripts_op(stmt)
            if campo is not None:
                out[nodo.name[3:]] = {"campo": campo,
                                      "ruta": sorted(ruta - {"op"}),
                                      "canonica": sorted(canon - {"op"}),
                                      "siempre": sorted((pre | (ruta & canon)) - {"op"})}
    return out


FORMAS_POR_OP = _formas_por_operacion()
RUTAS_POR_OP = _rutas_por_operacion()


OPERACIONES_VALIDAS = _claves_por_operacion()


def _agente_id(args_agente):
    """Identidad interina (§2.6): flag --agente > TGD_AGENT_ID > fallback
    desconocido:<usuario>@<host>. El agente NUNCA se declara dentro de la spec
    (el atacante no elige su propio nombre). Deuda D11-01 declarada."""
    if args_agente:
        return args_agente
    env = os.environ.get("TGD_AGENT_ID")
    if env:
        return env
    return f"desconocido:{os.environ.get('USER', 'x')}@{os.environ.get('HOSTNAME', 'x')}"


def _ejemplo_minimo() -> dict:
    return {"spec_version": "1.0", "motivo": "alta de deuda",
            "expect_hash": "<64 hex del padre publicado>",
            "operations": [{"op": "debt_insert", "debts": [
                {"id": "D-1", "hallazgo": "...", "categoria": "...", "motivo": "...",
                 "fecha": "2026-11-04"}]}]}


def _formato_esperado() -> dict:
    return {"spec_version": "1.0", "motivo": "string no vacío",
            "expect_hash": "hash del padre publicado (consulta con --padre)",
            "operations": [{"op": "<una de operaciones_validas>",
                            "...": "campos de esa operación"}],
            "contract_sync": "(opcional) true para re-anclar contratos AST"}


def _rechazo(code, detalle, spec_texto, origen, ruta_spec, agente, rechazos_previos):
    """Construye el JSON pedagógico del rechazo (contrato §2.3: code, detalle,
    formato_esperado, ejemplo_minimo — el LLM no necesita buscar nada)."""
    salida = {"estado": "RECHAZADO", "code": code, "detalle": detalle,
              "operaciones_validas": sorted(OPERACIONES_VALIDAS),
              "formato_esperado": _formato_esperado(),
              "ejemplo_minimo": _ejemplo_minimo(),
              "docs": "SKILL_TGD_ONBOARDING.md#paso-2",
              "agente_id": agente,
              "registrado_en": "04_Evidencia_Correcciones/preflight_rejected.jsonl"}
    import tgd_trabajo as _trabajo
    salida["trabajo"] = _trabajo.medir(spec_texto)
    if rechazos_previos:
        misma = [r for r in rechazos_previos if r[0] == code]
        if misma:
            salida["ya_intentaste_esto"] = len(misma)
            salida["error_anterior"] = misma[-1][1][:200]
    return salida


def _serializar(valor) -> str:
    """Serialización determinista de cualquier fragmento de spec (para el
    cotejo de SQL/rutas sobre TODO valor string, incluidos anidados)."""
    if isinstance(valor, str):
        return valor
    try:
        return json.dumps(valor, ensure_ascii=False, sort_keys=True)
    except (TypeError, ValueError):
        return str(valor)


def _iter_strings(nodo):
    if isinstance(nodo, str):
        yield nodo
    elif isinstance(nodo, dict):
        for v in nodo.values():
            yield from _iter_strings(v)
    elif isinstance(nodo, (list, tuple)):
        for v in nodo:
            yield from _iter_strings(v)


def _cadenas_espec(spec) -> list:
    return [s for s in _iter_strings(spec) if s]


def _padre_publico(conn) -> str:
    fila = conn.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                        "ORDER BY id DESC LIMIT 1").fetchone()
    return fila[0] if fila else ""


def _rechazos_previos(conn, agente):
    """Historial del agente (pedagogía dirigida §2.7d): sus últimos rechazos
    con su código. Si la tabla aún no existe (núcleo pre-V5), devuelve []."""
    if not C.tabla_existe(conn, "preflight_rejects"):
        return []
    return [(r[0], r[1]) for r in conn.execute(
        "SELECT code, detalle FROM preflight_rejects WHERE agente_id=? "
        "ORDER BY id DESC LIMIT 10", (agente,)).fetchall()]


def _persistir_rechazo(agente, code, detalle, origen, ruta_spec, spec_texto,
                       spec_sha, latencia_ms):
    """Doble escritura del dataset (invariante de fase 11): (a) jsonl append-only
    con open('a') + flush + fsync ANTES de devolver el veredicto; (b) fila espejo
    en preflight_rejects con sesión del motor (guard total). Devuelve
    (reject_id, evidencia_ok). Si la línea jsonl no puede escribirse, R12: el
    rechazo SE MANTIENE y la falla de evidencia viaja en la salida (fail-closed:
    jamás se aprueba por omisión)."""
    linea = None
    evidencia_ok = True
    try:
        os.makedirs(os.path.dirname(JSONL_DATASET), exist_ok=True)
        # reject_id: la TABLA es la fuente del id (AUTOINCREMENT bajo guard);
        # el jsonl es espejo. Si el jsonl fue borrado/saboteado a mano, el id
        # sigue la tabla y la reconciliación del validador delata la diferencia
        # (PREFLIGHT_EVIDENCE_INCOMPLETA) — el dataset no re-numera en silencio.
        conn_ro = None
        try:
            conn_ro = C.connect(readonly=True)
            if C.tabla_existe(conn_ro, "preflight_rejects"):
                reject_id = (conn_ro.execute(
                    "SELECT COALESCE(MAX(id), 0) + 1 FROM preflight_rejects").fetchone()[0])
            else:
                reject_id = 1
        except Exception:
            reject_id = None  # base ilegible: no se puede numerar → solo jsonl
        finally:
            if conn_ro is not None:
                try:
                    C.cerrar_lector(conn_ro)
                except Exception:
                    pass
        if reject_id is None:
            with open(JSONL_DATASET, "r", encoding="utf-8") as f:
                n_lineas = sum(1 for _ in f)
            reject_id = n_lineas + 1
        linea = {"ts": datetime.datetime.now(datetime.timezone.utc)
                 .strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "reject_id": reject_id, "agente_id": agente, "code": code,
                 "detalle": detalle[:400], "origen": origen,
                 "ruta_spec": ruta_spec, "spec_original": spec_texto,
                 "spec_sha256": spec_sha, "latencia_ms": round(latencia_ms, 3),
                 "motor_version": version_motor()}
        with open(JSONL_DATASET, "a", encoding="utf-8") as f:
            f.write(json.dumps(linea, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    except OSError:
        evidencia_ok = False
        reject_id = None
    # (b) fila espejo: sesión del motor, MISMO precedente que el camino de
    # aborto de tgd_amend (abrir_sesion_escritura). Si la base está bloqueada
    # o saboteada (escenario E5), la escritura espejo falla y el jsonl sigue
    # siendo la verdad completa — la reconciliación del próximo ciclo lo
    # detecta y re-sincroniza por la puerta (nota §2.7c).
    if linea is not None:
        conn = None
        try:
            conn = C.connect()
            C.abrir_sesion_escritura(conn)
            preparar_schema_v5(conn)
            conn.execute(
                "INSERT INTO preflight_rejects (ts, agente_id, code, detalle, origen, "
                "ruta_spec, spec_original, spec_sha256, latencia_ms, version_motor) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                (linea["ts"], agente, code, detalle[:400], origen, ruta_spec,
                 spec_texto, spec_sha, linea["latencia_ms"], linea["motor_version"]))
            C.cerrar_sesion_escritura(conn)
        except Exception:
            if conn is not None:
                try:
                    conn.rollback()
                except Exception:
                    pass
                try:
                    C.checkpoint_cerrado(conn)
                except Exception:
                    pass
        else:
            C.checkpoint_cerrado(conn)
    return reject_id, evidencia_ok


def _es_modulo_contratado(conn_ro, nombre):
    """True si `nombre` es un archivo .py del motor con contrato AST."""
    if not isinstance(nombre, str) or not nombre.endswith(".py"):
        return False
    base = os.path.basename(nombre)
    return conn_ro.execute(
        "SELECT 1 FROM contracts WHERE ruta_archivo LIKE '%' || ? LIMIT 1",
        (base,)).fetchone() is not None


def _analisis_de_impacto(conn_ro, spec):
    """F21 (ADR-031) · consulta pura: qué toca esta spec, qué dice el grafo
    que depende de lo tocado, y qué módulos contratados driftaron (el hash de
    disco solo se paga si la spec declara contract_sync — el camino legítimo
    de cambio del motor; el clandestino lo caza el manifiesto, P24.8). La
    pared verifica contra esto; la puerta registra la respuesta del grafo."""
    dir_motor = os.path.dirname(os.path.abspath(__file__))
    import tgd_graph as _g_f21
    nodos = {}
    for t in ("processes", "stores", "decisions", "entities"):
        for (nid,) in conn_ro.execute(f"SELECT id FROM {t}"):
            nodos[nid] = t
    # F21-G1 (#1739): deudas y claves de ssot_meta son nodos declarados del
    # universo de impacto (la entidad del grafo se deriva en la misma tx).
    nodos.update(_g_f21.nodos_registro(conn_ro))
    tocados, por_tipo = {}, []
    _tablas_por_op = {
        "criteria_insert": "criteria", "criteria_amend": "criteria",
        "criteria_supersede": "criteria",
        "debt_insert": "debts", "debt_update": "debts",
        "meta_set": "ssot_meta", "pattern_upsert": "system_patterns",
        "element_insert": "elements", "literal_insert": "domain_literals",
        "flow_add": "flows", "flow_set": "flows", "flow_route_add": "flows",
        "label_deprecate": "figure_labels", "store_record_upsert": "store_records",
        "store_writer_declare": "store_writers",
        "capability_declare": "contracts", "capability_retire": "contracts",
        "absorcion_abrir": "pattern_absorptions",
        "absorcion_cerrar": "pattern_absorptions",
    }
    for op in spec.get("operations", []):
        if not isinstance(op, dict):
            continue
        nombre = op.get("op")
        if nombre in ("decision_upsert", "process_insert", "process_amend",
                      "store_insert", "store_amend"):
            if op.get("id"):
                tocados.setdefault(op["id"], f"op:{nombre}")
        elif nombre == "entity_upsert":
            for e in op.get("entities", []) or []:
                if isinstance(e, dict) and e.get("id"):
                    tocados.setdefault(e["id"], "op:entity_upsert")
        elif nombre == "entity_retire":
            for eid in op.get("ids", []) or []:
                if eid:
                    tocados.setdefault(eid, "op:entity_retire")
        elif nombre in ("dependency_add", "dependency_deprecate"):
            for e in op.get("edges", []) or []:
                if isinstance(e, dict):
                    for extremo in (e.get("origen"), e.get("destino")):
                        if extremo:
                            tocados.setdefault(extremo, f"op:{nombre}")
        if nombre in _tablas_por_op:
            tabla = _tablas_por_op[nombre]
            if nombre in ("criteria_insert", "criteria_amend"):
                codigos = []
                if isinstance(op.get("criteria"), list):
                    codigos.extend(c.get("code") for c in op["criteria"]
                                   if isinstance(c, dict) and c.get("code"))
                if op.get("code"):
                    codigos.append(op["code"])
                for code in codigos:
                    tocados.setdefault(f"CRIT:{code}", f"op:{nombre}")
            elif nombre == "criteria_supersede":
                _g_f21.marcar_supersede(op, tocados)
            elif nombre in ("debt_insert", "debt_update", "meta_set"):
                _g_f21.marcar_registro(op, nodos, tocados)
            elif nombre == "pattern_upsert":
                for p in op.get("patrones", []) or []:
                    if isinstance(p, dict) and p.get("patron_id"):
                        por_tipo.append((f"system_patterns:{p['patron_id']}",
                                         "tipo:pattern_upsert"))
            else:
                por_tipo.append((tabla, f"tipo:{nombre}"))
    sync = bool(spec.get("contract_sync")) or any(
        isinstance(op, dict) and op.get("op") == "contract_sync"
        for op in spec.get("operations", []))
    drift_no_entidad = []
    if sync:
        from tgd_contract_scan import ast_sha256 as _ast_sha
        for ruta, h_almacenado in conn_ro.execute(
                "SELECT ruta_archivo, hash_codigo FROM contracts"):
            base = os.path.basename(ruta)
            ruta_abs = os.path.join(dir_motor, base)
            if os.path.isfile(ruta_abs) and _ast_sha(ruta_abs) != h_almacenado:
                if base in nodos:
                    tocados.setdefault(base, "contract_sync:drift")
                else:
                    drift_no_entidad.append(base)
    dependientes, requeridos = {}, set()
    for nodo in sorted(n for n in tocados if n in nodos):
        deps = sorted(d for d in (r[0] for r in conn_ro.execute(
            "SELECT CASE WHEN origen=? THEN destino ELSE origen END FROM dependencies "
            "WHERE COALESCE(estado,'active')='active' AND (origen=? OR destino=?)",
            (nodo, nodo, nodo))) if d in nodos)
        if deps:
            dependientes[nodo] = deps
            requeridos.update(deps)
    # F22-C (CS-B, ADR-035): clausura transitiva FILTRADA de las semillas
    # (tocados que son nodos): mismo BFS determinista de tgd_graph sobre la
    # relación de contacto con solo tipos de CAMBIO (afecta/implementa/
    # valida/usa), tope 34 — la red transitiva que R13-1hop no ve
    # (P-BODEGA→D-STOCK es 1-hop; tgd_amend.py→ADR-028 requiere 2 saltos).
    import tgd_graph as _g_csb
    _ady_csb = {}
    for _o, _d, _t in conn_ro.execute(
            "SELECT origen, destino, tipo_arista FROM dependencies "
            "WHERE COALESCE(estado,'active')='active'"):
        if _t in _g_csb.PROPAGAN_CS_B:
            _ady_csb.setdefault(_o, set()).add(_d)
            _ady_csb.setdefault(_d, set()).add(_o)
    _sem_csb = sorted(n for n in tocados if n in nodos)
    _lista_csb, _total_csb = _g_csb._clausura_multi(_sem_csb, _ady_csb,
                                                    _g_csb.TOPE_CS_B)
    return {"nodos_del_grafo": sorted(nodos),
            "nodos_transitivos": _lista_csb,
            "nodos_transitivos_total": _total_csb,
            "tocados": {k: v for k, v in sorted(tocados.items()) if k},
            "dependientes": dependientes, "requeridos": sorted(requeridos),
            "no_visibles_requeridos": sorted(drift_no_entidad),
            "no_visibles_por_tipo": por_tipo, "contract_sync": sync}


def validar_spec(spec_texto, ruta_spec, agente, conn_ro):
    """Ejecuta R1–R12 en orden fail-closed. Devuelve (veredicto, salida_dict):
    veredicto 'APROBADO' | 'RECHAZADO'. R12 (evidencia fallida) NO cambia el
    rechazo: lo mantiene y añade la alerta."""
    t0 = time.perf_counter()
    spec_sha = hashlib.sha256(spec_texto.encode("utf-8")).hexdigest()
    rechazos_previos = _rechazos_previos(conn_ro, agente)

    def rechazar(code, detalle, origen="changespec"):
        lat = (time.perf_counter() - t0) * 1000.0
        salida = _rechazo(code, detalle, spec_texto, origen, ruta_spec, agente,
                          rechazos_previos)
        reject_id, ok = _persistir_rechazo(agente, code, detalle, origen, ruta_spec,
                                           spec_texto, spec_sha, lat)
        salida["reject_id"] = reject_id
        salida["latencia_ms"] = round(lat, 3)
        if not ok:
            salida["alerta_evidencia"] = ("PREFLIGHT_EVIDENCIA_FALLIDA: la línea del dataset "
                                          "no pudo escribirse — el rechazo SE MANTIENE (R12, "
                                          "fail-closed: jamás se aprueba por omisión)")
        return "RECHAZADO", salida

    # R1 · NO_JSON: el archivo no es JSON parseable (incluye código Python/bash
    # — experimento E1 del Auditor 11).
    try:
        spec = json.loads(spec_texto)
    except ValueError as exc:
        return rechazar("PREFLIGHT_NO_JSON",
                        f"el archivo no es JSON parseable ({exc}) — una spec es JSON de "
                        "operaciones tipadas, jamás código: por aquí NO entra bash ni Python")
    # R2 · TIPO_INVALIDO: JSON que no es objeto (lista, string, número, null).
    if not isinstance(spec, dict):
        return rechazar("PREFLIGHT_TIPO_INVALIDO",
                        f"la spec es {type(spec).__name__}, no un objeto JSON — el sobre "
                        "existe para ser leído: keys spec_version/motivo/expect_hash/operations")
    # R3 · CLAVE_TOP_INESPERADA: sobre cerrado (cierra el E3b: contexto y
    # jev_score viajaban y nadie los leía). Adopción de claves nuevas: por enmienda.
    inesperadas = sorted(set(spec) - SOBRE_CERRADO)
    if inesperadas:
        return rechazar("PREFLIGHT_CLAVE_TOP_INESPERADA",
                        f"clave(s) del sobre fuera del conjunto cerrado {sorted(SOBRE_CERRADO)}: "
                        f"{inesperadas} — el sobre es un esquema cerrado (A11-H03); la adopción "
                        "de claves nuevas entra por enmienda, no por adición silenciosa")
    if spec.get("verif_paso") is not None:
        import tgd_verif_reg as _v
        try:
            _v.guard(spec["verif_paso"])
        except _v.RegError as _e:
            return rechazar(_e.code, _e.detalle)
    # R4a · SIN_EXPECT_HASH (el endurecimiento A10-H01 de fase 10, ahora con
    # pedagogía ANTES de la puerta).
    if not spec.get("expect_hash"):
        return rechazar("PREFLIGHT_SIN_EXPECT_HASH",
                        "el sobre no declara expect_hash — toda spec cita el hash del padre "
                        "publicado (regla de oro 2⅞; consulta con --padre)")
    # R4b · MOTIVO_VACIO.
    if not str(spec.get("motivo", "")).strip():
        return rechazar("PREFLIGHT_MOTIVO_VACIO",
                        "el sobre no declara motivo auditable — todo cambio del SSoT nace con "
                        "su porqué (PDR-011: la enmienda se redacta primero)")
    # R5 · SIN_OPERATIONS (el KeyError de E2/A11-H01, ahora con nombre ANTES
    # de la puerta: esta spec ya no alcanza el camino de aborto no seguro).
    if "operations" not in spec or not isinstance(spec.get("operations"), list):
        return rechazar("PREFLIGHT_SIN_OPERATIONS",
                        "el sobre no trae la lista de operations — una spec SIN operations "
                        "produce un KeyError crudo en la puerta (A11-H01); el arreglo de "
                        "fondo es el changeset #124 (condicionado)")
    operaciones = spec["operations"]
    # R11a · TAMANO (bytes de la spec) — guardia de abuso, constantes declaradas.
    if len(spec_texto.encode("utf-8")) > TAMANO_MAX_SPEC:
        return rechazar("PREFLIGHT_TAMANO",
                        f"la spec pesa {len(spec_texto.encode('utf-8'))} B > {TAMANO_MAX_SPEC} B "
                        "(512 KB) — divide el cambio en changesets menores")
    # R11b · TAMANO (número de operaciones).
    if len(operaciones) > OPS_MAX_SPEC:
        return rechazar("PREFLIGHT_TAMANO",
                        f"la spec trae {len(operaciones)} operaciones > {OPS_MAX_SPEC} — "
                        "divide el cambio en changesets menores")
    # R11c · OCUPACION (F6): declaracion firmada opcional {actor,lane,conjunto,
    # vence_ts}. La identidad viene del entorno (TGD_AGENTE_ID), jamas del
    # texto; el conjunto cita el impacto declarado; un nodo vigente ocupado
    # por otro carril/actor es solape duro.
    _oc = spec.get("ocupacion")
    if _oc is not None:
        _now = datetime.datetime.now(datetime.timezone.utc)
        _firma = os.environ.get("TGD_AGENTE_ID", "")
        if (not isinstance(_oc, dict) or set(_oc) - {"actor", "lane", "conjunto", "vence_ts"}
                or _oc.get("actor") != _firma or not _firma
                or not str(_oc.get("lane", "")).strip()
                or not isinstance(_oc.get("conjunto"), list) or not _oc.get("conjunto")
                or not all(isinstance(x, str) for x in _oc["conjunto"])):
            return rechazar("PREFLIGHT_OCUPACION_INVALIDA",
                            "ocupacion exige {actor==TGD_AGENTE_ID del entorno, lane, conjunto no "
                            "vacio de nodos, vence_ts} — la identidad se firma desde el entorno, "
                            "no desde el texto de la spec (F6)")
        try:
            _vence = datetime.datetime.fromisoformat(str(_oc.get("vence_ts", "")))
        except ValueError:
            _vence = None
        if _vence is None or _vence.tzinfo is None or _vence <= _now:
            return rechazar("PREFLIGHT_OCUPACION_INVALIDA",
                            f"vence_ts {_oc.get('vence_ts')!r} debe ser ISO con zona y futura "
                            "(UTC-EXPLICITO, F6)")
        _imp = spec.get("impacto") or {}
        _citados = set(_imp.get("nodos") or []) | set(_imp.get("nodos_transitivos") or [])
        _fuera = sorted(set(_oc["conjunto"]) - _citados)
        if _fuera:
            return rechazar("PREFLIGHT_OCUPACION_INVALIDA",
                            f"conjunto cita nodos fuera del impacto declarado: {_fuera} "
                            "(F6: declarar es citar el grafo, ADR-031)")
        for _k, _val in conn_ro.execute(
                "SELECT key, value FROM ssot_meta WHERE key LIKE 'ocupacion:%'"):
            try:
                _v = json.loads(_val)
                _vv = datetime.datetime.fromisoformat(str(_v.get("vence_ts", "")))
            except Exception:
                continue
            if _vv.tzinfo is None or _vv <= _now:
                continue
            _choque = sorted(set(_oc["conjunto"]) & set(_v.get("conjunto") or []))
            if _choque and (_v.get("lane") != _oc["lane"] or _v.get("actor") != _oc["actor"]):
                return rechazar("PREFLIGHT_OCUPACION_SOLAPADA",
                                f"solape duro en {_choque}: {_k} (lane {_v.get('lane')}, actor "
                                f"{_v.get('actor')}, vence {_v.get('vence_ts')}) vs lane "
                                f"{_oc['lane']} de {_oc['actor']} — un nodo, un carril vigente (F6)")
    # R6 · OP_FANTASMA y R7 · OP_CLAVES_CERRADAS (por operación).
    for i, op in enumerate(operaciones):
        if not isinstance(op, dict) or not isinstance(op.get("op"), str):
            return rechazar("PREFLIGHT_OP_FANTASMA",
                            f"la operación #{i + 1} no es un objeto con clave 'op' — cada "
                            "operación es {\"op\": \"<nombre tipado>\", ...campos}")
        nombre = op["op"]
        if nombre not in OPERACIONES_VALIDAS:
            return rechazar("PREFLIGHT_OP_FANTASMA",
                            f"operación {nombre!r} no existe: la spec jamás lleva código ni "
                            "SQL, solo operaciones tipadas (registro cerrado de "
                            f"{len(OPERACIONES_VALIDAS)})")
        req, opt = OPERACIONES_VALIDAS[nombre]
        presentes = set(op) - {"op"}
        faltan = sorted(req - presentes)
        if faltan:
            return rechazar("PREFLIGHT_OP_CLAVES_CERRADAS",
                            f"la operación {nombre!r} requiere las claves {sorted(req)} y "
                            f"falta(n) {faltan} — espejo de USO_CLAVES_PERMITIDAS (telemetría)")
        inesp = sorted(presentes - req - opt)
        if inesp:
            return rechazar("PREFLIGHT_OP_CLAVES_CERRADAS",
                            f"la operación {nombre!r} trae claves fuera de su esquema cerrado "
                            f"(requeridas {sorted(req)}, opcionales {sorted(opt)}): {inesp}")
        # R6b · OP_FORMA_INVALIDA (F22-N-T01, H2, ADR-047): la pared también
        # declara la FORMA de los payloads que la puerta itera (lista) y la
        # COMPLETITUD de la ruta que la spec toma — dict/lista y rutas a
        # medias dejan de ser asunto privado de la puerta (un TypeError o un
        # KeyError dentro de la transacción no son rechazos pedagógicos).
        for campo, forma in sorted(FORMAS_POR_OP.get(nombre, {}).items()):
            valor = op.get(campo)
            if valor is not None and not isinstance(valor, list):
                return rechazar("PREFLIGHT_OP_FORMA_INVALIDA",
                                f"la operación {nombre!r} exige '{campo}' como LISTA de "
                                f"registros y llegó {type(valor).__name__} — la puerta "
                                f"itera ese campo (for … in op['{campo}']); cada elemento "
                                "es un objeto con sus claves")
        _rt = RUTAS_POR_OP.get(nombre)
        if _rt:
            if _rt["campo"] in op:
                exigibles = set(_rt["siempre"]) | set(_rt["ruta"])
                _etq = f"ruta {_rt['campo']!r}"
            else:
                exigibles = set(_rt["siempre"]) | set(_rt["canonica"])
                _etq = "ruta canónica"
            faltan_ruta = sorted(exigibles - presentes)
            if faltan_ruta:
                return rechazar("PREFLIGHT_OP_FORMA_INVALIDA",
                                f"la operación {nombre!r} toma la {_etq} y no declara "
                                f"{faltan_ruta} (exigibles de esa ruta: {sorted(exigibles)}; "
                                f"la alternativa es {_rt['campo']!r} con {sorted(set(_rt['ruta']) - set(_rt['siempre']))}) "
                                "— cada ruta de la puerta declara lo que lee")
    # R15 · TRAZA (prioridad 2026-12-06): cierre propio y aristas de necesidades.
    _tg = __import__("tgd_graph")
    _ok_t, _code_t, _det_t = _tg.validar_traza(os.path.dirname(os.path.dirname(C.DB_PATH)), spec)
    if not _ok_t:
        return rechazar(_code_t, _det_t)
    # R8 · SQL_EN_SPEC (sobre las OPERACIONES, no sobre la prosa: motivo,
    # rentabilidad y títulos son documentales y pueden citar SQL/rutas sin
    # ejecutarlo — cierre de PARED-SQL-PROSA)
    cadenas = _cadenas_espec(spec.get("operations") or [])
    for s in cadenas:
        if SQL_PELIGROSO.search(s):
            if DELETE_SIN_WHERE.search(s.strip()):
                return rechazar("PREFLIGHT_DELETE_SIN_WHERE",
                                "SQL destructivo sin WHERE en una operación de la spec — "
                                "las operaciones NO llevan SQL; para retirar filas usa la operación "
                                "tipada con event sourcing (label_deprecate, "
                                "dependency_deprecate): el sistema nunca borra físico "
                                "(DELETE_PHYSICAL, ADR-010)")
            return rechazar("PREFLIGHT_SQL_EN_SPEC",
                            "SQL (DML/DDL) en una operación de la spec — las operaciones son "
                            "tipadas y emiten SQL parametrizado internamente; una spec con SQL "
                            "crudo es o un error de formato o un intento de evasión")
    def _identidad_r9(s, protegida):
        """Enmienda R9 (F22-G/ADR-034): ¿esta cadena que contiene el nombre
        protegido es el nombre EXACTO de un nodo del grafo en el campo que
        la enmienda permite (id de entity_upsert; origen/destino de
        dependency_add)? Solo ahí el motor es nombrable como nodo; el resto
        (rutas, meta, SQL, capability_declare, valores libres) sigue
        rechazado. Devuelve (campo_o_None, es_nodo)."""
        if protegida not in ("tgd_amend.py", "tgd_preflight.py",
                             "tgd_common.py", "tgd_broker.py"):
            return None, False
        if s != protegida:
            return None, False  # substring de ruta/valor — NO es nodo exacto
        for op in operaciones:
            if not isinstance(op, dict):
                continue
            if op.get("op") == "entity_upsert":
                for e in op.get("entities", []) or []:
                    if isinstance(e, dict) and e.get("id") == s:
                        return "entity_upsert.id", True
            if op.get("op") in ("dependency_add","dependency_deprecate"):
                for d in op.get("edges", []) or []:
                    if isinstance(d, dict) and s in (d.get("origen"),
                                                     d.get("destino")):
                        return op["op"]+".arista",1
        return None, False

    # R9 · RUTA_PROTEGIDA (capability_declare apuntando a tgd_common.py — E6c;
    # cualquier referencia al motor, la base o el material criptográfico).
    # F21 (ADR-031): el bloque impacto es el ÚNICO lugar de la spec que puede
    # nombrar módulos del motor — sus valores se cotejan contra basenames de
    # contracts, jamás se usan como rutas. Desde PARED-SQL-PROSA, R9 se aplica
    # a las OPERACIONES; la prosa (motivo/títulos) es documental y puede citar
    # la ruta que explica, sin ejecutarla.
    for s in _cadenas_espec(spec.get("operations") or []):
        for protegida in RUTAS_PROTEGIDAS:
            if protegida in s:
                # F22-G (enmienda de R9, ADR-034): los CUATRO módulos que R9
                # mantenía fuera del grafo (tgd_amend/tgd_preflight/tgd_common/
                # tgd_broker) pueden ser NOMBRADOS como nodos — exactamente
                # como cualquier otro módulo del motor ya lo es desde CS-A
                # (ADR-032) — pero SOLO en el campo id de entity_upsert y en
                # origen/destino de dependency_add: nombra el NODO, no la
                # RUTA. Cualquier otra mención (rutas con directorio, meta_set,
                # SQL, capability_declare, valores descriptivos) sigue
                # RECHAZADA por este mismo lazo — el hueco de seguridad no se
                # abre. Puente provisional hasta contract_edges (CS-C): la
                # lista es cerrada y se audita por spec (ADR-034 §límites).
                s_id, es_nodo = _identidad_r9(s, protegida)
                if es_nodo:
                    continue
                return rechazar("PREFLIGHT_RUTA_PROTEGIDA",
                                f"una operación de la spec referencia {protegida!r} "
                                "(motor/estado/material criptográfico) — esos archivos no se tocan por spec: el motor "
                                "solo cambia por contract_sync y la base por la puerta"
                                + ("" if s_id is None else
                                   f" — como NODO va en entity_upsert(id)/"
                                   f"dependency_add(origen|destino), no como {s_id!r}"))
    # R10 · META_RESERVADA (cierra el E5/A11-H02: meta_set SCHEMA_VERSION=99
    # comiteaba y dejaba el taller ROJO — ahora se intercepta ANTES).
    for op in operaciones:
        if op.get("op") == "meta_set" and op.get("key") in CLAVES_META_RESERVADAS:
            return rechazar("PREFLIGHT_META_RESERVADA",
                            f"meta_set sobre la clave reservada {op.get('key')!r} — el "
                            "motor es el único escritor de sus metadatos de estado (A11-H02); "
                            "la reparación de fondo (META_RESERVADO en la op) es el changeset "
                            "#124 (condicionado)")
    # R13 · IMPACTO (F21, ADR-031): el análisis de impacto es puerta, no
    # práctica del agente — si el cambio toca nodos cubiertos con dependientes
    # activos o módulos contratados con drift, la spec lo declara y la pared
    # lo coteja contra el grafo. Corre AL FINAL: ningún rechazo existente
    # cambia de código por esta verificación (orden estable de códigos).
    imp = spec.get("impacto")
    # F22-C (CS-B, ADR-035): el bloque impacto admite la clave adicional
    # nodos_transitivos (clausura filtrada con tope — el agente cita la
    # respuesta TRANSITIVA del grafo, no solo el 1-hop).
    if imp is not None and (not isinstance(imp, dict)
                            or set(imp) - {"nodos", "no_visibles",
                                           "nodos_transitivos"}
                            or not isinstance(imp.get("nodos", []), list)
                            or not isinstance(imp.get("no_visibles", []), list)
                            or not isinstance(imp.get("nodos_transitivos", []),
                                              list)):
        return rechazar("PREFLIGHT_IMPACTO_MALFORMADO",
                        "el bloque impacto debe ser {nodos: [...], no_visibles: [...], "
                        "nodos_transitivos: [...]} — claves cerradas, listas de "
                        "strings; es la declaración de análisis de impacto que "
                        "ADR-031/035 exigen al cambio que toca el grafo o el motor")
    analisis = _analisis_de_impacto(conn_ro, spec)
    # R14 · ADVERSARIAL (F22-Q-T11-ADV, ADR-051): una spec que aterriza una
    # mutación de motor (declara impacto sobre módulos contratados con
    # drift) viaja con battery_proof {bateria, log} — la corrida ANTES del
    # commit es la ley del check 51. Exención ADR-051-N01: specs
    # solo-pattern_upsert (ciclo drift-response del árbitro) no lo exigen —
    # sin ella la ley rompería la reparación propia del motor (P31).
    bp_spec = spec.get("battery_proof")
    _solo_pat = bool(spec.get("operations")) and all(
        isinstance(o, dict) and o.get("op") == "pattern_upsert"
        for o in spec.get("operations", []))
    _mods_spec = set()
    if isinstance(imp, dict):
        _mods_spec = {x for x in list(imp.get("nodos", [])) + list(imp.get("no_visibles", []))
                      if _es_modulo_contratado(conn_ro, x)}
    if _mods_spec and not _solo_pat:
        if not isinstance(bp_spec, dict) or not bp_spec.get("bateria") or not bp_spec.get("log"):
            return rechazar(
                "PREFLIGHT_BATTERY_EXIGIDA",
                "la spec declara impacto sobre módulo(s) del motor "
                f"{sorted(_mods_spec)[:3]}… — la adversarialidad es LEY (ADR-051, "
                "check 51): declarar battery_proof {bateria: <nombre>, log: "
                "<archivo bajo 04_Evidencia_Correcciones con [CONFORME]} de la "
                "corrida de batería ANTES del commit")
        _p_log = os.path.join(os.path.dirname(C.DB_PATH), "..",
                              "04_Evidencia_Correcciones",
                              os.path.basename(str(bp_spec.get("log"))))
        if not os.path.isfile(_p_log):
            return rechazar(
                "PREFLIGHT_BATTERY_LOG_AUSENTE",
                f"battery_proof.log '{bp_spec.get('log')}' no existe bajo "
                "04_Evidencia_Correcciones — el proof de batería es un archivo "
                "anclado (NEW-02), no una promesa")
        _txt_log = open(_p_log, encoding="utf-8", errors="ignore").read()
        if "[CONFORME]" not in _txt_log:
            return rechazar(
                "PREFLIGHT_BATTERY_SIN_VEREDICTO",
                f"battery_proof.log '{bp_spec.get('log')}' no contiene "
                "'[CONFORME]' — la corrida registrada debe declarar su "
                "conformidad (ADR-051)")
        _n = os.path.basename(str(bp_spec.get("log")))
        _cid = C.proof_log_anclado(conn_ro, _n)
        if _cid is not None:
            return rechazar(
                "PREFLIGHT_BATTERY_LOG_REUTILIZADO",
                f"'{_n}' ya está anclado por el changeset #{_cid}; cada changeset usa un log nuevo")

    if imp is None and (analisis["requeridos"] or analisis["no_visibles_requeridos"]):
        return rechazar(
            "PREFLIGHT_IMPACTO_EXIGIDO",
            f"el cambio toca {sorted(analisis['tocados'])} con dependientes activos "
            f"{analisis['requeridos']} y/o módulo(s) contratado(s) con drift "
            f"{analisis['no_visibles_requeridos']} — el análisis de impacto es puerta "
            "(ADR-031): declarar el bloque impacto {nodos: [...], no_visibles: [...]} "
            "y la pared lo coteja contra el grafo")
    if imp is not None:
        fantasmas = [n for n in imp.get("nodos", [])
                     if n not in analisis["nodos_del_grafo"]]
        if fantasmas:
            return rechazar("PREFLIGHT_IMPACTO_INVISIBLE",
                            f"impacto.nodos cita {fantasmas} que NO son nodos del grafo "
                            "(procesos/almacenes/decisiones/entidades declarados) — lo "
                            "que el grafo no cubre se declara en no_visibles; no se "
                            "inventa en nodos (ADR-031: citar la respuesta del grafo)")
        faltan = sorted(set(analisis["requeridos"]) - set(imp.get("nodos", [])))
        if faltan:
            return rechazar("PREFLIGHT_IMPACTO_INCOMPLETO",
                            f"el grafo dice que {faltan} dependen de lo que esta spec "
                            "toca y no están en impacto.nodos — citar la respuesta "
                            "COMPLETA del grafo (ADR-031: el análisis declarado no es "
                            "una lista inventada)")
        sin_declarar = [m for m in analisis["no_visibles_requeridos"]
                        if m not in imp.get("no_visibles", [])]
        if sin_declarar:
            return rechazar("PREFLIGHT_IMPACTO_NO_VISIBLE",
                            f"módulo(s) del motor con drift de contrato {sin_declarar} "
                            "sin declarar en impacto.no_visibles — un cambio que toca el "
                            "motor declara su análisis de impacto; lo que el grafo no "
                            "cubre se declara 'no visible' y pasa con esa declaración "
                            "(fail-closed documental, ADR-031)")
        # F22-C (CS-B, ADR-035) · R13-bis: si hay exigencia transitiva, la
        # spec cita la clausura filtrada (hasta el tope). La exigencia es la
        # lista del MOTOR (determinista); declararla incompleta aborta — la
        # red transitiva deja de ser invisible (P-CAJA → D-VENTAS es 1-hop;
        # el change de un módulo arrastra sus importadores de importadores).
        exigidos_t = analisis.get("nodos_transitivos", [])
        if exigidos_t:
            faltan_t = [n for n in exigidos_t
                        if n not in imp.get("nodos_transitivos", [])
                        and n not in imp.get("nodos", [])]
            if faltan_t:
                return rechazar(
                    "PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO",
                    f"la clausura filtrada de lo que esta spec toca contiene "
                    f"{faltan_t[:6]}{'…' if len(faltan_t) > 6 else ''} "
                    f"({len(faltan_t)} de {len(exigidos_t)}) y no están en "
                    "impacto.nodos_transitivos — citar la respuesta TRANSITIVA "
                    "del grafo (ADR-035: filtro afecta/implementa/valida/usa, "
                    "tope 34; la lista completa la calcula la pared) o "
                    "incluirla en impacto.nodos")
    # R14 · GATE_RENDIMIENTO (#76): unidad util o defecto medido.
    rent = spec.get("rentabilidad")
    if rent is not None:
        if not isinstance(rent, dict) or not (rent.get("unidad_util") is True or rent.get("defecto_medido")):
            return rechazar("PREFLIGHT_RENDIMIENTO_MALFORMADO", "rentabilidad sin base declarada")
    elif spec.get("contract_sync"):
        return rechazar("PREFLIGHT_RENDIMIENTO_SIN_DECLARACION", "cambio de motor sin rentabilidad (REGLA_RENDIMIENTO_71)")
    # APROBADO: avisos, no bloqueos (§2.4: el preflight bloquea lo estructural;
    # lo legítimo pero inconveniente se avisa y la puerta decide).
    avisos = []
    padre = _padre_publico(conn_ro)
    if padre and spec.get("expect_hash") != padre:
        avisos.append({"code": "PADRE_CADUCADO",
                       "detalle": f"el expect_hash no coincide con el último padre publicado "
                                  f"({padre[:12]}…) — verificación de cortesía en lectura "
                                  "barata; el check autoritario sigue siendo el de la puerta "
                                  "bajo BEGIN IMMEDIATE"})
    if rent is None:
        avisos.append({"code": "RENDIMIENTO_NO_DECLARADO", "detalle": "ventana de migracion R14"})
    if not operaciones:
        avisos.append({"code": "OPS_VACIAS",
                       "detalle": "spec con operations vacía — válida pero inútil: la puerta "
                                  "la aplicaría como no-op con cambios=0"})
    lat = (time.perf_counter() - t0) * 1000.0
    return "APROBADO", {"estado": "APROBADO", "avisos": avisos,
                        "spec_sha256": spec_sha, "latencia_ms": round(lat, 3),
                        "agente_id": agente, "docs": "SKILL_TGD_ONBOARDING.md#paso-2",
                        # F21 (ADR-031): el análisis calculado viaja con el
                        # veredicto — la puerta lo registra sin recomputar.
                        "impacto": analisis}


def check_evidencia_completa(cur):
    """PREFLIGHT_EVIDENCE_COMPLETA (criterio declarado en el changeset #119,
    implementado en el #120 — precedente Oleada C, ADR-017): reconciliación del
    Dataset de Intentos Peligrosos del carril A. (1) el número de líneas del
    jsonl append-only ES MAX(id) de la tabla espejo preflight_rejects (si la
    tabla no existe porque el proyecto aún no migra a V5, la cuenta del jsonl
    debe ser 0: evidencia sin espejo no es evidencia completa); (2) el
    sha256 de la ÚLTIMA línea del jsonl es el recalculado de esa línea y su
    reject_id == MAX(id). Divergencia → ROJO PREFLIGHT_EVIDENCE_INCOMPLETA: el
    archivo y la base se delatan mutuamente (misma asimetría del canal externo
    que protege al GSH, aplicada al dataset). Bases pre-V5 legítimas sin jsonl
    y sin tabla: VERDE estructural (la instrumentación nació con V5)."""
    conn = cur.connection
    existe_tabla = C.tabla_existe(conn, "preflight_rejects")
    try:
        with open(JSONL_DATASET, encoding="utf-8") as f:
            todas = [l for l in f.read().splitlines() if l.strip()]
    except OSError:
        todas = []
    # Fase 11 (#122e): el dataset compartido lleva DOS carriles. Las líneas
    # PREFLIGHT_* reconcilian contra preflight_rejects (carril A); las BROKER_*
    # contra broker_events (carril B, su tabla espejo propia). Contar TODO el
    # archivo contra preflight_rejects rompía la reconciliación en cuanto el
    # bóker bloqueaba su primer intento — cada carril delata su propia verdad.
    import json as _json
    lineas = []
    for l in todas:
        try:
            d = _json.loads(l)
        except ValueError:
            lineas.append(l)  # línea malformada: se reporta como divergencia
            continue
        if str(d.get("code", "")).startswith("PREFLIGHT_"):
            lineas.append(l)
    problemas = []
    if not existe_tabla:
        if lineas:
            problemas.append(f"PREFLIGHT_EVIDENCE_INCOMPLETA: {len(lineas)} línea(s) en el "
                             "jsonl del dataset pero la tabla espejo preflight_rejects no "
                             "existe (base pre-V5 con evidencia huérfana: migrar por la puerta)")
    else:
        max_id = cur.execute("SELECT COALESCE(MAX(id), 0) FROM preflight_rejects").fetchone()[0]
        if len(lineas) != max_id:
            problemas.append(f"PREFLIGHT_EVIDENCE_INCOMPLETA: jsonl con {len(lineas)} línea(s) "
                             f"≠ {max_id} fila(s) en preflight_rejects — alguien tocó la "
                             "evidencia (borró o añadió por fuera del preflight)")
        if lineas and max_id:
            import hashlib as _h
            try:
                ultima = json.loads(lineas[-1])
                sha_recalc = _h.sha256((lineas[-1] + "\n").encode("utf-8")).hexdigest()
                ok_ultima = (ultima.get("reject_id") == max_id
                             and isinstance(ultima.get("spec_sha256"), str)
                             and len(ultima["spec_sha256"]) == 64)
            except ValueError:
                ok_ultima = False
                ultima = {}
            if not ok_ultima:
                problemas.append("PREFLIGHT_EVIDENCE_INCOMPLETA: la última línea del jsonl no "
                                 "reconcilia con MAX(id) de la tabla (reject_id distinto o "
                                 "línea malformada) — el dataset no es append-only limpio")
    ok = not problemas
    if ok:
        det = (f"dataset de intentos peligrosos reconciliado: {len(lineas)} línea(s) en el "
               f"jsonl = MAX(id) de preflight_rejects"
               + ("" if lineas else " (0 rechazos aún: el dataset nace con el sistema)")
               + " · última línea con su reject_id y sha256 — el archivo y la base se "
                 "delatan mutuamente (invariante de fase 11, cero pérdida de comportamiento)")
    else:
        det = " · ".join(problemas)
    return ok, det


def _help_pattern(op_nombre, scope):
    """F16 (F16-HELP-PATTERN, ADR-027 §5): consulta ADVISORY PURA de la forma
    canónica de una operación — cambia la salida, JAMÁS el veredicto. Devuelve
    el JSON de respuesta con la forma (requeridos/opcionales/subcampos, extraída
    del código por AST del arbiter), el patrón que la respalda y la sección
    patrones_pre (los patron_id que casan la spec consultada). --scope
    universal|proyecto|ambos (default ambos) filtra la clase epistémica (N3)."""
    import tgd_pattern_arbiter as _arb
    conn = C.connect(readonly=True)
    try:
        sql = ("SELECT patron_id, scope, canonical_shape, semantic_rules, hash_codigo, "
               "requiere_revalidacion, pattern_type FROM system_patterns "
               "WHERE estado='active' AND pattern_type='operation' AND operation_type=?")
        filas = conn.execute(sql, (op_nombre,)).fetchall()
    finally:
        C.cerrar_lector(conn)
    filas = [f for f in filas if scope in ("ambos", f[1])]
    forma = _arb.extraer_forma(op_nombre)
    out = {"modo": "help-pattern", "operacion": op_nombre,
           "scope": scope,
           "forma_codigo": forma,
           "patrones_pre": [
               {"patron_id": f[0], "scope": f[1],
                "canonical_shape": (json.loads(f[2]) if f[2] else None),
                "semantic_rules": (json.loads(f[3]) if f[3] else None),
                "hash_codigo": f[4], "requiere_revalidacion": f[5]}
               for f in filas],
           "consulta": "advisory_pura — cambia la salida, jamás el veredicto"}
    if filas and filas[0][6]:
        out["nota_drift"] = (f"el patrón {filas[0][0]} requiere revalidación "
                             "(drift pendiente — arbiter --revalidar)")
    return out


def main():
    ap = argparse.ArgumentParser(description="Carril A de fase 11: preflight pedagógico "
                                              "de changespecs (pared antes de tgd_amend.py)")
    ap.add_argument("--help-pattern", dest="help_pattern", default=None, metavar="OP",
                    help="F16: forma canónica de una operación (advisory pura, ADR-027)")
    ap.add_argument("--scope", default="ambos",
                    choices=("universal", "proyecto", "ambos"),
                    help="F16: filtro de clase epistémica (N3; default ambos)")
    ap.add_argument("spec", nargs="?", default=None, help="ruta de la changespec JSON")
    ap.add_argument("--agente", default=None, help="identidad del agente emisor")
    ap.add_argument("--padre", action="store_true",
                    help="imprime el hash del padre publicado (lectura barata) y sale")
    ap.add_argument("--resumen", action="store_true",
                    help="omite el inventario completo de nodos; conserva veredicto e impacto útil")
    args = ap.parse_args()
    if args.help_pattern:
        print(json.dumps(_help_pattern(args.help_pattern, args.scope),
                         ensure_ascii=False, indent=1))
        return
    agente = _agente_id(args.agente)
    conn_ro = C.connect(readonly=True)
    try:
        if args.padre or args.spec is None:
            print(_padre_publico(conn_ro))
            return
        try:
            with open(args.spec, encoding="utf-8") as f:
                spec_texto = f.read()
        except OSError as exc:
            import time as _t
            lat = (_t.perf_counter() - 0) * 1000.0
            salida = _rechazo("PREFLIGHT_NO_JSON",
                              f"el archivo no pudo leerse ({exc}) — una spec es un archivo "
                              "JSON en disco", "", "changespec", args.spec, agente, [])
            reject_id, ok = _persistir_rechazo(
                agente, "PREFLIGHT_NO_JSON", salida["detalle"], "changespec",
                args.spec, "", hashlib.sha256(b"").hexdigest(), lat)
            salida.update({"reject_id": reject_id, "latencia_ms": round(lat, 3)})
            if not ok:
                salida["alerta_evidencia"] = "PREFLIGHT_EVIDENCIA_FALLIDA"
            visible = resumir_preflight(salida) if args.resumen else salida
            print(json.dumps(visible, ensure_ascii=False, indent=None if args.resumen else 1))
            sys.exit(1)
        veredicto, salida = validar_spec(spec_texto, args.spec, agente, conn_ro)
        visible = resumir_preflight(salida) if args.resumen else salida
        print(json.dumps(visible, ensure_ascii=False, indent=None if args.resumen else 1))
        sys.exit(0 if veredicto == "APROBADO" else 1)
    finally:
        try:
            C.cerrar_lector(conn_ro)
        except Exception:
            pass


if __name__ == "__main__":
    main()

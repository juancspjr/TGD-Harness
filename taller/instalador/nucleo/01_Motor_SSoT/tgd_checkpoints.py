# tgd_checkpoints.py - nucleo append-only (schema v15).
# Autoriza: ADR-1244, ADR-015, ADR-024.
# Cabecera de conexiones: sqlite3 -> checkpoints;
# filesystem -> snapshots. No comitea: cierra su TX.
"""Bloques canónicos HMAC, cobertura exacta y artefactos congelados.

El cuerpo es la única fuente firmada. Las columnas materiales, la cobertura y
los artefactos deben reproducirlo exactamente. La firma tiene dominio tipado y
no se presenta como no-repudio. Toda mutación de evidencia sellada aborta;
si un atacante la fuerza, la verificación la detecta.
"""
import bisect
import datetime
import hashlib
import hmac
import json
import os
import re
from pathlib import Path

import tgd_common as C

SCOPES = ("defect_log", "audit_sessions", "audit_findings", "audit_reasoning")
SCOPES_APPEND = ("defect_log", "audit_findings", "audit_reasoning")
KINDS = ("journal", "audit", "evidence")
MODES = ("hash", "snapshot")
CERO = "0" * 64
POLITICA = "ADR-CHECKPOINT-BLOCKS-1244"
GENESIS_BLOCK_ID = "CP-GENESIS-15"
ARTIFACT_ROOT_DEFAULT = "04_Evidencia_Correcciones/checkpoints"
FIRMA_DOMINIO = "TGD:CHECKPOINT_BLOCK:v1"
LEGACY_SCHEMA = "CHECKPOINT_LEGACY_SESSIONS_V1"
LEGACY_METADATA_ENV = "TGD_CHECKPOINT_LEGACY_METADATA"
_LEGACY_FALLBACK = (
    ("9fcce40e7ae5f51b35901953f67f8e94"
     + "97facdf0fa7d58d4990cbb3e3ac50a4d"),
    ("e20223209fbafe6c80fa008ff4394c29"
     + "be4fa9d6def71eb196c88bf3bbcde84f"), 16)
CLAVES_CUERPO = frozenset({
    "format", "block_id", "seq", "kind", "mode", "prev_hash", "gsh",
    "origin_tipo", "origin_id", "policy_ref", "created_at", "cobertura",
    "artefactos",
})
COLUMNAS_BLOQUE = (
    "block_id", "seq", "kind", "mode", "prev_hash", "cuerpo_json",
    "block_hash", "firma_hmac", "gsh", "origen_tipo", "origen_id",
    "policy_ref", "created_at",
)
COLUMNAS_COBERTURA = ("id", "block_id", "scope", "key_from", "key_to",
                      "sha256", "n_items")
COLUMNAS_ARTEFACTOS = ("id", "block_id", "kind", "source_path",
                       "snapshot_path", "sha256", "bytes", "finding_id")
CLAVES_ARTEFACTO = frozenset({
    "kind", "source_path", "snapshot_path", "sha256", "bytes", "finding_id",
})

# Dos guardas INSERT impiden escribir hallazgos
# tras cerrar sesion; las otras 14 son inmutabilidad fisica.
INMUTABLES = (
    ("defect_log", "UPDATE"), ("defect_log", "DELETE"),
    ("audit_sessions", "UPDATE"), ("audit_sessions", "DELETE"),
    ("audit_findings", "UPDATE"), ("audit_findings", "DELETE"),
    ("audit_findings", "INSERT"),
    ("audit_reasoning", "UPDATE"), ("audit_reasoning", "DELETE"),
    ("audit_reasoning", "INSERT"),
    ("checkpoint_blocks", "UPDATE"), ("checkpoint_blocks", "DELETE"),
    ("checkpoint_coverage", "UPDATE"), ("checkpoint_coverage", "DELETE"),
    ("checkpoint_artifacts", "UPDATE"), ("checkpoint_artifacts", "DELETE"),
)

_HEX64 = re.compile(r"[0-9a-f]{64}\Z")
_TRIGGER_INMUTABLE = re.compile(r"trg_.+_inmutable_(?:INSERT|UPDATE|DELETE)\Z")


def _canon(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def _hex64(valor):
    return isinstance(valor, str) and _HEX64.fullmatch(valor) is not None


def _entero(valor):
    return isinstance(valor, int) and not isinstance(valor, bool)


def _ahora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _existe(conn, tabla):
    return C.tabla_existe(conn, tabla)


def _version(conn):
    if not _existe(conn, "ssot_meta"):
        return 0
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    try:
        return int(fila[0]) if fila else 0
    except (TypeError, ValueError):
        return 0


def _gsh(conn):
    if not _existe(conn, "ssot_meta"):
        raise RuntimeError("CHECKPOINT_GSH_AUSENTE")
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()
    if not fila or not _hex64(fila[0]):
        raise RuntimeError("CHECKPOINT_GSH_INVALIDO")
    return fila[0]


def _firma(block_hash, kind="journal", mode="hash"):
    """HMAC con dominio, tipo y modo; nunca HMAC del hash desnudo."""
    if not _hex64(block_hash) or kind not in KINDS or mode not in MODES:
        raise ValueError("CHECKPOINT_SIGNATURE_INPUT_INVALIDO")
    mensaje = _canon({"domain": FIRMA_DOMINIO, "kind": kind, "mode": mode,
                      "block_hash": block_hash})
    return C._mac(mensaje)


def _sin_duplicados(pares):
    resultado = {}
    for clave, valor in pares:
        if clave in resultado:
            raise ValueError("CHECKPOINT_BODY_DUPLICATE_KEY:" + str(clave))
        resultado[clave] = valor
    return resultado


def _cargar_cuerpo(texto):
    def _constante_invalida(valor):
        raise ValueError("CHECKPOINT_BODY_NON_FINITE:" + valor)
    return json.loads(texto, object_pairs_hook=_sin_duplicados,
                      parse_constant=_constante_invalida)


def _fila_dict(cur):
    return dict(zip([d[0] for d in cur.description], cur.fetchone()))


def _max_rowid(conn, scope):
    return int(conn.execute(f"SELECT COALESCE(MAX(rowid),0) FROM {scope}").fetchone()[0])


def _cubierto(conn, scope):
    return int(conn.execute(
        "SELECT COALESCE(MAX(key_to),0) FROM checkpoint_coverage WHERE scope=?",
        (scope,)).fetchone()[0])


def _hash_rango(conn, scope, desde, hasta):
    return C.hash_tabla_where(conn, scope, "rowid", "rowid BETWEEN ? AND ?",
                              (desde, hasta))


def _ids_rango(conn, scope, desde, hasta):
    return [int(r[0]) for r in conn.execute(
        f"SELECT rowid FROM {scope} WHERE rowid BETWEEN ? AND ? ORDER BY rowid",
        (desde, hasta))]


def _cobertura_valida(x):
    return (isinstance(x, dict) and set(x) == {"scope", "key_from", "key_to",
                                               "sha256", "n_items"}
            and x.get("scope") in SCOPES and _entero(x.get("key_from"))
            and _entero(x.get("key_to")) and x["key_from"] >= 1
            and x["key_to"] >= x["key_from"] and _entero(x.get("n_items"))
            and x["n_items"] > 0 and _hex64(x.get("sha256")))


def _artefacto_valido(x):
    if not isinstance(x, dict) or set(x) != CLAVES_ARTEFACTO:
        return False
    return (isinstance(x.get("kind"), str) and bool(x["kind"].strip())
            and isinstance(x.get("source_path"), str) and bool(x["source_path"].strip())
            and (x.get("snapshot_path") is None or
                 (isinstance(x.get("snapshot_path"), str)
                  and bool(x["snapshot_path"].strip())))
            and _hex64(x.get("sha256")) and _entero(x.get("bytes"))
            and x["bytes"] >= 0
            and (x.get("finding_id") is None or
                 (isinstance(x.get("finding_id"), str)
                  and bool(x["finding_id"].strip()))))


def _normalizar_artefactos(artefactos):
    if artefactos is None:
        return []
    if not isinstance(artefactos, (list, tuple)):
        raise RuntimeError("CHECKPOINT_ARTIFACT_LIST_INVALIDO")
    resultado = []
    for artefacto in artefactos:
        if not _artefacto_valido(artefacto):
            raise RuntimeError("CHECKPOINT_ARTIFACT_INVALIDO")
        copia = dict(artefacto)
        if copia.get("snapshot_path") is None:
            raise RuntimeError("EVIDENCE_SNAPSHOT_MISSING:" + copia["source_path"])
        resultado.append(copia)
    return sorted(resultado, key=_canon)


def _rangos_desde_ids(conn, scope, ids):
    """Rangos de rowids existentes y consecutivos; los huecos históricos no se inventan."""
    if not ids:
        return []
    grupos, actual = [], [ids[0]]
    for rowid in ids[1:]:
        if rowid == actual[-1] + 1:
            actual.append(rowid)
        else:
            grupos.append(actual)
            actual = [rowid]
    grupos.append(actual)
    return [{"scope": scope, "key_from": grupo[0], "key_to": grupo[-1],
             "sha256": _hash_rango(conn, scope, grupo[0], grupo[-1]),
             "n_items": len(grupo)} for grupo in grupos]


def _cobertura_rango(conn, scope, force=False):
    if not _existe(conn, scope):
        return []
    intervalos = _intervalos_cubiertos(conn, scope)
    ids = [int(r[0]) for r in conn.execute(f"SELECT rowid FROM {scope} ORDER BY rowid")]
    pendientes = _no_cubiertos(ids, intervalos)
    return _rangos_desde_ids(conn, scope, pendientes)


def _intervalos_cubiertos(conn, scope):
    return [(int(a), int(b)) for a, b in conn.execute(
        "SELECT key_from,key_to FROM checkpoint_coverage WHERE scope=? "
        "ORDER BY key_from,key_to", (scope,))]


def _cubierto_por(rowid, intervalos):
    return any(a <= rowid <= b for a, b in intervalos)


def _no_cubiertos(ids, intervalos):
    """Ids sin cobertura en una pasada (bisect + maximo prefijo de fines).

    Misma semantica que aplicar _cubierto_por a cada id: cubierto si algun
    intervalo contiene al id. Ordena los intervalos una vez; no muta la
    entrada del llamante."""
    if not intervalos:
        return list(ids)
    ordenados = sorted(intervalos)
    inicios = [a for a, _b in ordenados]
    prefijo_max = []
    _max = None
    for _a, _b in ordenados:
        _max = _b if _max is None or _b > _max else _max
        prefijo_max.append(_max)
    fuera = []
    for rowid in ids:
        i = bisect.bisect_right(inicios, rowid) - 1
        if i < 0 or prefijo_max[i] < rowid:
            fuera.append(rowid)
    return fuera


def _cobertura_sesiones(conn, force=False):
    """Solo filas cerradas; una sesión abierta no se sella ni se reescribe."""
    if not _existe(conn, "audit_sessions"):
        return []
    intervalos = _intervalos_cubiertos(conn, "audit_sessions")
    cerradas = [int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions WHERE veredicto!='EN_CURSO' ORDER BY rowid")]
    pendientes = _no_cubiertos(cerradas, intervalos)
    if not pendientes:
        return []
    grupos, actual = [], [pendientes[0]]
    for rowid in pendientes[1:]:
        if rowid == actual[-1] + 1:
            actual.append(rowid)
        else:
            grupos.append(actual)
            actual = [rowid]
    grupos.append(actual)
    return [{"scope": "audit_sessions", "key_from": grupo[0],
             "key_to": grupo[-1], "sha256": _hash_rango(
                 conn, "audit_sessions", grupo[0], grupo[-1]),
             "n_items": len(grupo)} for grupo in grupos]


def _cobertura_nueva(conn, scopes, force):
    resultado = []
    for scope in scopes:
        entradas = (_cobertura_sesiones(conn, force) if scope == "audit_sessions"
                    else _cobertura_rango(conn, scope, force))
        resultado.extend(entradas)
    return resultado


def _columnas(conn, tabla):
    return [r[1] for r in conn.execute(f"PRAGMA table_info({tabla})")]


def _esquema_completo(conn):
    return all(_existe(conn, t) for t in
               ("checkpoint_blocks", "checkpoint_coverage", "checkpoint_artifacts"))


def _problemas_esquema(conn):
    esperado = {
        "checkpoint_blocks": set(COLUMNAS_BLOQUE),
        "checkpoint_coverage": set(COLUMNAS_COBERTURA),
        "checkpoint_artifacts": set(COLUMNAS_ARTEFACTOS),
    }
    problemas = []
    for tabla, columnas in esperado.items():
        if not _existe(conn, tabla):
            problemas.append("CHECKPOINT_SCHEMA_AUSENTE:" + tabla)
        elif set(_columnas(conn, tabla)) != columnas:
            problemas.append("CHECKPOINT_SCHEMA_DRIFT:" + tabla)
    return problemas


def _cobertura_db(conn, block_id):
    cur = conn.execute(
        "SELECT id,block_id,scope,key_from,key_to,sha256,n_items "
        "FROM checkpoint_coverage WHERE block_id=? ORDER BY id", (block_id,))
    return [{k: v for k, v in zip(("id", "block_id", "scope", "key_from",
                                   "key_to", "sha256", "n_items"), fila)}
            for fila in cur.fetchall()]


def _artefactos_db(conn, block_id):
    cur = conn.execute(
        "SELECT id,block_id,kind,source_path,snapshot_path,sha256,bytes,finding_id "
        "FROM checkpoint_artifacts WHERE block_id=? ORDER BY id", (block_id,))
    return [{k: v for k, v in zip(("id", "block_id", "kind", "source_path",
                                   "snapshot_path", "sha256", "bytes", "finding_id"), fila)}
            for fila in cur.fetchall()]


def _sin_id(fila):
    return {k: v for k, v in fila.items() if k not in ("id", "block_id")}


def _validar_cuerpo(cuerpo):
    problemas = []
    if not isinstance(cuerpo, dict):
        return ["CHECKPOINT_BODY_INVALIDO"]
    if set(cuerpo) != CLAVES_CUERPO:
        problemas.append("CHECKPOINT_BODY_KEYS_INVALID")
    if cuerpo.get("format") != 1:
        problemas.append("CHECKPOINT_BODY_FORMAT_INVALIDO")
    if not _entero(cuerpo.get("seq")) or cuerpo.get("seq", 0) < 1:
        problemas.append("CHECKPOINT_SEQ_INVALIDO")
    if cuerpo.get("kind") not in KINDS:
        problemas.append("CHECKPOINT_KIND_INVALIDO")
    if cuerpo.get("mode") not in MODES:
        problemas.append("CHECKPOINT_MODE_INVALIDO")
    if cuerpo.get("kind") == "evidence" and cuerpo.get("mode") != "snapshot":
        problemas.append("CHECKPOINT_EVIDENCE_MODE_INVALIDO")
    for clave in ("prev_hash", "gsh"):
        if not _hex64(cuerpo.get(clave)):
            problemas.append("CHECKPOINT_HASH_INVALIDO:" + clave)
    for clave in ("block_id", "origin_tipo", "origin_id", "policy_ref", "created_at"):
        if not isinstance(cuerpo.get(clave), str) or not cuerpo[clave].strip():
            problemas.append("CHECKPOINT_METADATA_INVALIDO:" + clave)
    cobertura = cuerpo.get("cobertura")
    if not isinstance(cobertura, list) or any(not _cobertura_valida(x) for x in cobertura):
        problemas.append("CHECKPOINT_COVERAGE_BODY_INVALIDO")
    artefactos = cuerpo.get("artefactos")
    if not isinstance(artefactos, list) or any(not _artefacto_valido(x) for x in artefactos):
        problemas.append("CHECKPOINT_ARTIFACT_BODY_INVALIDO")
    if cuerpo.get("kind") == "evidence" and not artefactos:
        problemas.append("EVIDENCE_SNAPSHOT_MISSING:" + str(cuerpo.get("block_id")))
    return problemas


def _validar_fila(conn, fila, _cob=None, _art=None, _cuerpo=None):
    # F22-Q-V62 (1.3): _cob/_art/_cuerpo precargados por verificar() (mismos
    # datos que _cobertura_db/_artefactos_db/_cargar_cuerpo; canon una vez).
    problemas = []
    bid = str(fila.get("block_id", "?"))
    if set(fila) != set(COLUMNAS_BLOQUE):
        return ["CHECKPOINT_SCHEMA_DRIFT:checkpoint_blocks"]
    if _cuerpo is None:
        try:
            cuerpo = _cargar_cuerpo(fila["cuerpo_json"])
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            return [f"CHECKPOINT_BODY_JSON_INVALIDO:{bid}:{exc}"]
        canon = _canon(cuerpo)
    else:
        cuerpo, _exc = _cuerpo
        if _exc is not None:
            return [f"CHECKPOINT_BODY_JSON_INVALIDO:{bid}:{_exc}"]
        canon = _canon(cuerpo)
    if fila["cuerpo_json"] != canon:
        problemas.append("CHECKPOINT_BODY_NONCANONICAL:" + bid)
    problemas.extend(f"{p}:{bid}" for p in _validar_cuerpo(cuerpo))
    cuerpo_a_columna = {"origin_tipo": "origen_tipo", "origin_id": "origen_id"}
    for clave in CLAVES_CUERPO - {"cobertura", "artefactos", "format"}:
        columna = cuerpo_a_columna.get(clave, clave)
        if fila.get(columna) != cuerpo.get(clave):
            problemas.append("CHECKPOINT_BODY_COLUMN_MISMATCH:" + bid + ":" + clave)
    if isinstance(cuerpo, dict):
        esperado = hashlib.sha256(canon.encode("utf-8")).hexdigest()
        if not _hex64(fila.get("block_hash")) or fila["block_hash"] != esperado:
            problemas.append("CHECKPOINT_BLOCK_HASH_INVALID:" + bid)
        try:
            firma = _firma(fila.get("block_hash"), fila.get("kind"), fila.get("mode"))
        except ValueError:
            firma = ""
        if (not _hex64(fila.get("firma_hmac")) or not isinstance(fila["firma_hmac"], str)
                or not hmac.compare_digest(fila["firma_hmac"], firma)):
            problemas.append("CHECKPOINT_SIGNATURE_INVALID:" + bid)
        cobertura = sorted((_sin_id(x) for x in (_cob if _cob is not None else _cobertura_db(conn, bid))), key=_canon)
        if cobertura != sorted(cuerpo.get("cobertura", []), key=_canon):
            problemas.append("CHECKPOINT_BODY_COVERAGE_MISMATCH:" + bid)
        artefactos = sorted((_sin_id(x) for x in (_art if _art is not None else _artefactos_db(conn, bid))), key=_canon)
        if artefactos != sorted(cuerpo.get("artefactos", []), key=_canon):
            problemas.append("CHECKPOINT_BODY_ARTIFACT_MISMATCH:" + bid)
    return problemas


def _precargar_cp(conn):
    """Precarga unica para verificar() (F22-Q-V62 1.3): cobertura y artefactos
    agrupados por bloque, cuerpos parseados una vez (con su error), findings
    y rowids por scope. Mismos datos que las queries por-fila originales."""
    cob = {}
    for fila in conn.execute(
            "SELECT id,block_id,scope,key_from,key_to,sha256,n_items "
            "FROM checkpoint_coverage ORDER BY id"):
        d = dict(zip(("id", "block_id", "scope", "key_from", "key_to",
                      "sha256", "n_items"), fila))
        cob.setdefault(d["block_id"], []).append(d)
    art = {}
    for fila in conn.execute(
            "SELECT id,block_id,kind,source_path,snapshot_path,sha256,bytes,finding_id "
            "FROM checkpoint_artifacts ORDER BY id"):
        d = dict(zip(("id", "block_id", "kind", "source_path", "snapshot_path",
                      "sha256", "bytes", "finding_id"), fila))
        art.setdefault(d["block_id"], []).append(d)
    cuerpos = {}
    cuerpos_art = {}
    for bid, texto in conn.execute("SELECT block_id,cuerpo_json FROM checkpoint_blocks"):
        try:
            cuerpo = _cargar_cuerpo(texto)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            cuerpos[bid] = (None, str(exc))
        else:
            cuerpos[bid] = (cuerpo, None)
            cuerpos_art[bid] = cuerpo
    hay_findings = _existe(conn, "audit_findings")
    findings = ({r[0] for r in conn.execute("SELECT finding_id FROM audit_findings")}
                if hay_findings else set())
    rowids = {}
    for scope in SCOPES:
        if _existe(conn, scope):
            rowids[scope] = [int(r[0]) for r in conn.execute(
                f"SELECT rowid FROM {scope} ORDER BY rowid")]
    abiertas = ([int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions WHERE veredicto='EN_CURSO' ORDER BY rowid")]
        if _existe(conn, "audit_sessions") else [])
    sesiones_ids = ([int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions WHERE veredicto!='EN_CURSO' ORDER BY rowid")]
        if _existe(conn, "audit_sessions") else [])
    bloques_ids = ({r[0] for r in conn.execute("SELECT block_id FROM checkpoint_blocks")}
                   if _existe(conn, "checkpoint_blocks") else set())
    sesiones_todas = ([int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions ORDER BY rowid")]
        if _existe(conn, "audit_sessions") else [])
    return {"cob": cob, "art": art, "cuerpos": cuerpos, "cuerpos_art": cuerpos_art,
            "hay_findings": hay_findings, "findings": findings, "rowids": rowids,
            "abiertas": abiertas, "sesiones_ids": sesiones_ids,
            "sesiones_todas": sesiones_todas, "bloques_ids": bloques_ids}


def verificar_cadena(conn, _previo=None):
    """Problemas de seq/prev_hash/cuerpo/columnas/hash/firma, en orden de seq."""
    if not _existe(conn, "checkpoint_blocks"):
        return ["CHECKPOINT_SCHEMA_AUSENTE:checkpoint_blocks"]
    if _previo is None:
        _previo = _precargar_cp(conn)
    problemas = []
    cur = conn.execute("SELECT " + ",".join(COLUMNAS_BLOQUE) +
                       " FROM checkpoint_blocks ORDER BY seq,rowid")
    filas = [dict(zip(COLUMNAS_BLOQUE, fila)) for fila in cur.fetchall()]
    prev = CERO
    vistos_id, vistos_hash = set(), set()
    for esperado_seq, fila in enumerate(filas, 1):
        bid = str(fila.get("block_id", "?"))
        if bid in vistos_id:
            problemas.append("CHECKPOINT_CHAIN_BROKEN:" + bid + ":block_id_duplicado")
        if fila.get("block_hash") in vistos_hash:
            problemas.append("CHECKPOINT_CHAIN_BROKEN:" + bid + ":block_hash_duplicado")
        vistos_id.add(bid)
        vistos_hash.add(fila.get("block_hash"))
        if fila.get("seq") != esperado_seq:
            problemas.append(f"CHECKPOINT_CHAIN_BROKEN:{bid}:seq_{fila.get('seq')}_{esperado_seq}")
        if fila.get("prev_hash") != prev:
            problemas.append(f"CHECKPOINT_CHAIN_BROKEN:{bid}:prev_hash")
        problemas.extend(_validar_fila(
            conn, fila, _previo["cob"].get(bid, []), _previo["art"].get(bid, []),
            _previo["cuerpos"].get(bid, (None, "sin cuerpo precargado"))))
        prev = fila.get("block_hash")
    return problemas


def _sql_inmutable(tabla, op):
    return (f"CREATE TRIGGER trg_{tabla}_inmutable_{op} BEFORE {op} ON {tabla} "
            "FOR EACH ROW BEGIN\n"
            "  SELECT CASE WHEN 1 THEN RAISE(ABORT, "
            f"'CHECKPOINT_IMMUTABLE: {op} en {tabla} está sellado y no se reescribe') END;\n"
            "END")


def _sql_cierre_sesion():
    return (
        "CREATE TRIGGER trg_audit_sessions_inmutable_UPDATE BEFORE UPDATE ON audit_sessions "
        "FOR EACH ROW BEGIN\n"
        "  SELECT CASE WHEN\n"
        "    OLD.veredicto IS NOT 'EN_CURSO' OR OLD.ts_fin IS NOT NULL "
        "    OR OLD.gsh_al_cierre IS NOT NULL\n"
        "    OR NEW.veredicto NOT IN ('VERDE','ROJO','PAUSA')\n"
        "    OR NEW.ts_fin IS NULL OR NEW.ts_fin='' \n"
        "    OR NEW.gsh_al_cierre IS NULL OR length(NEW.gsh_al_cierre)!=64\n"
        "    OR NEW.gsh_al_cierre GLOB '*[^0-9a-f]*'\n"
        "    OR NEW.session_id IS NOT OLD.session_id\n"
        "    OR NEW.fase IS NOT OLD.fase OR NEW.rol_emisor IS NOT OLD.rol_emisor\n"
        "    OR NEW.agente_id IS NOT OLD.agente_id OR NEW.ts_inicio IS NOT OLD.ts_inicio\n"
        "    OR NEW.alcance IS NOT OLD.alcance\n"
        "  THEN RAISE(ABORT, 'CHECKPOINT_IMMUTABLE: audit_sessions solo admite "
        "EN_CURSO a VERDE/ROJO/PAUSA con ts_fin y gsh_al_cierre; cerrada no se reescribe') END;\n"
        "END")


def _sql_escritura_sesion(tabla):
    if tabla == "audit_findings":
        cond = ("NOT EXISTS (SELECT 1 FROM audit_sessions s WHERE "
                "s.session_id=NEW.session_id AND s.veredicto='EN_CURSO')")
    else:
        cond = ("NOT EXISTS (SELECT 1 FROM audit_findings f JOIN audit_sessions s "
                "ON s.session_id=f.session_id WHERE f.finding_id=NEW.finding_id "
                "AND s.veredicto='EN_CURSO')")
    return (f"CREATE TRIGGER trg_{tabla}_inmutable_INSERT BEFORE INSERT ON {tabla} "
            "FOR EACH ROW BEGIN\n"
            f"  SELECT CASE WHEN {cond} THEN RAISE(ABORT, "
            "'CHECKPOINT_IMMUTABLE: AUDIT_SESSION_CLOSED; no se escriben hallazgos "
            "ni razonamientos tras el cierre') END;\n"
            "END")


def disparadores_inmutables():
    """Inventario nominal exacto; NEW-01/manifiesto deben cotejarlo."""
    resultado = {}
    for tabla, op in INMUTABLES:
        if tabla == "audit_sessions" and op == "UPDATE":
            sql = _sql_cierre_sesion()
        elif tabla in ("audit_findings", "audit_reasoning") and op == "INSERT":
            sql = _sql_escritura_sesion(tabla)
        else:
            sql = _sql_inmutable(tabla, op)
        resultado[f"trg_{tabla}_inmutable_{op}"] = sql
    return resultado


def inventario_inmutable(conn):
    return {fila[0]: fila[1] for fila in conn.execute(
        "SELECT name,sql FROM sqlite_master WHERE type='trigger' ORDER BY name")
        if _TRIGGER_INMUTABLE.fullmatch(fila[0])}


def verificar_inventario_inmutable(conn):
    if not _esquema_completo(conn):
        return []
    esperado = disparadores_inmutables()
    presentes = inventario_inmutable(conn)
    problemas = []
    for nombre in sorted(set(esperado) - set(presentes)):
        problemas.append("CHECKPOINT_TRIGGER_INVENTORY_MISMATCH:missing:" + nombre)
    for nombre in sorted(set(presentes) - set(esperado)):
        problemas.append("CHECKPOINT_TRIGGER_INVENTORY_MISMATCH:extra:" + nombre)
    for nombre in sorted(set(esperado) & set(presentes)):
        if esperado[nombre] != presentes[nombre]:
            problemas.append("CHECKPOINT_TRIGGER_INVENTORY_MISMATCH:sql:" + nombre)
    return problemas


def hash_inventario_inmutable(conn):
    carga = "\x1e".join(f"{n}\x1f{s}" for n, s in sorted(inventario_inmutable(conn).items()))
    return hashlib.sha256(carga.encode("utf-8")).hexdigest()


def inventario_completo(conn):
    """Unión para el consumidor de NEW-01/manifiesto, sin ocultar triggers."""
    resultado = dict(C.inventario_guard(conn))
    resultado.update(inventario_inmutable(conn))
    return resultado


def _resolver_ruta(ruta, root):
    p = Path(ruta)
    return p if p.is_absolute() else Path(root) / p


def _raiz_artefactos():
    return Path(C.DB_PATH).resolve().parent.parent


def _problemas_archivo(artefacto, root):
    ruta = _resolver_ruta(artefacto.get("snapshot_path"), root)
    if not artefacto.get("snapshot_path") or not ruta.is_file():
        return ["EVIDENCE_SNAPSHOT_MISSING:" + str(artefacto.get("snapshot_path"))]
    try:
        digest = C.file_sha256(str(ruta))
        tamano = ruta.stat().st_size
    except OSError as exc:
        return ["EVIDENCE_SNAPSHOT_MISSING:" + str(ruta) + ":" + type(exc).__name__]
    if digest != artefacto.get("sha256") or tamano != artefacto.get("bytes"):
        return ["EVIDENCE_SNAPSHOT_HASH_MISMATCH:" + str(artefacto.get("snapshot_path"))]
    return []


def _adjuntar_snapshot_path(exc, snapshot_path):
    """Deja la ruta compensable en la excepción sin ocultar el fallo original."""
    try:
        exc.snapshot_path = os.fspath(snapshot_path)
    except (AttributeError, TypeError):
        pass


def _compensar_snapshot_parcial(exc, destino, snapshot_path):
    """Borra un snapshot creado; si no puede, adjunta su ruta a ``exc``."""
    try:
        destino.unlink()
    except FileNotFoundError:
        return
    except OSError:
        _adjuntar_snapshot_path(exc, snapshot_path)


def congelar_artefacto(source_path, snapshot_path, *, kind="evidence", finding_id=None):
    """Copia O_EXCL, fsync y doble hash antes de construir el bloque."""
    origen, destino = Path(source_path), Path(snapshot_path)
    if not origen.is_file():
        raise RuntimeError("EVIDENCE_SOURCE_MISSING:" + str(source_path))
    if origen.resolve() == destino.resolve():
        raise RuntimeError("CHECKPOINT_ARTIFACT_IMMUTABLE:snapshot_debe_ser_distinto")
    if not isinstance(kind, str) or not kind.strip():
        raise RuntimeError("CHECKPOINT_ARTIFACT_INVALIDO:kind")
    try:
        antes = C.file_sha256(str(origen))
        destino.parent.mkdir(parents=True, exist_ok=True)
        creado = False
        try:
            with origen.open("rb") as fuente, destino.open("xb") as salida:
                creado = True
                for bloque in iter(lambda: fuente.read(65536), b""):
                    salida.write(bloque)
                salida.flush()
                os.fsync(salida.fileno())
        except Exception as exc:
            if creado:
                _compensar_snapshot_parcial(exc, destino, snapshot_path)
            raise
        despues = C.file_sha256(str(origen))
        congelado = C.file_sha256(str(destino))
        if antes != despues:
            exc = RuntimeError("CHECKPOINT_ARTIFACT_SOURCE_CHANGED:" + str(source_path))
            _compensar_snapshot_parcial(exc, destino, snapshot_path)
            raise exc
        if congelado != antes:
            exc = RuntimeError("EVIDENCE_SNAPSHOT_HASH_MISMATCH:" + str(snapshot_path))
            _compensar_snapshot_parcial(exc, destino, snapshot_path)
            raise exc
        return {"kind": kind, "source_path": os.fspath(source_path),
                "snapshot_path": os.fspath(snapshot_path), "sha256": congelado,
                "bytes": destino.stat().st_size, "finding_id": finding_id}
    except FileExistsError as exc:
        raise RuntimeError("CHECKPOINT_ARTIFACT_IMMUTABLE:" + str(snapshot_path)) from exc


def append_block(conn, kind="journal", origin_tipo="motor", origin_id="0",
                 policy_ref=POLITICA, scopes=None, mode="hash", block_id=None,
                 force=False, artifacts=None, artifact_root=None):
    """Añade en SAVEPOINT; sin TX caller abre una propia y nunca comitea."""
    if not _esquema_completo(conn):
        raise RuntimeError("CHECKPOINT_SCHEMA_AUSENTE")
    if kind not in KINDS or mode not in MODES:
        raise RuntimeError("CHECKPOINT_KIND_INVALIDO")
    if kind == "evidence" and mode != "snapshot":
        raise RuntimeError("CHECKPOINT_EVIDENCE_MODE_INVALIDO")
    scopes = tuple(SCOPES if scopes is None else scopes)
    if len(set(scopes)) != len(scopes) or any(s not in SCOPES for s in scopes):
        raise RuntimeError("CHECKPOINT_SCOPE_INVALIDO")
    scopes = tuple(s for s in SCOPES if s in scopes)
    if not all(isinstance(x, str) and x.strip()
               for x in (origin_tipo, str(origin_id), policy_ref)):
        raise RuntimeError("CHECKPOINT_METADATA_INVALIDO")
    origin_id = str(origin_id)
    artefactos = _normalizar_artefactos(artifacts)
    if kind != "evidence" and artefactos:
        raise RuntimeError("CHECKPOINT_ARTIFACT_KIND_INVALIDO")

    existente = conn.execute(
        "SELECT " + ",".join(COLUMNAS_BLOQUE) +
        " FROM checkpoint_blocks WHERE block_id=?", (block_id,)).fetchone() if block_id else None
    if existente is not None:
        fila = dict(zip(COLUMNAS_BLOQUE, existente))
        problemas = _validar_fila(conn, fila)
        if problemas:
            raise RuntimeError("CHECKPOINT_IMMUTABLE:" + str(block_id) + ":" + ";".join(problemas))
        cuerpo = _cargar_cuerpo(fila["cuerpo_json"])
        if (fila["kind"], fila["mode"], fila["origen_tipo"], fila["origen_id"],
                fila["policy_ref"]) != (kind, mode, origin_tipo, origin_id, policy_ref):
            raise RuntimeError("CHECKPOINT_IMMUTABLE:" + str(block_id) + ":metadata")
        if {x["scope"] for x in cuerpo["cobertura"]} != set(scopes) and not (
                force and not cuerpo["cobertura"]):
            raise RuntimeError("CHECKPOINT_IMMUTABLE:" + str(block_id) + ":scopes")
        if cuerpo["artefactos"] != artefactos:
            raise RuntimeError("CHECKPOINT_IMMUTABLE:" + str(block_id) + ":artifacts")
        for c in cuerpo["cobertura"]:
            ids = _ids_rango(conn, c["scope"], c["key_from"], c["key_to"])
            if len(ids) != c["n_items"] or _hash_rango(
                    conn, c["scope"], c["key_from"], c["key_to"]) != c["sha256"]:
                raise RuntimeError("CHECKPOINT_IMMUTABLE:" + str(block_id) + ":coverage_mutada")
        root = Path(artifact_root) if artifact_root is not None else _raiz_artefactos()
        for a in cuerpo["artefactos"]:
            problemas_archivo = _problemas_archivo(a, root)
            if problemas_archivo:
                raise RuntimeError("CHECKPOINT_IMMUTABLE:" + str(block_id) + ":" +
                                   ";".join(problemas_archivo))
        return {"block_id": block_id, "seq": fila["seq"],
                "block_hash": fila["block_hash"], "firma_hmac": fila["firma_hmac"],
                "idempotente": True}

    problemas_cadena = verificar_cadena(conn)
    if problemas_cadena:
        raise RuntimeError("CHECKPOINT_CHAIN_BROKEN:" + ";".join(problemas_cadena))
    ultimo = conn.execute("SELECT seq,block_hash FROM checkpoint_blocks "
                          "ORDER BY seq DESC LIMIT 1").fetchone()
    seq = int(ultimo[0]) + 1 if ultimo else 1
    prev = ultimo[1] if ultimo else CERO
    bid = block_id or f"CP-{seq:08d}-{kind}"
    if conn.execute("SELECT 1 FROM checkpoint_blocks WHERE block_id=?", (bid,)).fetchone():
        raise RuntimeError("CHECKPOINT_IMMUTABLE:" + bid)

    tx_propia = not conn.in_transaction
    if tx_propia:
        conn.execute("BEGIN IMMEDIATE")
    conn.execute("SAVEPOINT cp_append")
    try:
        cobertura = _cobertura_nueva(conn, scopes, force)
        if not cobertura and not artefactos and not (force and block_id):
            conn.execute("RELEASE cp_append")
            if tx_propia:
                conn.execute("ROLLBACK")
            return None
        root = Path(artifact_root) if artifact_root is not None else _raiz_artefactos()
        for artefacto in artefactos:
            problemas = _problemas_archivo(artefacto, root)
            if problemas:
                raise RuntimeError(";".join(problemas))
        cuerpo = {"format": 1, "block_id": bid, "seq": seq, "kind": kind,
                  "mode": mode, "prev_hash": prev, "gsh": _gsh(conn),
                  "origin_tipo": origin_tipo, "origin_id": origin_id,
                  "policy_ref": policy_ref, "created_at": _ahora(),
                  "cobertura": cobertura, "artefactos": artefactos}
        block_hash = hashlib.sha256(_canon(cuerpo).encode("utf-8")).hexdigest()
        firma = _firma(block_hash, kind, mode)
        conn.execute(
            "INSERT INTO checkpoint_blocks "
            "(block_id,seq,kind,mode,prev_hash,cuerpo_json,block_hash,firma_hmac,gsh,"
            "origen_tipo,origen_id,policy_ref,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (bid, seq, kind, mode, prev, _canon(cuerpo), block_hash, firma,
             cuerpo["gsh"], origin_tipo, origin_id, policy_ref, cuerpo["created_at"]))
        for c in cobertura:
            conn.execute("INSERT INTO checkpoint_coverage "
                         "(block_id,scope,key_from,key_to,sha256,n_items) VALUES (?,?,?,?,?,?)",
                         (bid, c["scope"], c["key_from"], c["key_to"],
                          c["sha256"], c["n_items"]))
        for a in artefactos:
            conn.execute("INSERT INTO checkpoint_artifacts "
                         "(block_id,kind,source_path,snapshot_path,sha256,bytes,finding_id) "
                         "VALUES (?,?,?,?,?,?,?)",
                         (bid, a["kind"], a["source_path"], a["snapshot_path"],
                          a["sha256"], a["bytes"], a["finding_id"]))
        fila = dict(zip(COLUMNAS_BLOQUE, conn.execute(
            "SELECT " + ",".join(COLUMNAS_BLOQUE) +
            " FROM checkpoint_blocks WHERE block_id=?", (bid,)).fetchone()))
        problemas = _validar_fila(conn, fila)
        if problemas:
            raise RuntimeError("CHECKPOINT_IMMUTABLE:" + bid + ":" + ";".join(problemas))
        conn.execute("RELEASE cp_append")
        return {"block_id": bid, "seq": seq, "block_hash": block_hash,
                "firma_hmac": firma}
    except Exception:
        conn.execute("ROLLBACK TO cp_append")
        conn.execute("RELEASE cp_append")
        if tx_propia:
            conn.execute("ROLLBACK")
        raise


def evidence_checkpoint_append(conn, artifacts, *, origin_tipo="evidence",
                               origin_id="0", policy_ref=POLITICA, block_id=None,
                               artifact_root=None):
    """Operación evidence_checkpoint_append: snapshot ya congelado y firmado."""
    artefactos = _normalizar_artefactos(artifacts)
    if not artefactos:
        raise RuntimeError("EVIDENCE_SNAPSHOT_MISSING:lista_vacia")
    return append_block(conn, kind="evidence", mode="snapshot",
                        origin_tipo=origin_tipo, origin_id=origin_id,
                        policy_ref=policy_ref, scopes=(), block_id=block_id,
                        artifacts=artefactos, artifact_root=artifact_root)


def exigir_sesion_abierta(conn, session_id):
    if not _existe(conn, "audit_sessions"):
        raise RuntimeError("AUDIT_SESSION_SCHEMA_AUSENTE")
    fila = conn.execute("SELECT session_id,veredicto,ts_fin,gsh_al_cierre "
                        "FROM audit_sessions WHERE session_id=?", (session_id,)).fetchone()
    if fila is None:
        raise RuntimeError("AUDIT_SESSION_NOT_FOUND:" + str(session_id))
    if fila[1] != "EN_CURSO" or fila[2] is not None or fila[3] is not None:
        raise RuntimeError("CHECKPOINT_IMMUTABLE:AUDIT_SESSION_CLOSED:" + str(session_id))
    return fila


def cerrar_sesion_tx(conn, session_id, veredicto, *, timestamp=None, gsh=None,
                     policy_ref=POLITICA):
    """EN_CURSO→final + append atómico; el caller debe commitear después."""
    if veredicto not in ("VERDE", "ROJO", "PAUSA"):
        raise ValueError("veredicto inválido: " + str(veredicto))
    if not conn.in_transaction:
        raise RuntimeError("CHECKPOINT_TX_REQUIRED:cerrar_sesion_tx")
    exigir_sesion_abierta(conn, session_id)
    ts = timestamp or _ahora()
    hash_cierre = gsh or _gsh(conn)
    if not isinstance(ts, str) or not ts.strip() or not _hex64(hash_cierre):
        raise RuntimeError("AUDIT_SESSION_CLOSE_INVALIDO")
    conn.execute("SAVEPOINT cp_close")
    try:
        cur = conn.execute(
            "UPDATE audit_sessions SET ts_fin=?,veredicto=?,gsh_al_cierre=? "
            "WHERE session_id=? AND veredicto='EN_CURSO' AND ts_fin IS NULL "
            "AND gsh_al_cierre IS NULL", (ts, veredicto, hash_cierre, session_id))
        if cur.rowcount != 1:
            raise RuntimeError("CHECKPOINT_IMMUTABLE:AUDIT_SESSION_CLOSED:" + str(session_id))
        bloque = append_block(conn, kind="audit", origin_tipo="audit_sesion",
                              origin_id=session_id, policy_ref=policy_ref,
                              scopes=("audit_sessions", "audit_findings", "audit_reasoning"))
        if bloque is None:
            raise RuntimeError("CHECKPOINT_TAIL_UNSEALED:audit_sessions:" + str(session_id))
        conn.execute("RELEASE cp_close")
        return {"session_id": session_id, "veredicto": veredicto,
                "ts_fin": ts, "gsh_al_cierre": hash_cierre, "block": bloque}
    except Exception:
        conn.execute("ROLLBACK TO cp_close")
        conn.execute("RELEASE cp_close")
        raise


def _leer_legado(conn, metadata):
    """Carga la allowlist cerrada; path y mapping fallan cerrado si no son canónicos."""
    if metadata is None:
        metadata = os.environ.get(LEGACY_METADATA_ENV) or None
    if metadata is None:
        return {}, []
    try:
        if isinstance(metadata, (str, os.PathLike)):
            texto = Path(metadata).read_text(encoding="utf-8")
            dato = _cargar_cuerpo(texto)
            if texto != _canon(dato):
                raise ValueError("JSON_NO_CANONICO")
        elif isinstance(metadata, dict):
            dato = metadata
        else:
            raise ValueError("TIPO_METADATA_INVALIDO")
        if set(dato) != {"schema", "base", "control_sha256", "set_sha256", "resumen", "legado"}:
            raise ValueError("CLAVES_METADATA_INVALIDAS")
        if dato["schema"] != LEGACY_SCHEMA:
            raise ValueError("SCHEMA_METADATA_INVALIDO")
        base = dato["base"]
        if (not isinstance(base, dict) or set(base) != {"gsh", "changeset"}
                or not _hex64(base.get("gsh")) or not _entero(base.get("changeset"))
                or base["changeset"] < 1):
            raise ValueError("BASE_METADATA_INVALIDA")
        if not _hex64(dato.get("control_sha256")):
            raise ValueError("CONTROL_SHA256_INVALIDO")
        resumen = dato["resumen"]
        lista = dato["legado"]
        if not isinstance(resumen, dict) or set(resumen) != {"legado"}:
            raise ValueError("CONTADOR_LEGADO_INVALIDO")
        if not isinstance(lista, list) or resumen["legado"] != len(lista):
            raise ValueError("CONTADOR_LEGADO_INVALIDO")
        rids, sids = set(), set()
        anterior = 0
        for x in lista:
            if (not isinstance(x, dict) or set(x) != {"rid", "session_id"}
                    or not _entero(x.get("rid")) or x["rid"] <= anterior
                    or not isinstance(x.get("session_id"), str)
                    or not x["session_id"].strip()):
                raise ValueError("ENTRADA_LEGADO_INVALIDA")
            if x["rid"] in rids or x["session_id"] in sids:
                raise ValueError("LEGADO_DUPLICADO")
            rids.add(x["rid"])
            sids.add(x["session_id"])
            anterior = x["rid"]
        digest = hashlib.sha256(_canon(lista).encode("utf-8")).hexdigest()
        if digest != dato.get("set_sha256"):
            raise ValueError("CONJUNTO_LEGADO_SHA256_DISTINTO")
        def _meta(k):
            f = conn.execute("SELECT value FROM ssot_meta WHERE key=?", (k,)).fetchone()
            return f[0] if f else None
        anclas = (_meta("CHECKPOINT_LEGACY_CONTROL_SHA256"),
                  _meta("CHECKPOINT_LEGACY_SET_SHA256"),
                  _meta("CHECKPOINT_LEGACY_COUNT"))
        if anclas != (dato["control_sha256"], digest, str(len(lista))):
            if (dato["control_sha256"], digest, len(lista)) != _LEGACY_FALLBACK:
                raise ValueError("CONTROL_LEGADO_NO_AUTORIZADO")
        return {x["rid"]: x["session_id"] for x in lista}, []
    except (OSError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return {}, ["CHECKPOINT_LEGACY_METADATA_INVALIDO:" + str(exc)]


def _sesion_es_derivable(conn, ts_fin, alcance):
    if not _existe(conn, "changesets"):
        return False
    if isinstance(ts_fin, str) and ts_fin.strip() and conn.execute(
            "SELECT COUNT(*) FROM changesets WHERE estado='aplicado' AND ts=?",
            (ts_fin,)).fetchone()[0] == 1:
        return True
    ids = sorted({int(x) for x in re.findall(r"#(\d+)", str(alcance or ""))})
    return len(ids) == 1 and conn.execute(
        "SELECT 1 FROM changesets WHERE estado='aplicado' AND id=?", (ids[0],)).fetchone() is not None


def estado_sesiones(conn, legacy_metadata=None):
    """Reporte semántico: el legado se cuenta aparte y nunca como cierre normal."""
    legacy_metadata = _legado_para_check(conn, legacy_metadata)
    reporte = {"total": 0, "abiertas": 0, "cerradas_normales": 0,
               "legado": 0, "legado_esperado": 0,
               "cobertura_semantica": 0, "invalidas": 0, "problems": []}
    if not _existe(conn, "audit_sessions"):
        reporte["problems"].append("CHECKPOINT_SCOPE_AUSENTE:audit_sessions")
        return reporte
    permitidos, problemas = _leer_legado(conn, legacy_metadata)
    reporte["legado_esperado"] = len(permitidos)
    reporte["problems"].extend(problemas)
    hashes_cadena = None
    if _existe(conn, "changesets"):
        hashes_cadena = {r[0] for r in conn.execute(
            "SELECT state_hash_after FROM changesets WHERE estado='aplicado'")}
    encontrados = set()
    filas = conn.execute(
        "SELECT rowid,session_id,veredicto,ts_fin,gsh_al_cierre,alcance "
        "FROM audit_sessions ORDER BY rowid").fetchall()
    reporte["total"] = len(filas)
    for rid, sid, veredicto, ts_fin, gsh, alcance in filas:
        rid = int(rid)
        if permitidos.get(rid) == sid:
            encontrados.add(rid)
            if gsh is None and _sesion_es_derivable(conn, ts_fin, alcance):
                reporte["problems"].append(
                    "CHECKPOINT_LEGACY_METADATA_INVALIDO:DERIVABLE:rowid_" + str(rid))
        abierta = (veredicto == "EN_CURSO" and ts_fin is None and gsh is None)
        normal = (veredicto in ("VERDE", "ROJO", "PAUSA")
                  and isinstance(ts_fin, str) and bool(ts_fin.strip()) and _hex64(gsh)
                  and (hashes_cadena is None or gsh in hashes_cadena))
        explicita = (veredicto in ("VERDE", "ROJO", "PAUSA")
                     and isinstance(ts_fin, str) and bool(ts_fin.strip())
                     and gsh is None and permitidos.get(rid) == sid)
        if abierta:
            reporte["abiertas"] += 1
        elif normal:
            reporte["cerradas_normales"] += 1
        elif explicita:
            reporte["legado"] += 1
        else:
            reporte["invalidas"] += 1
            reporte["problems"].append("AUDIT_SESSION_STATE_INVALID:" + str(sid))
    for rid in sorted(set(permitidos) - encontrados):
        reporte["problems"].append(
            "CHECKPOINT_LEGACY_METADATA_INVALIDO:ORPHAN:rowid_" + str(rid))
    reporte["cobertura_semantica"] = reporte["cerradas_normales"]
    return reporte


def verificar_cobertura(conn, _previo=None):
    # F22-Q-V62 (1.3): preloads por scope (rowids una carga + bisect, maximo
    # izado, abiertas por bisect, block_ids en set). Los appends duplicados
    # de GAP se conservan: verificar() deduplica al final como siempre.
    if not _esquema_completo(conn):
        return ["CHECKPOINT_SCHEMA_AUSENTE"]
    if _previo is None:
        _previo = _precargar_cp(conn)
    problemas = []
    filas = sorted((fila for lst in _previo["cob"].values() for fila in lst),
                   key=lambda x: x["id"])
    for fila in filas:
        if not _cobertura_valida(_sin_id(fila)):
            problemas.append("CHECKPOINT_COVERAGE_BODY_INVALIDO:id_" + str(fila["id"]))
        if fila["block_id"] not in _previo["bloques_ids"]:
            problemas.append("CHECKPOINT_COVERAGE_ORPHAN:" + str(fila["block_id"]))
    for scope in SCOPES:
        entradas = sorted((x for x in filas if x["scope"] == scope),
                          key=lambda x: (x["key_from"], x["key_to"], x["id"]))
        prev_to = 0
        for x in entradas:
            if x["key_from"] <= prev_to:
                problemas.append(f"CHECKPOINT_COVERAGE_OVERLAP:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            prev_to = max(prev_to, x["key_to"])
        if scope not in _previo["rowids"]:
            problemas.append("CHECKPOINT_SCOPE_AUSENTE:" + scope)
            continue
        ids_todos = _previo["rowids"][scope]
        max_rowid = ids_todos[-1] if ids_todos else 0
        abiertas_lista = _previo["abiertas"] if scope == "audit_sessions" else []
        for x in entradas:
            lo = bisect.bisect_left(ids_todos, x["key_from"])
            hi = bisect.bisect_right(ids_todos, x["key_to"])
            ids = ids_todos[lo:hi]
            if len(ids) != x["n_items"]:
                problemas.append(f"CHECKPOINT_COVERAGE_GAP:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if max_rowid < x["key_to"]:
                problemas.append(f"CHECKPOINT_COVERAGE_TRUNCATED:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if ids != list(range(x["key_from"], x["key_to"] + 1)):
                problemas.append(f"CHECKPOINT_COVERAGE_GAP:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if _hash_rango(conn, scope, x["key_from"], x["key_to"]) != x["sha256"]:
                problemas.append(f"CHECKPOINT_COVERAGE_HASH_MISMATCH:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if scope == "audit_sessions":
                abiertas = (bisect.bisect_right(abiertas_lista, x["key_to"])
                            - bisect.bisect_left(abiertas_lista, x["key_from"]))
                if abiertas:
                    problemas.append(f"CHECKPOINT_SESSION_SEALED_OPEN:{scope}:"
                                     f"{x['key_from']}_{x['key_to']}")
        if scope in SCOPES_APPEND:
            intervalos = [(x["key_from"], x["key_to"]) for x in entradas]
            cubierto = max((x["key_to"] for x in entradas), default=0)
            for rowid in _no_cubiertos(ids_todos, intervalos):
                codigo = ("CHECKPOINT_TAIL_UNSEALED" if rowid > cubierto
                          else "CHECKPOINT_COVERAGE_GAP")
                problemas.append(f"{codigo}:{scope}:rowid_{rowid}")
        else:
            intervalos = [(x["key_from"], x["key_to"]) for x in entradas]
            for rowid in _no_cubiertos(_previo["sesiones_ids"], intervalos):
                problemas.append(f"CHECKPOINT_COVERAGE_GAP:audit_sessions:rowid_{rowid}")
    return problemas


def verificar_artefactos(conn, artifact_root=None, _previo=None):
    # F22-Q-V62 (1.3): cuerpos/findings precargados si vienen de verificar();
    # en solitario se precargan aqui una vez (antes: _existe + SELECT por
    # artefacto, y cuerpos re-parseados tambien en la cadena).
    if not _esquema_completo(conn):
        return ["CHECKPOINT_SCHEMA_AUSENTE"]
    problemas = []
    root = Path(artifact_root) if artifact_root is not None else _raiz_artefactos()
    if _previo is not None:
        cuerpos = _previo["cuerpos_art"]
        hay_findings = _previo["hay_findings"]
        findings_ids = _previo["findings"]
    else:
        cuerpos = {}
        for (bid, texto) in conn.execute("SELECT block_id,cuerpo_json FROM checkpoint_blocks"):
            try:
                cuerpos[bid] = _cargar_cuerpo(texto)
            except (TypeError, ValueError, json.JSONDecodeError):
                continue
        hay_findings = _existe(conn, "audit_findings")
        findings_ids = ({r[0] for r in conn.execute("SELECT finding_id FROM audit_findings")}
                        if hay_findings else set())
    actuales_por_bloque = {}
    cur = conn.execute("SELECT " + ",".join(COLUMNAS_ARTEFACTOS) +
                       " FROM checkpoint_artifacts ORDER BY id")
    for valores in cur.fetchall():
        fila = dict(zip(COLUMNAS_ARTEFACTOS, valores))
        bid = fila["block_id"]
        actuales_por_bloque.setdefault(bid, []).append(_sin_id(fila))
        if bid not in cuerpos:
            problemas.append("CHECKPOINT_ARTIFACT_ORPHAN:" + str(bid))
        if not _artefacto_valido(_sin_id(fila)):
            problemas.append("CHECKPOINT_ARTIFACT_BODY_INVALIDO:" + str(bid))
        problemas.extend(_problemas_archivo(_sin_id(fila), root))
        finding = fila.get("finding_id")
        if finding is not None and hay_findings:
            if finding not in findings_ids:
                problemas.append("EVIDENCE_FINDING_MISSING:" + str(finding))
    for bid, cuerpo in cuerpos.items():
        declarados = sorted(cuerpo.get("artefactos", []), key=_canon)
        actuales = sorted(actuales_por_bloque.get(bid, []), key=_canon)
        if declarados != actuales:
            problemas.append("CHECKPOINT_BODY_ARTIFACT_MISMATCH:" + str(bid))
        if cuerpo.get("kind") == "evidence" and not declarados:
            problemas.append("EVIDENCE_SNAPSHOT_MISSING:" + str(bid))
        if cuerpo.get("kind") != "evidence" and declarados:
            problemas.append("CHECKPOINT_ARTIFACT_KIND_INVALIDO:" + str(bid))
    return problemas


def verificar_sesiones(conn, legacy_metadata=None, _reporte=None):
    return (_reporte if _reporte is not None
            else estado_sesiones(conn, legacy_metadata))["problems"]


def _verificar_full(conn, artifact_root=None, legacy_metadata=None):
    """Problemas + reporte de sesiones calculado una sola vez (F22-Q-V62 1.3):
    verificar() y check() comparten precarga y estado_sesiones."""
    legacy_metadata = _legado_para_check(conn, legacy_metadata)
    if not _esquema_completo(conn):
        if _version(conn) < 15:
            return [], estado_sesiones(conn, legacy_metadata)
        return _problemas_esquema(conn), None
    previo = _precargar_cp(conn)
    problemas = []
    problemas.extend(_problemas_esquema(conn))
    problemas.extend(verificar_inventario_inmutable(conn))
    problemas.extend(verificar_cadena(conn, previo))
    reporte = estado_sesiones(conn, legacy_metadata)
    problemas.extend(verificar_sesiones(conn, legacy_metadata, _reporte=reporte))
    problemas.extend(verificar_cobertura(conn, previo))
    problemas.extend(verificar_artefactos(conn, artifact_root, previo))
    return list(dict.fromkeys(problemas)), reporte


def verificar(conn, artifact_root=None, legacy_metadata=None):
    """Lista completa de problemas; sin truncamiento que oculte veredictos."""
    return _verificar_full(conn, artifact_root, legacy_metadata)[0]


def check(cur, legacy_metadata=None):
    """Check CHECKPOINTS del validador; acepta cursor o conexión y metadata de legado."""
    conn = getattr(cur, "connection", cur)
    legacy_metadata = _legado_para_check(conn, legacy_metadata)
    if not _existe(conn, "checkpoint_blocks"):
        return True, "CHECKPOINTS: NO_APLICA"
    if (_existe(conn, "checkpoint_coverage")
            and conn.execute("SELECT COUNT(*) FROM checkpoint_coverage").fetchone()[0] == 0
            and _existe(conn, "checkpoint_artifacts")
            and conn.execute("SELECT COUNT(*) FROM checkpoint_artifacts").fetchone()[0] == 0):
        return True, "CHECKPOINTS: NO_APLICA"
    if not _esquema_completo(conn) and _version(conn) < 15:
        return True, "CHECKPOINTS: NO_APLICA"
    problemas, reporte = _verificar_full(conn, legacy_metadata=legacy_metadata)
    if problemas:
        return False, " · ".join(problemas)
    n_bloques = conn.execute("SELECT COUNT(*) FROM checkpoint_blocks").fetchone()[0]
    n_cobertura = conn.execute("SELECT COUNT(*) FROM checkpoint_coverage").fetchone()[0]
    n_artefactos = conn.execute("SELECT COUNT(*) FROM checkpoint_artifacts").fetchone()[0]
    n_triggers = len(disparadores_inmutables())
    return True, (f"CHECKPOINTS: {n_bloques} bloques, {n_cobertura} cobertura, "
                  f"{n_artefactos} artefactos, {n_triggers} triggers; "
                  f"legado={reporte['legado']}/{reporte['legado_esperado']}, "
                  f"cierres={reporte['cerradas_normales']}; cadena y firmas OK")


def heads(conn):
    if not _existe(conn, "checkpoint_blocks"):
        return {"head": None, "journal": None, "evidence": None}
    cabeza = conn.execute("SELECT seq,block_hash FROM checkpoint_blocks "
                          "ORDER BY seq DESC LIMIT 1").fetchone()
    diario = conn.execute("SELECT seq,block_hash FROM checkpoint_blocks "
                          "WHERE kind IN ('journal','audit') ORDER BY seq DESC LIMIT 1").fetchone()
    evidencia = conn.execute("SELECT seq,block_hash FROM checkpoint_blocks "
                             "WHERE kind='evidence' ORDER BY seq DESC LIMIT 1").fetchone()
    return {"head": {"seq": cabeza[0], "block_hash": cabeza[1]} if cabeza else None,
            "journal": {"seq": diario[0], "block_hash": diario[1]} if diario else None,
            "evidence": {"seq": evidencia[0], "block_hash": evidencia[1]} if evidencia else None}


# ── Adaptadores F2-INT ──

def append_genesis(conn, *, block_id=GENESIS_BLOCK_ID, policy_ref=POLITICA):
    """Génesis exacto usando el constructor canónico del CORE."""
    return append_block(conn, kind="journal", mode="hash", origin_tipo="migracion",
                        origin_id="v15", policy_ref=policy_ref, scopes=(), block_id=block_id,
                        force=True)


def read_legacy_metadata(conn):
    """Lee la metadata canónica de backfill; no deduce ni reescribe sesiones."""
    if not _existe(conn, "ssot_meta"):
        return None
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='CHECKPOINT_LEGACY_METADATA'").fetchone()
    if not fila:
        return None
    try:
        dato = _cargar_cuerpo(fila[0])
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA") from exc
    if fila[0] != _canon(dato) or not isinstance(dato, dict):
        raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA")
    return dato


def _metadata_legado_core(metadata):
    if metadata is None:
        return None
    if not isinstance(metadata, dict) or not isinstance(metadata.get("legado"), list):
        raise RuntimeError("SESSION_BACKFILL_METADATA_INVALIDA")
    lista = metadata["legado"]
    return {"schema": LEGACY_SCHEMA, "base": metadata.get("base"),
            "control_sha256": metadata.get("control_sha256"),
            "set_sha256": hashlib.sha256(_canon(lista).encode("utf-8")).hexdigest(),
            "resumen": {"legado": len(lista)}, "legado": lista}


def _legado_para_check(conn, legacy_metadata):
    if legacy_metadata is not None:
        return legacy_metadata
    try:
        return _metadata_legado_core(read_legacy_metadata(conn))
    except RuntimeError as exc:
        return {"schema": "INVALIDO", "base": {"gsh": "0" * 64, "changeset": 1},
                "control_sha256": "0" * 64, "resumen": {"legado": 0}, "legado": [],
                "error": str(exc)}


def _ruta_relativa_segura(ruta):
    if not isinstance(ruta, str) or not ruta or "\x00" in ruta or "\\" in ruta:
        raise RuntimeError("CHECKPOINT_PATH_INVALIDO")
    p = Path(ruta)
    if p.is_absolute() or re.match(r"^[A-Za-z]:", ruta) or any(
            parte in ("", ".", "..") for parte in ruta.split("/")):
        raise RuntimeError("CHECKPOINT_PATH_TRAVERSAL")
    return ruta


def _raiz_snapshots(conn):
    fila = conn.execute("SELECT value FROM ssot_meta WHERE key='CHECKPOINT_ARTIFACT_ROOT'").fetchone()
    return _ruta_relativa_segura(fila[0] if fila else ARTIFACT_ROOT_DEFAULT)


def resolve_evidence(conn, finding_id, *, source_path=None, root=None):
    """Resuelve finding_id+salida_hash y exige ruta regular dentro del workspace."""
    if not _existe(conn, "audit_findings"):
        raise RuntimeError("CHECKPOINT_SCHEMA_AUSENTE:audit_findings")
    fila = conn.execute("SELECT salida_hash,antes FROM audit_findings WHERE finding_id=?",
                        (finding_id,)).fetchone()
    if not fila:
        raise RuntimeError("EVIDENCE_FINDING_AUSENTE:" + str(finding_id))
    try:
        antes = _cargar_cuerpo(fila[1]) if fila[1] else {}
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError("EVIDENCE_FINDING_ANTES_INVALIDO:" + str(finding_id)) from exc
    log_ref = antes.get("log") if isinstance(antes, dict) else None
    if not log_ref:
        raise RuntimeError("EVIDENCE_LOG_REF_AUSENTE:" + str(finding_id))
    ruta = _ruta_relativa_segura(source_path or log_ref)
    if ruta != _ruta_relativa_segura(log_ref):
        raise RuntimeError("EVIDENCE_SOURCE_MISMATCH:" + str(finding_id))
    base = Path(root).resolve() if root is not None else _raiz_artefactos().resolve()
    archivo = (base / ruta).resolve()
    try:
        archivo.relative_to(base)
    except ValueError as exc:
        raise RuntimeError("CHECKPOINT_PATH_ESCAPE") from exc
    if not archivo.is_file():
        raise RuntimeError("EVIDENCE_SNAPSHOT_MISSING:" + ruta)
    sha = C.file_sha256(str(archivo))
    if sha != fila[0]:
        raise RuntimeError("EVIDENCE_SNAPSHOT_HASH_MISMATCH:" + str(finding_id))
    return {"finding_id": finding_id, "source_path": ruta, "sha256": sha,
            "bytes": archivo.stat().st_size}


def append_evidence(conn, finding_id, *, source_path=None, kind="audit_log",
                    policy_ref=POLITICA):
    """Congela O_EXCL y registra el artefacto; nunca comitea la TX."""
    if not conn.in_transaction:
        raise RuntimeError("CHECKPOINT_TX_REQUIRED:append_evidence")
    resuelto = resolve_evidence(conn, finding_id, source_path=source_path)
    workspace = _raiz_artefactos().resolve()
    rel_root = _raiz_snapshots(conn)
    rel_snapshot = rel_root + "/" + resuelto["sha256"] + ".bin"
    destino = (workspace / rel_snapshot).resolve()
    try:
        destino.relative_to(workspace)
    except ValueError as exc:
        raise RuntimeError("CHECKPOINT_SNAPSHOT_FUERA_RAIZ") from exc
    creado = False
    if destino.exists():
        if not destino.is_file() or C.file_sha256(str(destino)) != resuelto["sha256"] \
                or destino.stat().st_size != resuelto["bytes"]:
            raise RuntimeError("EVIDENCE_SNAPSHOT_HASH_MISMATCH:" + rel_snapshot)
    else:
        try:
            artefacto = congelar_artefacto(str(workspace / resuelto["source_path"]), str(destino),
                                           kind=kind, finding_id=finding_id)
        except Exception as exc:
            if getattr(exc, "snapshot_path", None) is not None:
                _adjuntar_snapshot_path(exc, rel_snapshot)
            raise
        artefacto["source_path"] = resuelto["source_path"]
        artefacto["snapshot_path"] = rel_snapshot
        creado = True
    if creado:
        try:
            bloque = evidence_checkpoint_append(conn, [artefacto], origin_tipo="evidence",
                                                origin_id=finding_id, policy_ref=policy_ref,
                                                artifact_root=str(workspace))
        except Exception as exc:
            _compensar_snapshot_parcial(exc, destino, rel_snapshot)
            raise
    else:
        artefacto = {"kind": kind, "source_path": resuelto["source_path"],
                     "snapshot_path": rel_snapshot, "sha256": resuelto["sha256"],
                     "bytes": resuelto["bytes"], "finding_id": finding_id}
        bloque = evidence_checkpoint_append(conn, [artefacto], origin_tipo="evidence",
                                            origin_id=finding_id, policy_ref=policy_ref,
                                            artifact_root=str(workspace))
    return {"block_id": bloque["block_id"], "block_hash": bloque["block_hash"],
            "snapshot_created": creado, "snapshot_path": rel_snapshot,
            "finding_id": finding_id, "source_path": resuelto["source_path"],
            "sha256": resuelto["sha256"], "bytes": resuelto["bytes"]}


def discard_evidence_snapshot(conn, snapshot_path):
    """Compensa un snapshot no cometido, sólo bajo la raíz firmada."""
    rel = _ruta_relativa_segura(snapshot_path)
    if not rel.startswith(_raiz_snapshots(conn) + "/"):
        raise RuntimeError("CHECKPOINT_SNAPSHOT_FUERA_RAIZ:" + rel)
    destino = (_raiz_artefactos() / rel).resolve()
    try:
        destino.relative_to(_raiz_artefactos().resolve())
    except ValueError as exc:
        raise RuntimeError("CHECKPOINT_PATH_ESCAPE") from exc
    try:
        destino.unlink()
        return True
    except FileNotFoundError:
        return False


def artifact_root_anchor(conn):
    """Ancla exacta de la raíz de snapshots firmada."""
    rel_root = _raiz_snapshots(conn)
    raiz = (_raiz_artefactos() / rel_root).resolve()
    archivos = {}
    if raiz.is_dir():
        for p in sorted(raiz.rglob("*")):
            if p.is_file():
                archivos[p.relative_to(raiz).as_posix()] = C.file_sha256(str(p))
    return {"root": rel_root, "archivos": archivos,
            "sha256": hashlib.sha256(_canon(archivos).encode("utf-8")).hexdigest(),
            "n_archivos": len(archivos)}

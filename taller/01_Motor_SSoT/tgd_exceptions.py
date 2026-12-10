#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (diario gobernado, fuera del GSH).
"""Registro tipado, firmado y caduco de excepciones/techos."""
import datetime
import json

import tgd_common as C

DDL = """
CREATE TABLE IF NOT EXISTS exception_registry (
  id TEXT PRIMARY KEY,
  tipo TEXT NOT NULL,
  metrica TEXT,
  alcance TEXT NOT NULL,
  motivo TEXT NOT NULL,
  riesgo TEXT NOT NULL,
  controles TEXT NOT NULL,
  dueno TEXT NOT NULL,
  revisor TEXT NOT NULL,
  evidencia TEXT NOT NULL,
  creada TEXT NOT NULL,
  expira TEXT NOT NULL,
  estado TEXT NOT NULL,
  supersedes TEXT,
  firma TEXT NOT NULL
);
"""


def _canonico(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def firmar(d):
    return C.firmar_manifiesto(_canonico(d))


def verificar_firma(d):
    return bool(d.get("firma")) and C.verificar_firma_manifiesto(
        _canonico({k: v for k, v in d.items() if k != "firma"}), d["firma"])


def preparar_schema(conn):
    conn.execute(DDL)
    C.crear_guard_triggers(conn)


def upsert(cur, d):
    """Inserta una excepción nueva; mismo id solo acepta bytes idénticos."""
    firma = firmar(d)
    fila = cur.execute("SELECT * FROM exception_registry WHERE id=?", (d["id"],)).fetchone()
    if fila:
        actual = dict(zip([c[0] for c in cur.description], fila))
        if actual == {**d, "firma": firma}:
            return
        raise RuntimeError("EXCEPCION_INMUTABLE: crear id nuevo con supersedes")
    cur.execute(
        "INSERT INTO exception_registry (id,tipo,metrica,alcance,motivo,riesgo,controles,"
        "dueno,revisor,evidencia,creada,expira,estado,supersedes,firma) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (d["id"], d["tipo"], d.get("metrica"), d["alcance"], d["motivo"], d["riesgo"],
         d["controles"], d["dueno"], d["revisor"], d["evidencia"], d["creada"],
         d["expira"], d.get("estado", "activa"), d.get("supersedes"), firma))


def sincronizar_desde_debts(cur):
    """Migra una vez los techos históricos; no reescribe ni borra deudas."""
    hoy = datetime.date.today().isoformat()
    filas_debts = cur.execute(
        "SELECT id,plazo,motivo FROM debts WHERE categoria='techo_declarado' "
        "AND estado='cerrada' ORDER BY id").fetchall()
    for did, plazo, motivo in filas_debts:
        try:
            d = json.loads(motivo or "{}")
        except ValueError:
            d = {}
        if not isinstance(d, dict):
            continue
        evidencia = did
        alcance = ",".join(d.get("findings", [])) or d.get("metrica") or did
        if cur.execute("SELECT 1 FROM exception_registry WHERE id=?", ("EXC-" + did,)).fetchone():
            continue  # ya migrada: es inmutable; una actualizaci?n exige versi?n nueva
        fila = {"id": "EXC-" + did, "tipo": "techo_historico",
                "metrica": d.get("metrica"), "alcance": alcance,
                "motivo": d.get("razon") or did,
                "riesgo": "métrica afectada sin evidencia externa recuperable",
                "controles": "no reescritura; revalidar al vencer; no cuenta como EJECUTADO",
                "dueno": "Propietario", "revisor": "auditor@f22qv16",
                "evidencia": evidencia, "creada": hoy, "expira": str(plazo),
                "estado": "activa", "supersedes": None}
        upsert(cur, fila)


def _fecha_iso(valor):
    try:
        datetime.date.fromisoformat(str(valor))
        return True
    except (TypeError, ValueError):
        return False


def vigente(d, hoy=None):
    """Excepci?n activa, con fecha ISO v?lida, firma v?lida y no vencida."""
    hoy = hoy or datetime.date.today()
    if isinstance(hoy, str):
        hoy = datetime.date.fromisoformat(hoy)
    cuerpo = {k: v for k, v in d.items() if k not in ("firma_valida", "vigente")}
    return (d.get("estado") == "activa" and _fecha_iso(d.get("expira"))
            and datetime.date.fromisoformat(str(d["expira"])) >= hoy
            and verificar_firma(cuerpo))


def listar(cur):
    """S?lo excepciones activas; el historial permanece en la tabla."""
    filas = []
    for r in cur.execute("SELECT * FROM exception_registry WHERE estado='activa' ORDER BY id"):
        d = dict(zip([c[0] for c in cur.description], r))
        d["firma_valida"] = verificar_firma(d)
        d["vigente"] = vigente(d)
        filas.append(d)
    return filas


def verificar_ancla(conn, firm_diarios):
    """Coteja exception_registry contra el hash firmado del manifiesto."""
    fe = (firm_diarios or {}).get("exception_registry", {})
    sha = C.hash_tabla(conn, "exception_registry", "id") if C.tabla_existe(conn, "exception_registry") else None
    if fe.get("sha256") is None:
        return ["EXCEPCION-SIN-ANCLA: exception_registry existe pero el manifiesto no lo ancla"] if sha is not None else []
    if sha is None:
        return ["EXCEPCION_ANCLA_ROTA: el manifiesto firma exception_registry pero la tabla no existe"]
    if fe.get("sha256") != sha:
        return ["EXCEPCION_ANCLA_ROTA: exception_registry ? firmado ? un techo se reescribi? o venci? sin re-publicar (NEW-02)"]
    return []


def validar_techos(cur):
    """Cada TECHO_DECLARADO exige una excepci?n activa, vigente y ?nica.

    La centinela es prerequisito de enforcement, no un interruptor legacy: si
    falta o no está activa, el check es ROJO aunque hoy no haya techos. Asi
    borrarla no puede desactivar silenciosamente la validacion.
    """
    marcador = cur.execute("SELECT * FROM exception_registry WHERE alcance='__TECHO_ENFORCEMENT__' AND estado='activa' ORDER BY id DESC LIMIT 1").fetchone()
    if marcador is None:
        return ["EXC-TECHO-ENFORCEMENT: CENTINELA_AUSENTE (fail-closed)"]
    centinela = dict(zip([c[0] for c in cur.description], marcador))
    if centinela.get("estado") != "activa":
        return ["EXC-TECHO-ENFORCEMENT: CENTINELA_INACTIVA (fail-closed)"]
    problemas = []
    excepciones = listar(cur)
    for (codigo,) in cur.execute(
            "SELECT code FROM criteria WHERE contraejemplo_estado='TECHO_DECLARADO' "
            "AND superseded_by IS NULL ORDER BY code"):
        coinciden = [e for e in excepciones if e.get("alcance") == codigo]
        if not coinciden:
            problemas.append(f"{codigo}: EXCEPCION_AUSENTE")
        elif len(coinciden) > 1:
            problemas.append(f"{codigo}: EXCEPCION_DUPLICADA")
        elif not coinciden[0].get("firma_valida"):
            problemas.append(f"{codigo}: EXCEPCION_FIRMA_INVALIDA")
        elif not coinciden[0].get("vigente"):
            problemas.append(f"{codigo}: EXCEPCION_VENCIDA_O_FECHA_INVALIDA")
    return problemas


def cerrar(cur, r):
    """Cierra una excepción de techo cuando su criterio ya es EJECUTADO.

    No borra la fila: la marca 'retired' la saca de listar/vigente y conserva
    la historia. Sin reemplazo: el techo dejó de existir, no se sustituye por
    otro. Fail-closed: si el criterio sigue TECHO_DECLARADO, aborta — cerrar
    una excepción viva sería amnistía."""
    cols = [c[1] for c in cur.execute("PRAGMA table_info(exception_registry)")]
    vieja = cur.execute("SELECT * FROM exception_registry WHERE id=?", (r["id"],)).fetchone()
    if vieja is None:
        raise RuntimeError("EXCEPCION_INEXISTENTE:" + str(r["id"]))
    d = dict(zip(cols, vieja))
    if d.get("estado") != "activa":
        raise RuntimeError("EXCEPCION_NO_ACTIVA:" + str(r["id"]))
    if not verificar_firma(d):
        raise RuntimeError("EXCEPCION_FIRMA_INVALIDA:" + str(r["id"]))
    code = d.get("alcance")
    fila = cur.execute("SELECT contraejemplo_estado, superseded_by FROM criteria WHERE code=?",
                       (code,)).fetchone()
    if fila is None:
        raise RuntimeError("EXCEPCION_CRITERIO_AUSENTE:" + str(code))
    if fila[0] != "EJECUTADO" and not fila[1]:
        raise RuntimeError("EXCEPCION_TECHO_VIVO:" + str(code))
    cur.execute("UPDATE exception_registry SET estado='retired' WHERE id=?", (d["id"],))


def retirar(cur, r):
    """Retira una excepcion sustituida: la marca 'superseded' SOLO si existe
    una sustituta activa, vigente, con revisor distinto y supersedes reciproco.
    Mantiene la inmutabilidad del contenido (no reescribe motivo ni expira)."""
    cols = [r[1] for r in cur.execute("PRAGMA table_info(exception_registry)")]
    vieja = cur.execute("SELECT * FROM exception_registry WHERE id=?", (r["id"],)).fetchone()
    if vieja is None:
        raise RuntimeError("EXCEPCION_INEXISTENTE:" + str(r["id"]))
    d = dict(zip(cols, vieja))
    if d.get("estado") != "activa":
        raise RuntimeError("EXCEPCION_NO_ACTIVA:" + str(r["id"]))
    nueva = cur.execute("SELECT * FROM exception_registry WHERE id=?", (r["reemplazo"],)).fetchone()
    if nueva is None:
        raise RuntimeError("EXCEPCION_REEMPLAZO_AUSENTE:" + str(r["reemplazo"]))
    nd = dict(zip(cols, nueva))
    if nd.get("estado") != "activa":
        raise RuntimeError("EXCEPCION_REEMPLAZO_NO_ACTIVA:" + str(r["reemplazo"]))
    if nd.get("supersedes") != d.get("id"):
        raise RuntimeError("EXCEPCION_SUPERSEDES_NO_RECIPROCO:" + str(r["reemplazo"]))
    if nd.get("revisor") == d.get("revisor"):
        raise RuntimeError("EXCEPCION_REVISOR_NO_DISTINTO:" + str(r["reemplazo"]))
    cur.execute("UPDATE exception_registry SET estado='superseded' WHERE id=?",
                (r["id"],))


CHECKPOINT_SNAPSHOT_ROLLBACK = "_checkpoint_snapshot_rollback"

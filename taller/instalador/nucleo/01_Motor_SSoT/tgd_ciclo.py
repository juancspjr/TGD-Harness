#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (lectura);
# filesystem -> estado/CONTEXTO_CICLO_<n>.json y registro/VERIFICACIONES.jsonl.
"""tgd_ciclo.py — patrón de ciclo de 7 fases (F0..F6) y CONTEXTO persistido.

C0 del modo autónomo: el contexto del ciclo NO vive en la memoria del agente,
vive en el artefacto. `--derivar` lee el SSoT (sin escribir); `--abrir N`
escribe estado/CONTEXTO_CICLO_N.json con las cifras derivadas y la tanda;
`--cerrar N` lo sella con el pago y el estado final. Fail-closed: abrir dos
veces el mismo ciclo aborta con CICLO_YA_ABIERTO; cerrar uno inexistente
aborta con CICLO_NO_ABIERTO.

Autoriza: ADR-125 (patrón de ciclo y contexto persistido).
"""
import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import tgd_common as C
import tgd_ciclo_runner as R

RAIZ = Path(os.environ.get("TGD_WORKSPACE_RAIZ") or Path(__file__).resolve().parents[2])
# Fases que el RUNNER ejecuta con función propia. F1 se añade en #667; F0/F6
# ya existían (abrir/derivar y cerrar). F2-F5 siguen en el paso externo y NO
# se cuentan: el índice de autonomía se deriva de este marker + sus funciones.
FASES_RUNNER = ("F0", "F1", "F2", "F3", "F4", "F5", "F6")


def _estado_dir(ruta=None):
    return Path(ruta) if ruta else RAIZ / "estado"


def _huella_cierres(estado_dir):
    """Snapshot en memoria de los CIERRE_*.json: la historia no se reescribe."""
    return {p.name: p.read_bytes() for p in Path(estado_dir).glob("CIERRE_*.json")}


def _verificar_cierres(estado_dir, antes, permitir_cierre_nuevo=True):
    """Guard de inmutabilidad del cierre (deuda HISTORIA-CIERRE-655).

    Un cierre existente que cambió se RESTAURA byte a byte (la historia no se
    pierde) y el ciclo falla. En el tren, el paso sólo puede preparar el cierre:
    el definitivo lo escribe el runner tras validate×2 y gate doble.
    """
    estado_dir = Path(estado_dir)
    problemas, restaurados = [], []
    for nombre, bytes0 in antes.items():
        p = estado_dir / nombre
        if not p.is_file() or p.read_bytes() != bytes0:
            if p.is_file():
                p.write_bytes(bytes0)
                restaurados.append(nombre)
            problemas.append(f"{nombre}: reescrito (restaurado)" if p.is_file()
                             else f"{nombre}: desaparecido")
    for p in estado_dir.glob("CIERRE_*.json"):
        if p.name in antes:
            continue
        if not permitir_cierre_nuevo:
            problemas.append(f"{p.name}: CIERRE_PREMATURO")
            continue
        nombre = p.name
        if not (nombre.startswith("CIERRE_") and nombre.endswith(".json")):
            problemas.append(f"{nombre}: nombre no derivado del changeset")
            continue
        n = nombre[len("CIERRE_"):-len(".json")]
        if not n.isdigit():
            problemas.append(f"{nombre}: nombre no derivado del changeset")
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            problemas.append(f"{nombre}: JSON ilegible")
            continue
        if str(d.get("changeset")) != n:
            problemas.append(f"{nombre}: changeset {d.get('changeset')} != {n}")
    return not problemas, problemas, restaurados


def ejecutar_paso_seguro(paso, ciclo, estado_dir, env, permitir_cierre_nuevo=True,
                         timeout=7200, max_salida=0):
    """Ejecuta el paso externo y restaura cualquier cierre previo alterado."""
    antes = _huella_cierres(estado_dir)
    r = subprocess.run([sys.executable, "-B", str(paso)], cwd=str(RAIZ), env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    ok, problemas, restaurados = _verificar_cierres(
        estado_dir, antes, permitir_cierre_nuevo=permitir_cierre_nuevo)
    return r, ok, problemas, restaurados


def derivar():
    """F0 · cifras del SSoT (read-only). Cada una con su consulta."""
    conn = C.connect(readonly=True)
    try:
        gsh = conn.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        cs = conn.execute("SELECT MAX(id) FROM changesets WHERE estado='aplicado'").fetchone()[0]
        crit = dict(conn.execute(
            "SELECT contraejemplo_estado, COUNT(*) FROM criteria WHERE superseded_by IS NULL GROUP BY 1").fetchall())
        caps = conn.execute("SELECT COUNT(*), SUM(estado='COMPLETA') FROM capabilities").fetchone()
        debt = conn.execute("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'").fetchone()[0]
        contr = conn.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        cse = dict(conn.execute("SELECT estado, COUNT(*) FROM changesets GROUP BY 1").fetchall())
    finally:
        C.cerrar_lector(conn)
    reg = 0
    p = RAIZ / "registro" / "VERIFICACIONES.jsonl"
    if p.is_file():
        reg = len([l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()])
    return {
        "gsh": gsh, "changeset": cs,
        "criterios": {"total": sum(crit.values()), "ejecutado": crit.get("EJECUTADO", 0),
                      "clases": crit},
        "capacidades": {"total": caps[0], "completas": caps[1]},
        "deudas": debt, "contratos": contr, "registro": reg,
        "changesets": {"aplicados": cse.get("aplicado", 0), "abortados": cse.get("abortado", 0)},
    }


def _validate_json():
    """#104: el runner mide con el validador canónico, no con el exit del paso."""
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                        "--json", "--sin-diario"], cwd=str(RAIZ / "taller"),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads((r.stdout or "").strip().splitlines()[-1])
    except Exception:
        return {"veredicto": "NO_VERIFICADO", "rojos": []}


def diagnosticar_f1():
    """F1 · diagnóstico read-only: deriva el faro y nombra el cuello ANTES
    del paso. El runner ejecuta la fase; no la delega al chat."""
    import tgd_faro as FARO
    f = FARO.derivar()
    return {"compuesto": f["compuesto"], "cuello": f["cuello"],
            "gsh": f["gsh"], "indices": f["indices"]}


def planificar_f2():
    """F2 ? plan por CONSULTA: capacidades con criterios faltantes; los
    denominadores se derivan de COUNT(criteria) y COUNT(capabilities). No decide
    la estrategia: la publica para que el paso elija con rendimiento marginal."""
    import tgd_capability_registry as REG
    import tgd_common as C
    conn = C.connect(readonly=True)
    try:
        tot_global = conn.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL").fetchone()[0] or 1
        caps_global = conn.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0] or 1
        cands = []
        for cid, nombre in conn.execute("SELECT id, nombre FROM capabilities ORDER BY id"):
            tot = conn.execute("SELECT COUNT(*) FROM capability_criteria cc JOIN criteria cr "
                               "ON cr.code=cc.criterion_code WHERE cc.capability_id=? "
                               "AND cr.superseded_by IS NULL",
                               (cid,)).fetchone()[0]
            if not tot:
                continue
            faltan = conn.execute(
                "SELECT COUNT(*) FROM capability_criteria cc JOIN criteria cr "
                "ON cr.code=cc.criterion_code WHERE cc.capability_id=? AND NOT "
                + REG.COBERTURA, (cid,)).fetchone()[0]
            if faltan:
                cands.append({"capacidad": cid, "nombre": nombre, "faltan": faltan,
                              "delta_leyes": round(faltan / tot_global, 4),
                              "delta_caps": round(1 / caps_global, 4)})
        # #104: criterios no ejecutados SIN enlace a capacidad (32 medidos)
        sin = conn.execute(
            "SELECT COUNT(*) FROM criteria c WHERE c.superseded_by IS NULL AND c.contraejemplo_estado "
            "NOT IN ('EJECUTADO','TECHO_DECLARADO') AND NOT EXISTS ("
            "SELECT 1 FROM capability_criteria cc WHERE cc.criterion_code=c.code)"
        ).fetchone()[0]
        if sin:
            cands.append({"capacidad": "SIN_ENLACE",
                          "nombre": "criterios no ejecutados sin capacidad",
                          "faltan": sin, "delta_leyes": round(sin / tot_global, 4),
                          "delta_caps": 0, "prioridad": "ROJO"})
        cands.sort(key=lambda x: (0 if x.get("prioridad") == "ROJO" else 1,
                                  -x["delta_leyes"], x["capacidad"]))
        v = _validate_json()
        rojos = sorted({r.get("code") for r in v.get("rojos", []) if r.get("code")})
        deudas = conn.execute(
            "SELECT COUNT(*) FROM debts WHERE estado!='cerrada' AND plazo IS NOT NULL "
            "AND plazo<date('now')").fetchone()[0]
        reservadas = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE estado='pendiente' AND "
            "COALESCE(reservada_a,'')!=''").fetchone()[0]
        pend = conn.execute(
            "SELECT COUNT(*) FROM pattern_proposals WHERE estado='pendiente'").fetchone()[0]
        return {"n": len(cands), "candidatos": cands[:8], "rojos": rojos,
                "deudas_vencidas": deudas, "reservadas": reservadas,
                "patrones_pendientes": pend}
    finally:
        C.cerrar_lector(conn)


def atacar_f3(unidad=None):
    """F3: dos copias WAL-safe y proof contractual positiva/negativa/ausencia.

    La negativa ya fue ejecutada por el planificador y se verifica por SHA;
    no se muta una tabla gobernada con SQL crudo para fabricar un guard.
    """
    import sqlite3
    base = RAIZ / "taller" / "02_Base_Datos" / "tgd_core.db"

    def estado_db(db):
        c = sqlite3.connect("file:" + db.as_posix() + "?mode=ro", uri=True)
        try:
            return (c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
                              ).fetchone()[0],
                    c.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0])
        finally:
            c.close()

    antes, cs = estado_db(base)
    base_destino = RAIZ / "sandbox" / f"SB{cs}-F3"
    destino = base_destino
    intento = 1
    while destino.exists():
        intento += 1
        destino = base_destino.with_name(base_destino.name + f"-{intento}")
    src = sqlite3.connect("file:" + base.as_posix() + "?mode=ro", uri=True)
    copias = []
    for nombre in ("A", "B"):
        d = destino / nombre
        d.mkdir(parents=True, exist_ok=True)
        dst = sqlite3.connect(str(d / "tgd_core.db"))
        src.backup(dst)
        dst.close()
        copias.append(d / "tgd_core.db")
    src.close()
    ea, eb = estado_db(copias[0]), estado_db(copias[1])
    unidad_id = spec_sha = None
    proof, code = {}, ""
    if unidad:
        unidad_id = unidad.get("id")
        spec_sha = R.spec_sha_unidad(unidad, RAIZ, antes)
        try:
            proof = R.validar_prueba(unidad, RAIZ, antes, spec_sha)
            R.derivar_lado_registro(unidad)
        except R.RunnerError as exc:
            proof, code = {}, exc.code
    return {"copias": 2, "A_igual_B": ea == eb and ea[0] == antes,
            "negativa": bool(proof.get("negativa")), "ausencia": bool(proof.get("ausencia")),
            "rollback": bool(proof.get("rollback")), "code": code,
            "vivo_intacto": estado_db(base) == (antes, cs), "unidad_id": unidad_id,
            "spec_sha256": spec_sha, "proof": proof, "proof_ok": bool(proof),
            "ruta": R.relativa(destino, RAIZ)}


def aplicar_f4(spec_path=None, parche_dir=None):
    """F4: aplica A/B/C y hace rollback real de C ya aplicada.

    La instantánea prístina se toma con sqlite3.backup (WAL-safe). Tras el
    amend de C se restaura esa instantánea y se cotejan GSH y MAX(changesets).
    """
    import shutil
    import sqlite3
    import subprocess
    raiz = RAIZ
    base = raiz / "taller" / "02_Base_Datos" / "tgd_core.db"

    def estado_db(db):
        conn = sqlite3.connect("file:" + db.as_posix() + "?mode=ro", uri=True)
        try:
            fila = conn.execute("SELECT id, state_hash_after FROM changesets "
                                "ORDER BY id DESC LIMIT 1").fetchone()
            return (conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
                                 ).fetchone()[0], fila[0], fila[1])
        finally:
            conn.close()

    antes, cs, hash_antes = estado_db(base)
    base_d = raiz / "sandbox" / f"SB{cs}-F4"
    d = base_d
    intento = 1
    while d.exists():
        intento += 1
        d = base_d.with_name(base_d.name + f"-{intento}")
    src = sqlite3.connect("file:" + base.as_posix() + "?mode=ro", uri=True)
    copias = {}
    for nombre in ("A", "B", "C"):
        dest = d / nombre / "02_Base_Datos" / "tgd_core.db"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dst = sqlite3.connect(str(dest))
        src.backup(dst)
        dst.close()
        copias[nombre] = dest
    src.close()
    snapshot = d / "C_pristine.db"
    shutil.copy2(copias["C"], snapshot)
    registro = raiz / "registro" / "VERIFICACIONES.jsonl"
    verif_paso = 0
    if registro.is_file():
        for linea in registro.read_text(encoding="utf-8", errors="replace").splitlines():
            if linea.strip().startswith("{"):
                try:
                    verif_paso = max(verif_paso, int(json.loads(linea).get("paso", 0)))
                except (ValueError, TypeError):
                    pass
    if spec_path:
        spec, _spec_sha, _sp = R.spec_canonica(spec_path, raiz, antes)
        _spec_path = R.relativa(_sp, raiz)
    else:
        spec = {"spec_version": "1.0", "expect_hash": antes,
                "motivo": "F4: aplicacion por la puerta sobre copia pristina",
                "operations": [{"op": "meta_set", "key": "F4_PRUEBA", "value": str(cs)}],
                "impacto": {"nodos": [], "no_visibles": [], "nodos_transitivos": []},
                "contract_sync": False, "verif_paso": verif_paso + 1}
        _spec_sha = R.sha_bytes(R.canon(spec).encode("utf-8"))
        _spec_path = None
    sp = d / "spec_f4.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    # En el layout F4 (d/A/01_Motor_SSoT), tgd_verif_reg resuelve
    # registro/ en d, padre común de A/B/C.
    src_reg = raiz / "registro"
    if src_reg.is_dir():
        shutil.copytree(src_reg, d / "registro",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    pasos = {}
    for nombre in ("A", "B", "C"):
        taller_copia = d / nombre
        (taller_copia / "01_Motor_SSoT").mkdir(parents=True, exist_ok=True)
        modulo = Path(__file__).resolve().parent
        for srcf in modulo.glob("*.py"):
            shutil.copy2(srcf, taller_copia / "01_Motor_SSoT" / srcf.name)
        if parche_dir:
            for srcf in Path(parche_dir).glob("tgd_*.py"):
                shutil.copy2(srcf, taller_copia / "01_Motor_SSoT" / srcf.name)
        src_ev = raiz / "taller" / "04_Evidencia_Correcciones"
        if src_ev.is_dir():
            destino = taller_copia / "04_Evidencia_Correcciones"
            destino.mkdir(parents=True, exist_ok=True)
            for f in src_ev.glob("*"):
                if f.is_file():
                    shutil.copy2(f, destino / f.name)
        shutil.copy2(sp, taller_copia / "spec_f4.json")
        env = dict(os.environ)
        env["TGD_RAIZ"] = str(taller_copia)
        r1 = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py",
                             "spec_f4.json"], cwd=str(taller_copia), env=env,
                            capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=600)
        r2 = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_amend.py",
                             "spec_f4.json", "--expect-hash", antes],
                            cwd=str(taller_copia), env=env, capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=600)
        pasos[nombre] = {"preflight": r1.returncode, "amend": r2.returncode}
    ea, eb, ec = (estado_db(copias[x]) for x in ("A", "B", "C"))
    rollback_ok = False
    aplicada = ec[1] == cs + 1
    if aplicada:
        src = sqlite3.connect("file:" + snapshot.as_posix() + "?mode=ro", uri=True)
        dst = sqlite3.connect(str(copias["C"]))
        src.backup(dst)
        dst.close()
        src.close()
        rollback_ok = estado_db(copias["C"]) == (antes, cs, hash_antes)
    return {"copias": 3, "pasos": pasos,
            "A_igual_B": ea == eb and ea[1] == cs + 1,
            "rollback": rollback_ok, "rollback_aplicada": aplicada,
            "vivo_intacto": estado_db(base)[0] == antes,
            "spec_sha256": _spec_sha, "spec_path": _spec_path,
            "ruta": R.relativa(d, raiz)}


def sellar_f5(nid=None):
    """F5 · sello: ejecuta la VISTA_PROGRESO (CRIT-070-2) y el checkpoint
    canónico (od_estado) DESPUÉS del paso y ANTES de F6. La vista re-deriva el
    snapshot del GSH vivo; sin vista, F5 falla cerrado (fail-closed). od_estado
    sale 1 cuando corrige afirmaciones previas; 0/1 son éxito y 2+ es fallo."""
    vista = RAIZ / "taller" / "06_Herramientas_Auditor" / "tgd_view_progreso.py"
    rv = subprocess.run([sys.executable, "-B", str(vista), "--json", "ESTADO_PROGRESO.json"],
                        cwd=str(RAIZ / "taller"), capture_output=True, text=True,
                        encoding="utf-8", errors="replace")
    if rv.returncode != 0:
        raise RuntimeError("F5_SNAPSHOT_FALLO: tgd_view_progreso exit %s — %s" %
                           (rv.returncode, ((rv.stdout or "") + (rv.stderr or ""))[-200:]))
    snap = RAIZ / "taller" / "ESTADO_PROGRESO.json"
    mt = json.loads(snap.read_text(encoding="utf-8"))["metricas"]
    # #735 · CASAS-SIN-FUENTE: F5 coteja el cierre con su inventario y exige
    # supersede declarado si el runner genero artefactos entre F5 y F6.
    _est = RAIZ / "estado"
    _prep = _est / ("PREPARADO_CIERRE_%d.json" % int(nid)) if nid is not None else None
    if _prep is not None and _prep.is_file():
        _act = _prep
    else:
        _cierres = sorted([p for p in _est.glob("CIERRE_*.json")
                           if re.fullmatch(r"CIERRE_\d+", p.stem)],
                          key=lambda p: int(p.stem.split("_")[1]))
        if not _cierres:
            raise RuntimeError("F5_CIERRE_PREPARADO_AUSENTE")
        _act = _cierres[-1]
    _cierre = json.loads(_act.read_text(encoding="utf-8"))
    _nid = _cierre["changeset"]
    _invp = _est / ("INVENTARIO_CASAS_%d.json" % _nid)
    _inv = json.loads(_invp.read_text(encoding="utf-8"))
    _supp = _est / ("CIERRE_%d_SUPERSEDE.json" % _nid)
    _sup = json.loads(_supp.read_text(encoding="utf-8")) if _supp.exists() else None
    _v, _det = R.verificar_casas(_cierre, _inv, _sup, _est)
    if not _v:
        raise RuntimeError("F5_CASAS_SIN_FUENTE: " + _det)
    import tgd_doc_status as _ds
    import tgd_epistemic_status as _ep
    _docs = _ds.generar()
    _epist = _ep.generar()
    import tgd_estado as _es
    _rc = _es.ejecutar(str(RAIZ / "estado"), False, False)
    if _rc not in (0, 1):
        raise RuntimeError(f"F5_SELLO_FALLO: tgd_estado exit {_rc}")
    return {"exit": _rc, "checkpoint": "estado/CHECKPOINT_VERAZ.json",
            "documentacion": {"archivo": "estado/DOC_STATUS.json", "resumen": _docs["resumen"]},
            "epistemico": {"archivo": "estado/GATE_EPISTEMIC_STATUS.json", "conteo": _epist["conteo"]},
            "snapshot": {"gsh": mt.get("gsh"), "eslabones": mt.get("eslabones_totales")}}


def abrir(ciclo, datos, estado_dir=None, tren=None, tren_path=None):
    """F0 · crea el contexto del ciclo; no sobrescribe uno existente."""
    p = _estado_dir(estado_dir) / f"CONTEXTO_CICLO_{int(ciclo)}.json"
    if p.exists():
        raise SystemExit(f"CICLO_YA_ABIERTO: {p.name}")
    ctx = {"ciclo": int(ciclo), "fase": "F0", "derivado": derivar(),
           "objetivos": datos.get("objetivos", {}), "tanda": datos.get("tanda", []),
           "impedimentos": datos.get("impedimentos", []),
           "modo": "build", "orden": list(FASES_RUNNER)}
    if tren is not None and tren_path is not None:
        R.verificar_presupuesto_contexto(tren, tren_path, ciclo, ctx)
    _escribir_json(p, ctx)
    return ctx


def cerrar(ciclo, pago, nota, estado_dir=None):
    """F6 · sella el contexto con el pago (a/b/c) y el estado final."""
    p = _estado_dir(estado_dir) / f"CONTEXTO_CICLO_{int(ciclo)}.json"
    if not p.is_file():
        raise SystemExit(f"CICLO_NO_ABIERTO: {p.name}")
    ctx = json.loads(p.read_text(encoding="utf-8"))
    if pago not in ("a", "b", "c"):
        raise SystemExit(f"PAGO_INVALIDO: {pago}")
    ctx["fase"] = "F6"
    limpieza = limpiar_sandboxes_automatico()
    ctx["cierre"] = {"pago": pago, "nota": nota, "derivado": derivar(),
                     "limpieza": limpieza}
    _escribir_json(p, ctx)
    if limpieza.get("estado") == "FALLA":
        raise SystemExit("CICLO_F6_LIMPIEZA_FALLA: el cierre no sella con la "
                         "limpieza de sandboxes en FALLA (fail-closed)")
    return ctx


class TrenError(RuntimeError):
    """Parada fail-closed del tren; el código es machine-readable."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _escribir_json(path, dato):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(dato, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def _leer_plan(path):
    p = Path(path)
    if not p.is_file():
        raise TrenError("PLAN_AUSENTE")
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TrenError("PLAN_ILEGIBLE") from exc
    if (not isinstance(d, dict) or not d.get("tren")
            or not isinstance(d.get("unidades"), list) or not d.get("unidades")):
        raise TrenError("PLAN_SCHEMA_INVALIDO")
    try:
        d["presupuesto"] = R.validar_presupuesto(d.get("presupuesto"))
    except R.RunnerError as exc:
        raise TrenError(exc.code) from exc
    if "max_reintentos" in d and (isinstance(d["max_reintentos"], bool)
                                  or not isinstance(d["max_reintentos"], int)
                                  or d["max_reintentos"] < 0):
        raise TrenError("MAX_REINTENTOS_INVALIDO")
    for u in d["unidades"]:
        if not isinstance(u, dict) or not isinstance(u.get("ciclo"), int) or not u.get("id"):
            raise TrenError("UNIDAD_SCHEMA_INVALIDO")
        if u.get("clase") not in ("AUTONOMO", "SANDBOX", "RESERVADO"):
            raise TrenError(f"UNIDAD_CLASE_INVALIDA:{u.get('id')}")
        if not isinstance(u.get("coste_cs"), int) or u["coste_cs"] < 0:
            raise TrenError(f"UNIDAD_COSTE_INVALIDO:{u.get('id')}")
        if u["clase"] != "RESERVADO":
            if not isinstance(u.get("comando"), (str, list)) or not u.get("comando"):
                raise TrenError(f"UNIDAD_COMANDO_AUSENTE:{u.get('id')}")
            if u.get("step") is not None and not isinstance(u.get("step"), str):
                raise TrenError(f"UNIDAD_STEP_INVALIDO:{u.get('id')}")
            for k in ("subagentes", "llamadas_jev"):
                if isinstance(u.get(k, 0), bool) or not isinstance(u.get(k, 0), int) \
                        or u.get(k, 0) < 0:
                    raise TrenError(f"UNIDAD_RECURSO_INVALIDO:{u.get('id')}:{k}")
            try:
                R.derivar_lado_registro(u)
            except R.RunnerError as exc:
                raise TrenError(exc.code) from exc
    return d


def _unidades_por_ciclo(plan):
    out = {}
    for u in plan["unidades"]:
        out.setdefault(u["ciclo"], []).append(u)
    return out


def _limite_ciclo(desde, hasta, mientras, unidades):
    limite = max(unidades) if unidades else int(desde)
    meta = None
    if hasta:
        if re.fullmatch(r"\d+", str(hasta)):
            limite = min(limite, int(hasta))
        else:
            meta = str(hasta)
    if mientras:
        m = re.fullmatch(r"ciclo\s*(<=|<)\s*(\d+)", str(mientras).strip())
        if not m:
            raise TrenError("MIENTRAS_NO_SOPORTADO")
        v = int(m.group(2)) - (1 if m.group(1) == "<=" else 0)
        limite = min(limite, v)
    return limite, meta


def _proofs_unidades(unidades):
    problemas = []
    gsh = derivar()["gsh"]
    for u in unidades:
        try:
            sha = R.spec_sha_unidad(u, RAIZ, gsh)
            R.validar_prueba(u, RAIZ, gsh, sha)
            R.derivar_lado_registro(u)
        except R.RunnerError as exc:
            problemas.append(f"{u.get('id')}: {exc.code}")
    return problemas


def _tren_nuevo(plan, plan_path):
    d = derivar()
    v = _validate_json()
    if (v.get("veredicto") != "VERDE" or v.get("gsh") != d["gsh"]
            or v.get("toctou", True)):
        raise TrenError("GSH_INICIAL_NO_VERDE")
    return {"schema": "TREN_RUNNER_V2", "tren": str(plan["tren"]),
            "plan": Path(plan_path).name,
            "plan_sha256": hashlib.sha256(Path(plan_path).read_bytes()).hexdigest(),
            "gsh_inicio": d["gsh"], "ciclo_actual": None,
            "ultimo_ciclo_cerrado": None, "fase_actual": "F0",
            "ciclos_consumidos": 0, "no_progreso": 0,
            "ultimo_gsh_verde": d["gsh"], "ultimo_pago": None,
            "presupuesto": copy.deepcopy(plan["presupuesto"]),
            "consumo": R.consumo_inicial(),
            "hipotesis": {}, "historial": [], "detenido": None}


def _cargar_tren(path, plan, plan_path):
    p = Path(path)
    if not p.is_file():
        return _tren_nuevo(plan, plan_path)
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TrenError("TREN_ILEGIBLE") from exc
    try:
        d = R.normalizar_tren(d, plan["presupuesto"])
        R.verificar_historial(path, d)
    except R.RunnerError as exc:
        raise TrenError(exc.code) from exc
    if d.get("plan_sha256") != hashlib.sha256(Path(plan_path).read_bytes()).hexdigest():
        raise TrenError("TREN_PLAN_DISTINTO")
    return d


def _guardar_tren(path, estado, ciclo=None):
    try:
        R.verificar_presupuesto_contexto(estado, path, ciclo or estado.get("ciclo_actual") or 0)
    except R.RunnerError as exc:
        raise TrenError(exc.code) from exc
    _escribir_json(path, estado)


def limpiar_sandboxes_automatico():
    """F6: limpia copias temporales y distingue apply de no-op.

    El limpiador exige confirmación explícita, custodia evidencia única y
    devuelve JSON estructurado. Un exit 0 con NO_APLICADO_UMBRAL no es CONFORME:
    no liberó bytes y el runner debe publicarlo como tal.
    """
    tool = RAIZ / "herramientas_externas" / "tgd_sandbox_cleanup.py"
    if not tool.is_file():
        return {"estado": "NO_DISPONIBLE", "herramienta": "tgd_sandbox_cleanup.py"}
    cmd = [sys.executable, "-B", str(tool), "--automatico", "--aplicar",
           "--confirmar", "LIMPIEZA_SEGURA", "--ultimos", "3",
           "--max-dirs", "6", "--json"]
    try:
        r = subprocess.run(cmd, cwd=str(RAIZ), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=1800)
        txt = ((r.stdout or "") + (r.stderr or "")).strip()
        d = {}
        for line in reversed(txt.splitlines()):
            if line.startswith("{"):
                try:
                    d = json.loads(line)
                    break
                except ValueError:
                    pass
        estado_tool = d.get("estado")
        if r.returncode == 0 and estado_tool == "APLICADA":
            estado = "CONFORME"
        elif r.returncode == 0 and estado_tool in ("NO_APLICADO_UMBRAL", "DRY_RUN"):
            estado = estado_tool
        else:
            estado = "FALLA"
        return {"estado": estado, "exit": r.returncode, "limpieza": d,
                "tail": txt.splitlines()[-1][:240] if txt else ""}
    except Exception as exc:
        return {"estado": "FALLA", "error": str(exc)[:200]}


def _actualizar_fase(ciclo, fase, resumen, estado_dir, tren=None, tren_path=None):
    p = Path(estado_dir) / f"CONTEXTO_CICLO_{int(ciclo)}.json"
    ctx = json.loads(p.read_text(encoding="utf-8"))
    ctx["fase"] = fase
    ctx.setdefault("fases", {})[fase] = resumen
    if tren is not None and tren_path is not None:
        R.verificar_presupuesto_contexto(tren, tren_path, ciclo, ctx)
    _escribir_json(p, ctx)


def _resumen_f1(f):
    return {"compuesto": f.get("compuesto"), "cuello": f.get("cuello"), "gsh": f.get("gsh")}


def _resumen_f2(f):
    return {"n": f.get("n"), "rojos": f.get("rojos", []),
            "deudas_vencidas": f.get("deudas_vencidas"),
            "reservadas": f.get("reservadas"),
            "patrones_pendientes": f.get("patrones_pendientes")}


def _resumen_f3(f):
    return {"copias": f.get("copias"), "A_igual_B": f.get("A_igual_B"),
            "negativa": f.get("negativa"), "ausencia": f.get("ausencia"),
            "rollback": f.get("rollback"), "vivo_intacto": f.get("vivo_intacto"),
            "unidad_id": f.get("unidad_id"), "spec_sha256": f.get("spec_sha256"),
            "proof_ok": f.get("proof_ok"), "code": f.get("code")}


def _resumen_f4(f):
    return {"copias": f.get("copias"), "pasos": f.get("pasos"),
            "A_igual_B": f.get("A_igual_B"), "rollback": f.get("rollback"),
            "rollback_aplicada": f.get("rollback_aplicada"),
            "vivo_intacto": f.get("vivo_intacto"),
            "spec_sha256": f.get("spec_sha256"), "spec_path": f.get("spec_path")}


def _resumen_f5(f):
    return {"exit": f.get("exit"), "snapshot": f.get("snapshot")}


def _derivar_faro():
    import tgd_faro as FARO
    return FARO.derivar()


def _registrar_pago_tren(estado, ciclo, unidades, pago, gsh, cambios, nota,
                         tren_path=None, firma_intento=None):
    estado["ciclo_actual"] = ciclo
    estado["ultimo_ciclo_cerrado"] = ciclo
    estado["fase_actual"] = "F6"
    estado["ciclos_consumidos"] += 1
    estado["consumo"]["ciclos"] += 1
    estado["consumo"]["cambios"] += cambios
    estado["ultimo_pago"] = pago
    if pago == "a":
        estado["no_progreso"] = 0
        estado["ultimo_gsh_verde"] = gsh
    elif pago == "b":
        estado["no_progreso"] += 1
        estado["ultimo_gsh_verde"] = gsh
    else:
        estado["detenido"] = "PAGO_C"
    for u in unidades:
        estado["hipotesis"][f"{ciclo}:{u['id']}"] = (
            "confirmada" if pago == "a" else
            "refutada_sin_avance" if pago == "b" else "refutada_rojo")
    previos = [h for h in estado.get("historial", [])
               if h.get("ciclo") == ciclo and h.get("pago") in ("a", "b", "c")]
    evento = {"evento": "reintento" if previos else "pago", "ciclo": ciclo,
              "pago": pago, "unidades": [u["id"] for u in unidades],
              "gsh": gsh, "cambios": cambios, "nota": nota,
              "intento": len(previos) + 1, "firma_intento": firma_intento}
    if tren_path is not None:
        R.append_historial(tren_path, estado, evento)
    else:
        estado["historial"].append(evento)


def bucle_tren(desde, hasta, mientras, paso, plan_path, estado_dir=None):
    """Runner dueño de F0–F6, presupuesto e historial append-only.

    El paso de la unidad prepara el cierre; el runner lo sella sólo después
    de validate×2 y gate doble. Sin --plan se conserva el bucle legado.
    """
    try:
        plan = _leer_plan(plan_path)
        unidades = _unidades_por_ciclo(plan)
        E = _estado_dir(estado_dir)
        tren_path = E / f"TREN_{plan['tren']}.json"
        estado = _cargar_tren(tren_path, plan, plan_path)
        permitir_reintento = bool(plan.get("reintentar")) and plan.get("max_reintentos", 0) > 0
        derivacion = R.derivar_siguiente_ciclo(
            E, sorted(unidades), estado, desde, permitir_reintento)
        n = derivacion["ciclo"]
        if estado.get("detenido") and derivacion["modo"] != "reintento":
            print(f"[TREN] {estado['tren']} DETENIDO: {estado['detenido']}")
            return 1
        pres = plan["presupuesto"]
        max_ciclos = pres["max_ciclos"]
        max_cambios = pres["max_cambios_por_ciclo"]
        parar_sin = pres["parar_si_sin_avance"]
        parar_rojo = pres["parar_si_rojo_nuevo"]
        limite, meta = _limite_ciclo(n, hasta, mientras, unidades)
        while n <= limite:
            if estado["ciclos_consumidos"] >= max_ciclos:
                estado["detenido"] = "PRESUPUESTO_AGOTADO"
                _guardar_tren(tren_path, estado, n)
                print("[TREN] PRESUPUESTO_AGOTADO")
                return 0
            us = unidades.get(n)
            if not us:
                raise TrenError(f"UNIDAD_AUSENTE:{n}")
            activas = [u for u in us if u["clase"] != "RESERVADO"]
            reservadas = [u for u in us if u["clase"] == "RESERVADO"]
            if reservadas:
                R.append_historial(tren_path, estado,
                                   {"evento": "parkeado", "ciclo": n,
                                    "pago": "parkeado", "unidades": [u["id"] for u in reservadas],
                                    "nota": "RESERVADO"})
                _guardar_tren(tren_path, estado, n)
            if not activas:
                print(f"[TREN] {n} PARKEADO (RESERVADO) — no consume ciclo")
                n += 1
                continue
            coste = sum(u["coste_cs"] for u in activas)
            if coste > max_cambios:
                estado["detenido"] = "MAX_CAMBIOS_PRE"
                _guardar_tren(tren_path, estado, n)
                print(f"[TREN] MAX_CAMBIOS_PRE: coste={coste} limite={max_cambios}")
                return 1
            problemas = _proofs_unidades(activas)
            if problemas:
                estado["detenido"] = "PRUEBA_AUSENTE"
                _guardar_tren(tren_path, estado, n)
                print("[TREN] PRUEBA_AUSENTE: " + "; ".join(problemas))
                return 1
            try:
                R.consumir_recursos(estado, activas)
            except R.RunnerError as exc:
                estado["detenido"] = exc.code
                _guardar_tren(tren_path, estado, n)
                print("[TREN] " + exc.code)
                return 1
            gsh0 = derivar()["gsh"]
            firma = R.sha_bytes(R.canon({
                "unidades": [{k: u.get(k) for k in ("id", "step", "comando", "spec", "parche")}
                             for u in activas],
                "spec_sha": [R.spec_sha_unidad(u, RAIZ, gsh0) for u in activas],
                "steps_sha": {u["id"]: (R.sha_file(R.resolver_paso(u, paso, RAIZ))
                                         if (u.get("step") or paso) else None)
                              for u in activas}}).encode("utf-8"))
            if derivacion["modo"] == "reintento":
                previos = [h for h in estado["historial"] if h.get("ciclo") == n
                           and h.get("pago") == "c"]
                if not plan.get("reintento_motivo") or len(previos) > plan["max_reintentos"]:
                    raise TrenError("REINTENTO_NO_AUTORIZADO")
                if previos and previos[-1].get("firma_intento") == firma:
                    raise TrenError("REINTENTO_CIEGO")
                estado["detenido"] = None
            datos = {"objetivos": plan.get("objetivos", {}), "tanda": activas,
                     "impedimentos": plan.get("impedimentos", [])}
            ctx_path = E / f"CONTEXTO_CICLO_{n}.json"
            if derivacion["modo"] == "reanudar" and ctx_path.is_file():
                ctx = json.loads(ctx_path.read_text(encoding="utf-8"))
                if [u.get("id") for u in ctx.get("tanda", [])] != [u["id"] for u in activas] \
                        or ctx.get("cierre"):
                    raise TrenError("REANUDACION_CONTEXTO_DISTINTO")
                ctx["reanudaciones"] = ctx.get("reanudaciones", 0) + 1
                ctx["fase"] = "F0"
                R.verificar_presupuesto_contexto(estado, tren_path, n, ctx)
                _escribir_json(ctx_path, ctx)
            else:
                abrir(n, datos, E, estado, tren_path)
            estado["ciclo_actual"] = n
            estado["fase_actual"] = "F0"
            R.append_historial(tren_path, estado,
                               {"evento": "inicio", "ciclo": n,
                                "unidades": [u["id"] for u in activas],
                                "modo": derivacion["modo"], "firma_intento": firma})
            _guardar_tren(tren_path, estado, n)
            _actualizar_fase(n, "F0", {"unidades": [u["id"] for u in activas]}, E,
                             estado, tren_path)

            def fallo(nota, cambios=0):
                cerrar(n, "c", nota, E)
                _registrar_pago_tren(estado, n, activas, "c", derivar()["gsh"],
                                     cambios, nota, tren_path, firma)
                _guardar_tren(tren_path, estado, n)
                print(f"[CICLO {n}] FALLA {nota}")
                return 1

            f1 = diagnosticar_f1()
            _actualizar_fase(n, "F1", _resumen_f1(f1), E, estado, tren_path)
            estado["fase_actual"] = "F1"
            _guardar_tren(tren_path, estado, n)
            gsh_antes = f1["gsh"]
            print(f"[F1] cuello={f1['cuello']} compuesto={f1['compuesto']:.4f}")

            f2 = planificar_f2()
            _actualizar_fase(n, "F2", _resumen_f2(f2), E, estado, tren_path)
            estado["fase_actual"] = "F2"
            _guardar_tren(tren_path, estado, n)
            rojos_antes = set(f2.get("rojos", []))
            print(f"[F2] candidatos={f2['n']} rojos={sorted(rojos_antes)}")

            specs = [u.get("spec") for u in activas if u.get("spec")]
            if len(specs) > 1:
                raise TrenError("F3_UNIDAD_SPEC_UNICA")
            f3 = atacar_f3(activas[0])
            _actualizar_fase(n, "F3", _resumen_f3(f3), E, estado, tren_path)
            estado["fase_actual"] = "F3"
            _guardar_tren(tren_path, estado, n)
            f3_ok = (f3.get("copias") == 2 and f3.get("A_igual_B")
                     and f3.get("negativa") and f3.get("ausencia")
                     and f3.get("rollback") and f3.get("vivo_intacto")
                     and f3.get("proof_ok"))
            print(f"[F3] copias={f3.get('copias')} A==B={f3.get('A_igual_B')} "
                  f"negativa={f3.get('negativa')} ausencia={f3.get('ausencia')} "
                  f"rollback={f3.get('rollback')}")
            if not f3_ok:
                return fallo("F3_NO_CONFORME")

            f4 = aplicar_f4(specs[0] if specs else None,
                            activas[0].get("parche"))
            _actualizar_fase(n, "F4", _resumen_f4(f4), E, estado, tren_path)
            estado["fase_actual"] = "F4"
            _guardar_tren(tren_path, estado, n)
            f4_ok = (f4.get("copias") == 3 and f4.get("A_igual_B")
                     and f4.get("rollback") and f4.get("rollback_aplicada", True)
                     and f4.get("vivo_intacto")
                     and all(v.get("preflight") == 0 and v.get("amend") == 0
                             for v in f4.get("pasos", {}).values()))
            print(f"[F4] copias={f4.get('copias')} A==B={f4.get('A_igual_B')} "
                  f"rollback={f4.get('rollback')} vivo={f4.get('vivo_intacto')}")
            if not f4_ok:
                return fallo("F4_NO_CONFORME")

            d0 = derivar()
            aplicados_antes = d0["changesets"]["aplicados"]
            cs_antes = d0["changeset"]
            ejecucion = R.ejecutar_unidades_plan(
                activas, paso, n, plan_path, E, pres, RAIZ,
                lambda d, antes: _verificar_cierres(d, antes, permitir_cierre_nuevo=False)[:2],
                _escribir_json)
            estado["consumo"]["salida_herramienta_chars"] += sum(
                x.get("step_persistido_chars", 0) + x.get("comando_persistido_chars", 0)
                for x in ejecucion["resultados"])
            _actualizar_fase(n, "PASO", ejecucion, E, estado, tren_path)
            if not ejecucion["ok"]:
                return fallo("PASO_NO_CONFORME:" + ";".join(ejecucion["problemas"]))
            d1 = derivar()
            cambios = max(0, d1["changesets"]["aplicados"] - aplicados_antes)
            nid = d1["changeset"]
            prep_path = E / f"PREPARADO_CIERRE_{nid}.json"
            preparado = json.loads(prep_path.read_text(encoding="utf-8")) \
                if prep_path.is_file() else None
            if preparado and (preparado.get("ciclo") != n
                              or preparado.get("gsh_despues") != d1["gsh"]):
                preparado = None
            if specs and not preparado:
                return fallo("CIERRE_PREPARADO_AUSENTE", cambios)
            if preparado and preparado.get("changeset") != nid:
                return fallo("CIERRE_PREPARADO_IDENTIDAD", cambios)

            f5 = sellar_f5(nid)
            _actualizar_fase(n, "F5", _resumen_f5(f5), E, estado, tren_path)
            estado["fase_actual"] = "F5"
            _guardar_tren(tren_path, estado, n)
            print(f"[F5] checkpoint exit={f5['exit']}")

            v1 = _validate_json()
            v2 = _validate_json()
            f = _derivar_faro()
            import tgd_gate_double as _gate_double
            doble = _gate_double.ejecutar()
            rojos = sorted({r.get("code") for r in v1.get("rojos", []) if r.get("code")})
            nuevos = sorted(set(rojos) - rojos_antes)
            cierre_ok = (v1.get("veredicto") == "VERDE" and v2.get("veredicto") == "VERDE"
                         and v1.get("gsh") == v2.get("gsh") == f.get("gsh")
                         and isinstance(v1.get("n_total"), int) and v1["n_total"] > 0
                         and isinstance(v2.get("n_total"), int) and v2["n_total"] > 0
                         and v1.get("n_conformes") == v1.get("n_total")
                         and v2.get("n_conformes") == v2.get("n_total")
                         and not v1.get("toctou", True) and not v2.get("toctou", True)
                         and not nuevos and doble.get("veredicto") == "VERDE"
                         and doble.get("gsh") == f.get("gsh")
                         and isinstance(doble.get("n_total"), int) and doble["n_total"] > 0
                         and doble.get("n_conformes") == doble.get("n_total"))
            if not cierre_ok:
                return fallo(f"VALIDATE_NO_CONFORME:{v1.get('veredicto')}/"
                             f"{v2.get('veredicto')}:nuevos={nuevos}", cambios)
            delta = f["gsh"] != gsh_antes
            pago = "a" if delta else "b"
            nota = (f"faro {f['compuesto']:.4f} cuello {f['cuello']} "
                    f"gsh {gsh_antes}->{f['gsh']}" if delta else
                    f"sin avance: gsh {gsh_antes} sin cambio")
            cierre_sha = None
            if preparado and nid > cs_antes:
                try:
                    proofs = [R.validar_prueba(u, RAIZ, gsh_antes,
                                               R.spec_sha_unidad(u, RAIZ, gsh_antes))
                              for u in activas]
                except R.RunnerError as exc:
                    return fallo("PRUEBA_FINAL_NO_CONFORME:" + exc.code, cambios)
                preparado.update({"validate1": v1, "validate2": v2,
                                  "gate_doble": doble, "pago": pago,
                                  "runner": {"comandos": ejecucion["resultados"],
                                             "proof": proofs}})
                _p, cierre_sha = R.escribir_cierre(nid, preparado, E)
            cerrar(n, pago, nota, E)
            ctx = json.loads((E / f"CONTEXTO_CICLO_{n}.json").read_text(encoding="utf-8"))
            ctx["cierre"]["definitivo"] = {"archivo": f"CIERRE_{nid}.json",
                                            "sha256": cierre_sha} if cierre_sha else None
            ctx["cierre"]["gate_doble"] = doble
            R.verificar_presupuesto_contexto(estado, tren_path, n, ctx)
            _escribir_json(E / f"CONTEXTO_CICLO_{n}.json", ctx)
            _registrar_pago_tren(estado, n, activas, pago, f["gsh"], cambios, nota,
                                 tren_path, firma)
            _guardar_tren(tren_path, estado, n)
            print(f"[CICLO {n}] pago={pago} gsh={f['gsh'][:12]} "
                  f"no_progreso={estado['no_progreso']}/{parar_sin}")
            if cambios > max_cambios:
                estado["detenido"] = "MAX_CAMBIOS"
                _guardar_tren(tren_path, estado, n)
                print(f"[TREN] MAX_CAMBIOS: {cambios}>{max_cambios}")
                return 1
            if estado["no_progreso"] >= parar_sin:
                estado["detenido"] = "SIN_AVANCE"
                _guardar_tren(tren_path, estado, n)
                print(f"[TREN] parada por {parar_sin} ciclos sin avance")
                return 0
            if meta:
                m = re.fullmatch(r"([a-z_]+)\s*>=\s*([0-9.]+)", meta.strip())
                if not m:
                    raise TrenError("META_NO_SOPORTADA")
                if f["indices"].get(m.group(1), {}).get("actual", 0) >= float(m.group(2)):
                    estado["detenido"] = "META_ALCANZADA"
                    _guardar_tren(tren_path, estado, n)
                    print(f"[FARO] meta {meta} alcanzada en ciclo {n}")
                    return 0
            n += 1
            derivacion["modo"] = "nuevo"
        estado["detenido"] = None
        estado["pausa"] = "LIMITE"
        _guardar_tren(tren_path, estado, n)
        return 0
    except (TrenError, R.RunnerError) as exc:
        print(f"[TREN] {exc.code}")
        return 2


def bucle(desde, hasta, mientras, paso, contexto=None):
    """F0→F6 repetido: abre el contexto, ejecuta el paso (estrategia externa),
    deriva el faro, cierra y sigue. Sale por meta, por máximo o por fallo."""
    datos = {}
    if contexto:
        datos = json.loads(Path(contexto).read_text(encoding="utf-8"))
    limite = 1000
    meta = None
    if hasta:
        if re.fullmatch(r"\d+", str(hasta)):
            limite = int(hasta)
        else:
            meta = str(hasta)
    if mientras:
        m = re.fullmatch(r"ciclo\s*(<=|<)\s*(\d+)", str(mientras).strip())
        if m:
            v = int(m.group(2)) - (1 if m.group(1) == "<=" else 0)
            limite = min(limite, v)
        else:
            raise SystemExit(f"MIENTRAS_NO_SOPORTADO: {mientras!r}")
    no_progreso = 0
    for n in range(int(desde), limite + 1):
        abrir(n, datos)
        f1 = diagnosticar_f1()
        gsh_antes = f1["gsh"]
        print(f"[F1] cuello={f1['cuello']} compuesto={f1['compuesto']:.4f}")
        f2 = planificar_f2()
        rojos_antes = set(f2.get("rojos", []))
        top = f2["candidatos"][0] if f2["candidatos"] else {}
        print(f"[F2] candidatos={f2['n']} top={top.get('capacidad','-')} "
              f"faltan={top.get('faltan','-')} rojos={sorted(rojos_antes)} "
              f"deudas_vencidas={f2.get('deudas_vencidas')} "
              f"reservadas={f2.get('reservadas')} "
              f"patrones_pendientes={f2.get('patrones_pendientes')}")
        f3 = atacar_f3()
        print(f"[F3] copias={f3['copias']} A==B={f3['A_igual_B']} "
              f"negativa={f3['negativa']} vivo={f3['vivo_intacto']}")
        f4 = aplicar_f4()
        print(f"[F4] copias={f4['copias']} A==B={f4['A_igual_B']} "
              f"rollback={f4['rollback']} vivo={f4['vivo_intacto']}")
        estado_dir = _estado_dir()
        antes_cierres = _huella_cierres(estado_dir)
        _env = dict(os.environ)
        _env["TGD_CICLO_N"] = str(n)
        r = subprocess.run([sys.executable, "-B", paso], cwd=str(RAIZ), env=_env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok_cierre, problemas, restaurados = _verificar_cierres(estado_dir, antes_cierres)
        if not ok_cierre:
            cerrar(n, "c", "CIERRE_INMUTABLE_ROTO: " + "; ".join(problemas))
            print(f"[CICLO {n}] FALLA CIERRE_INMUTABLE_ROTO: {'; '.join(problemas)}")
            if restaurados:
                print(f"[CICLO {n}] restaurados byte a byte: {', '.join(restaurados)}")
            return 1
        if r.returncode != 0:
            cerrar(n, "c", f"paso exit {r.returncode}: {(r.stdout or '')[-160:]}")
            print(f"[CICLO {n}] FALLA paso exit {r.returncode}")
            return 1
        f5 = sellar_f5()
        print(f"[F5] checkpoint exit={f5['exit']}")
        import tgd_faro as FARO
        f = FARO.derivar()
        v = _validate_json()
        rojos = sorted({r.get("code") for r in v.get("rojos", []) if r.get("code")})
        nuevos = sorted(set(rojos) - rojos_antes)
        delta = (f["gsh"] != gsh_antes)
        if v.get("veredicto") != "VERDE" or nuevos:
            cerrar(n, "c", f"validate={v.get('veredicto')} rojos={rojos} nuevos={nuevos}")
            print(f"[CICLO {n}] FALLA validate={v.get('veredicto')} rojos={rojos} nuevos={nuevos}")
            return 1
        if not delta:
            no_progreso += 1
            cerrar(n, "b", f"sin avance: gsh {gsh_antes[:12]} sin cambio")
            print(f"[CICLO {n}] SIN AVANCE gsh={gsh_antes[:12]} ({no_progreso}/2)")
            if no_progreso >= 2:
                print("[TREN] parada por 2 ciclos sin avance")
                return 1
        else:
            no_progreso = 0
            cerrar(n, "a", f"faro {f['compuesto']:.4f} cuello {f['cuello']} "
                             f"gsh {gsh_antes[:12]}->{f['gsh'][:12]}")
            print(f"[CICLO {n}] compuesto={f['compuesto']:.4f} cuello={f['cuello']} "
                  f"gsh={f['gsh'][:12]}")
        if meta:
            m = re.fullmatch(r"([a-z_]+)\s*>=\s*([0-9.]+)", meta.strip())
            if not m:
                raise SystemExit(f"META_NO_SOPORTADA: {meta!r}")
            actual = f["indices"].get(m.group(1), {}).get("actual", 0)
            if actual >= float(m.group(2)):
                print(f"[FARO] meta {meta} alcanzada en ciclo {n}")
                return 0
    return 0


def main():
    ap = argparse.ArgumentParser(description="patrón de ciclo F0-F6 (ADR-125)")
    ap.add_argument("--derivar", action="store_true")
    ap.add_argument("--abrir", type=int)
    ap.add_argument("--cerrar", type=int)
    ap.add_argument("--datos", default=None, help="JSON con objetivos/tanda/impedimentos")
    ap.add_argument("--pago", default="c")
    ap.add_argument("--nota", default="")
    ap.add_argument("--estado-dir", default=None)
    ap.add_argument("--desde", type=int, default=None)
    ap.add_argument("--hasta", default=None, help="meta (idx>=v) o máximo de ciclos")
    ap.add_argument("--mientras", default=None, help="ciclo<=N (máximo)")
    ap.add_argument("--paso", default=None, help="script del ciclo (estrategia externa)")
    ap.add_argument("--plan", default=None, help="plan JSON con presupuesto y unidades")
    ap.add_argument("--contexto", default=None, help="JSON con objetivos/tanda")
    a = ap.parse_args()
    if a.derivar:
        print(json.dumps(derivar(), ensure_ascii=False, indent=1))
        return 0
    if a.abrir is not None:
        datos = json.loads(a.datos) if a.datos else {}
        print(json.dumps(abrir(a.abrir, datos, a.estado_dir), ensure_ascii=False, indent=1))
        return 0
    if a.cerrar is not None:
        print(json.dumps(cerrar(a.cerrar, a.pago, a.nota, a.estado_dir),
                         ensure_ascii=False, indent=1))
        return 0
    if a.plan:
        if not a.paso:
            raise SystemExit("PASO_REQUERIDO: --paso <script>")
        return bucle_tren(a.desde, a.hasta, a.mientras, a.paso, a.plan, a.estado_dir)
    if a.desde is not None:
        if not a.paso:
            raise SystemExit("PASO_REQUERIDO: --paso <script>")
        return bucle(a.desde, a.hasta, a.mientras, a.paso, a.contexto)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())

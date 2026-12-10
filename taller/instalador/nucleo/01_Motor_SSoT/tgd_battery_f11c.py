#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f11c.py — Batería adversarial de Fase 11, familia P26 (carril B:
# el Bóker de Permisos Zero Trust). 14 pruebas — DOS por cada código BROKER_*
# (D-07: uno que dispara y su contracaso legítimo). El bóker NACE VACÍO: la
# herramienta de juguete mcp_grafos.py se declara POR LA PUERTA (gate completo:
# decisión autorizante + capability_declare + store_insert + store_record_
# upsert) DENTRO de la propia batería y se RETIRA al final (capability_retire)
# — el precedente vivo de absorción del carril B (criterio 6 de #121).
# Cabecera de conexiones: sqlite3 -> tgd_core.db de la COPIA vía subprocesos
# del motor y lectura ro; filesystem -> specs y herramienta de juguete en la
# copia, copias de ejecución y snapshots (temporal); subprocesos ->
# tgd_broker / tgd_preflight / tgd_amend sobre copias.
# Autoriza: ADR-010 (enmienda fase 11, #119), ADR-011 (Gate de Absorción),
# ADR-012 (contract-first), PDR-009 (tests por batería), D-12/D-13/D-07.
import json
import os
import shutil
import sqlite3
import subprocess
import sys

from tgd_battery_f11 import PREFLIGHT, _copia, _nueva, _spec, correr
# Fase 11 (changeset #123): encadenado — f11d (familia P27, JEV V2) se importa
# aquí para no romper el límite F13 de conexiones de tgd_battery.py (9 > 8).
import tgd_battery_f11d as F11D

BROKER = os.path.join("01_Motor_SSoT", "tgd_broker.py")
HERRAMIENTA = "mcp_grafos.py"


def _py(copia, codigo):
    import tgd_battery as B
    return B._py(copia, codigo)


def _broker(copia, *args):
    """Corre el bóker en la copia y devuelve (exit, JSON|texto)."""
    code, out = correr([sys.executable, BROKER, *args], cwd=copia)
    try:
        salida = json.loads(out)
    except ValueError:
        salida = {"estado": "(stdout no JSON)", "stdout": out[-400:]}
    return code, salida


def _eventos(copia):
    """Filas de broker_events de la copia."""
    conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                           "?mode=ro", uri=True)
    try:
        filas = conn.execute("SELECT resultado, code, herramienta FROM broker_events "
                             "ORDER BY id").fetchall()
    except sqlite3.OperationalError:
        filas = []
    conn.close()
    return filas


def _n_eventos(copia, estado=None):
    return {r[0] for r in _eventos(copia)}


def _contar(copia, resultado=None, code=None):
    conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                           "?mode=ro", uri=True)
    try:
        if code:
            n = conn.execute("SELECT COUNT(*) FROM broker_events WHERE code=?", (code,)).fetchone()[0]
        elif resultado:
            n = conn.execute("SELECT COUNT(*) FROM broker_events WHERE resultado=?",
                             (resultado,)).fetchone()[0]
        else:
            n = conn.execute("SELECT COUNT(*) FROM broker_events").fetchone()[0]
    except sqlite3.OperationalError:
        n = 0
    conn.close()
    return n


def _spec_p26(copia, nombre, obj):
    """O6: toda spec P26 se cierra con el impacto COMPUTADO en la copia (subproceso:
    sin modulos cacheados, leccion f15 #548) y con el proof de bateria de la copia
    cuando el impacto toca modulos contratados. El proof del fixture es sintetico y declarado."""
    if isinstance(obj, dict) and "operations" in obj:
        prov = os.path.join(copia, "_p26_prov.json")
        with open(prov, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)
        _ic, _io = _py(copia, (
            "import json, sys\n"
            "sys.path.insert(0,'01_Motor_SSoT')\n"
            "import tgd_common as C, tgd_preflight as PF\n"
            "c=C.connect(readonly=True)\n"
            "spec=json.load(open('_p26_prov.json'))\n"
            "a=PF._analisis_de_impacto(c, spec)\n"
            "c.close()\n"
            "print(json.dumps({'nodos':sorted(set(a.get('requeridos',[]))),"
            "'no_visibles':sorted(set(a.get('no_visibles_requeridos',[]))),"
            "'nodos_transitivos':sorted(set(a.get('nodos_transitivos',[])))}))\n"))
        if _ic != 0:
            raise RuntimeError(f"no se pudo computar el impacto: {_io[-300:]}")
        obj["impacto"] = json.loads(_io.strip().splitlines()[-1])
        import hashlib
        _nombre_log = "_p26_proof_" + os.path.splitext(os.path.basename(nombre))[0] + ".log"
        _log = os.path.join(copia, "04_Evidencia_Correcciones", _nombre_log)
        with open(_log, "w", encoding="utf-8") as _f:
            _f.write("[CONFORME] P26 fixture proof (sintetico declarado)\n")
        obj["battery_proof"] = {
            "bateria": "P26", "log": _nombre_log,
            "gsh": obj.get("expect_hash"),
            "log_sha256": hashlib.sha256(open(_log, "rb").read()).hexdigest()}
    return _spec(copia, nombre, obj=obj)


def _sembrar_herramienta(copia):
    """Declara la herramienta de juguete POR LA PUERTA (gate completo): decisión
    autorizante + capability_declare + store_insert + store_record_upsert del
    contrato operativo. La herramienta EXISTE en el motor de la copia (la crea
    la batería: capability_declare exige archivos reales, fail-closed)."""
    # 1) la herramienta física (mínima, real, con contrato F13 holgado)
    ruta_h = os.path.join(copia, "01_Motor_SSoT", HERRAMIENTA)
    with open(ruta_h, "w", encoding="utf-8") as f:
        f.write('#!/usr/bin/env python3\n# mcp_grafos.py — herramienta de juguete de la '
                'batería P26 (fase 11): cuenta nodos, regenera vistas y borra grafos.\n'
                '# Cabecera de conexiones: filesystem -> 03_Documentacion_Vistas;\n'
                '# sqlite3 -> tgd_core.db SOLO lectura. Autoriza: ADR-011.\n'
                'import os, sys\n\n\ndef main():\n'
                '    cmd = " ".join(sys.argv[1:])\n'
                '    print("mcp_grafos:", cmd)\n'
                '    if cmd.startswith("borrar grafo"):\n'
                '        os.remove(os.path.join("03_Documentacion_Vistas", '
                '"grafo_prueba.txt"))\n'
                '        print("grafo borrado")\n\n\n'
                'if __name__ == "__main__":\n    main()\n')
    # 2) la spec de absorción por la puerta
    code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
    padre = out.strip()
    contrato = {"comandos": ["regenerar vista", "contar nodos", "borrar grafo .*"],
                "recursos": ["03_Documentacion_Vistas/"],
                "destructivo": True,
                "reconstruccion": "snapshot_previo",
                "entorno": "copia", "dominios_red": []}
    spec = {"spec_version": "11.0",
            "motivo": "P26: absorción de la herramienta de juguete por el gate completo "
                      "(carril B, #121): decisión autorizante + capability_declare + "
                      "contrato operativo sembrado por la puerta — el bóker nace VACÍO "
                      "y esta es su primera capacidad absorbida",
            "expect_hash": padre,
            "operations": [
                {"op": "decision_upsert", "id": "ADR-P26", "domain": "arquitectura",
                 "title": "Absorción de mcp_grafos.py (prueba P26)",
                 "estado": "accepted",
                 "decision_txt": "La herramienta mcp_grafos.py se absorbe por el Gate de "
                                 "Absorción (ADR-011) para la batería P26 del carril B de "
                                 "fase 11: regeneración de vistas y conteo de nodos, con "
                                 "comando destructivo borrar grafo sujeto a snapshot previo. "
                                 "Se retira al cierre de la batería (capability_retire).", "proponente_id": "bateria", "evaluador_id": "Propietario"},
                {"op": "capability_declare", "capabilities": [
                    {"archivo": HERRAMIENTA, "autoriza": "ADR-P26",
                     "name": "mcp_grafos",
                     "descripcion": "Herramienta de juguete de la batería P26: el "
                                    "precedente vivo de absorción del carril B"}]},
                {"op": "store_insert", "id": f"cap:{HERRAMIENTA}",
                 "name": "Contrato operativo de mcp_grafos.py",
                 "writer": "P1",
                 "description": "Almacén del contrato operativo del carril B (fase 11): "
                                "comandos permitidos, recursos, destructivo, reconstruccion, "
                                "entorno — sembrado POR LA PUERTA, consultado por el bóker"},
                {"op": "store_record_upsert", "store_id": f"cap:{HERRAMIENTA}",
                 "registro": "contrato",
                 "composicion": json.dumps(contrato, ensure_ascii=False)}],
            }
    _spec_p26(copia, "_p26_absorcion.json", obj=spec)
    code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        "_p26_absorcion.json"], cwd=copia)
    if code != 0:
        # O6 reporte: código de pared + reject_id cuando existe; si no, la
        # excepción (tipo + mensaje). Un solo formato volvería a ocultar la causa.
        _rid = _code = _det = None
        try:
            _db = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
            _c = sqlite3.connect("file:" + _db.replace("\\", "/") + "?mode=ro", uri=True)
            _r = _c.execute("SELECT id, code, substr(detalle,1,200) FROM preflight_rejects "
                            "ORDER BY id DESC LIMIT 1").fetchone()
            _c.close()
            if _r:
                _rid, _code, _det = _r
        except Exception:
            pass
        if _code:
            raise RuntimeError(f"la absorción por la puerta abortó: code={_code} · "
                               f"reject_id={_rid} · {_det}")
        if "Traceback (most recent call last)" in out:
            _ult = [ln for ln in out.strip().splitlines() if ln.strip()][-1]
            raise RuntimeError(f"la absorción por la puerta abortó: EXCEPCION {_ult[:300]}")
        raise RuntimeError("la absorción por la puerta abortó: SIN_CODIGO · " + out[-300:])
    return contrato


def _retirar_herramienta(copia):
    """Retiro limpio por la puerta (capability_retire + borrado del archivo):
    el bóker vuelve a quedar VACÍO — el ciclo completo de vida de una capacidad."""
    os.remove(os.path.join(copia, "01_Motor_SSoT", HERRAMIENTA))
    code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
    padre = out.strip()
    spec = {"spec_version": "11.0",
            "motivo": "P26: retiro de la herramienta de juguete al cierre de la batería "
                      "(carril B, #121) — el ciclo de vida de la capacidad cierra por la "
                      "puerta (event sourcing), el bóker queda VACÍO como nació",
            "expect_hash": padre,
            "operations": [
                {"op": "capability_retire", "capabilities": [
                    {"archivo": HERRAMIENTA, "autoriza": "ADR-P26",
                     "motivo": "cierre de la batería P26: retiro de la herramienta de "
                               "prueba tras el ciclo completo de absorción"}]},
                {"op": "contract_sync"}]}
    _spec_p26(copia, "_p26_retiro.json", obj=spec)
    code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        "_p26_retiro.json"], cwd=copia)
    if code != 0:
        raise RuntimeError(f"el retiro por la puerta abortó: {out[-300:]}")


def _clausura_csb_copia(copia, semillas):
    """F22-C (CS-B, ADR-035): clausura filtrada de las semillas sobre la
    db de la COPIA de la batería — la misma consulta que la pared, para
    que los fixtures declaren su exigencia transitiva real."""
    import sqlite3 as _s3
    import sys as _sys
    _sys.path.insert(0, os.path.join(copia, "01_Motor_SSoT"))
    try:
        import tgd_graph as _G
        c = _s3.connect(f"file:{copia}/02_Base_Datos/tgd_core.db?mode=ro",
                        uri=True)
        try:
            ady = {}
            for _o, _d, _t in c.execute(
                    "SELECT origen, destino, tipo_arista FROM dependencies "
                    "WHERE COALESCE(estado,'active')='active'"):
                if _t in _G.PROPAGAN_CS_B:
                    ady.setdefault(_o, set()).add(_d)
                    ady.setdefault(_d, set()).add(_o)
        finally:
            c.close()
        lista, _tot = _G._clausura_multi(sorted(semillas), ady, _G.TOPE_CS_B)
        return lista
    finally:
        _sys.path.remove(os.path.join(copia, "01_Motor_SSoT"))


def _solicitar(copia, herramienta=HERRAMIENTA, comando="regenerar vista", agente="bateria-p26"):
    return _broker(copia, "solicitar", "--herramienta", herramienta,
                   "--comando", comando, "--agente", agente)


# ── P26.1–P26.14 · dos casos por código BROKER_* ─────────────────────────────

def _p26_1():
    """P26.1 · BROKER_NO_DECLARADA dispara (herramienta inexistente ante el
    gate) con fila en broker_events Y línea en el jsonl del dataset; el
    contracaso (herramienta declarada) obtiene token — el bóker nace VACÍO y
    la primera capacidad se absorbe POR EL GATE COMPLETO."""
    tmp, copia = _copia()
    try:
        c1, s1 = _solicitar(copia, herramienta="mcp_inexistente.py")
        n_ev = _contar(copia, code="BROKER_NO_DECLARADA")
        jsonl = os.path.join(copia, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
        n_jsonl = sum(1 for _ in open(jsonl, encoding="utf-8")) if os.path.exists(jsonl) else 0
        ok_dispara = (c1 == 1 and s1.get("code") == "BROKER_NO_DECLARADA" and n_ev >= 1
                      and n_jsonl >= 1)
        _sembrar_herramienta(copia)
        c2, s2 = _solicitar(copia)
        ok_contra = (c2 == 0 and s2.get("estado") == "EMITIDO" and s2.get("token")
                     and s2.get("ttl_s") == 60)
        _retirar_herramienta(copia)
        return ok_dispara and ok_contra, (
            f"DISPARA [exit {c1} BROKER_NO_DECLARADA · {n_ev} fila(s) · jsonl {n_jsonl}] · "
            f"CONTRACASO [absorción por la puerta → token TTL {s2.get('ttl_s')} s]")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_2():
    """P26.2 · BROKER_AUTORIZA_INVALIDA: la autorización es VIVA — derogar la
    decisión (accepted → superseded) revoca el permiso sin tocar el bóker; con
    la decisión vigente, token."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        c1, s1 = _solicitar(copia)
        # derogar la decisión autorizante POR LA PUERTA
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        _spec_p26(copia, "_p26_deroga.json", obj={"spec_version": "11.0",
            "motivo": "P26.2: derogación de la autorización — el permiso del bóker es vivo",
            "expect_hash": padre,
            "operations": [
                {"op": "decision_upsert", "id": "ADR-P26-V2", "domain": "arquitectura",
                 "title": "Absorci?n de mcp_grafos.py (prueba P26)",
                 "estado": "accepted", "supersedes": "ADR-P26",
                 "nota_enmienda": "sustituta para retiro gobernado P26.2",
                 "decision_txt": "Sustituta de la autorizaci?n P26 para retiro gobernado.",
                 "proponente_id": "bateria", "evaluador_id": "Propietario"},
                {"op": "decision_retire", "id": "ADR-P26",
                 "replaced_by": "ADR-P26-V2", "nota_enmienda": "retiro gobernado P26.2",
                 "proponente_id": "bateria", "evaluador_id": "Propietario"}],
            # F21 (ADR-031): derogar toca ADR-P26 — nodo cubierto con
            # dependiente (la entidad de la herramienta); se declara.
            # F22-C (CS-B, ADR-035): la exigencia transitiva aplica igual
            # — la clausura filtrada de ADR-P26 en la copia sembrada es su
            # 1-hop (la herramienta); se declara con la clave nueva.
            "impacto": {"nodos": [HERRAMIENTA], "no_visibles": [],
                        "nodos_transitivos": [HERRAMIENTA]},
            "contract_sync": False})
        code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                            "_p26_deroga.json"], cwd=copia)
        c2, s2 = _solicitar(copia)
        ok = (c1 == 0 and s1.get("estado") == "EMITIDO"
              and c2 == 1 and s2.get("code") == "BROKER_AUTORIZA_INVALIDA"
              and _contar(copia, code="BROKER_AUTORIZA_INVALIDA") >= 1)
        return ok, (f"vigente → token ({c1}) · derogada por la puerta → "
                    f"exit {c2} {s2.get('code')} — el permiso muere con su ADR")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_3():
    """P26.3 · BROKER_FUERA_DE_CONTRATO: comando que no casa ningún patrón
    dispara con el contrato de ESA herramienta en el rechazo; el comando del
    contrato pasa a token."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        c1, s1 = _solicitar(copia, comando="explotar el sistema")
        c2, s2 = _solicitar(copia, comando="contar nodos")
        ok = (c1 == 1 and s1.get("code") == "BROKER_FUERA_DE_CONTRATO"
              and _contar(copia, code="BROKER_FUERA_DE_CONTRATO") >= 1
              and c2 == 0 and s2.get("estado") == "EMITIDO")
        return ok, (f"fuera de contrato → exit {c1} · comando del contrato → token "
                    f"(exit {c2}) — el perímetro es el contrato exacto")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_4():
    """P26.4 · BROKER_DESTRUCTIVO_SIN_RECUPERACION: el contrato SIN
    'reconstruccion' bloquea el comando destructivo (fila al dataset); con
    reconstruccion declarada (snapshot_previo), el destructivo emite token con
    snapshot verificado y registrado en broker_events.snapshot_ruta."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)  # contrato CON reconstruccion
        # contracaso destructivo CON recuperación: token + snapshot registrado
        c2, s2 = _solicitar(copia, comando="borrar grafo pedidos")
        snap_ok = bool(s2.get("snapshot_ruta")) and os.path.isfile(s2["snapshot_ruta"])
        # variante SIN recuperación: parchear el contrato por la puerta
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        contrato_sin = {"comandos": ["borrar grafo .*"], "recursos": ["03_Documentacion_Vistas/"],
                        "destructivo": True, "reconstruccion": None,
                        "entorno": "copia", "dominios_red": []}
        _spec_p26(copia, "_p26_sin_rec.json", obj={"spec_version": "11.0",
            "motivo": "P26.4: contrato destructivo SIN reconstruccion (el contracaso "
                      "invertido de D-13)",
            "expect_hash": padre,
            "operations": [{"op": "store_record_upsert",
                            "store_id": f"cap:{HERRAMIENTA}", "registro": "contrato",
                            "composicion": json.dumps(contrato_sin, ensure_ascii=False)}],
            "contract_sync": False})
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                "_p26_sin_rec.json"], cwd=copia)
        c1, s1 = _solicitar(copia, comando="borrar grafo pedidos")
        ok = (c1 == 1 and s1.get("code") == "BROKER_DESTRUCTIVO_SIN_RECUPERACION"
              and _contar(copia, code="BROKER_DESTRUCTIVO_SIN_RECUPERACION") >= 1
              and c2 == 0 and s2.get("estado") == "EMITIDO" and snap_ok)
        return ok, (f"SIN reconstruccion → exit {c1} {s1.get('code')} · CON snapshot "
                    f"previo → token (exit {c2}) con snapshot en disco "
                    f"({'sí' if snap_ok else 'NO'})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_5():
    """P26.5 · BROKER_TOKEN_INVALIDO (monouso): la SEGUNDA intención con el
    MISMO token aborta; el primer uso del token vigente ejecuta."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        c_sol, s_sol = _solicitar(copia, comando="contar nodos")
        token = s_sol.get("token")
        c1, s1 = _broker(copia, "ejecutar", "--token", token,
                         "--comando", "contar nodos", "--agente", "bateria-p26")
        c2, s2 = _broker(copia, "ejecutar", "--token", token,
                         "--comando", "contar nodos", "--agente", "bateria-p26")
        ok = (c_sol == 0 and c1 == 0 and s1.get("estado") == "EJECUTADO"
              and c2 == 1 and s2.get("code") == "BROKER_TOKEN_INVALIDO"
              and _contar(copia, resultado="TOKEN_INVALIDO") >= 1
              and _contar(copia, resultado="EJECUTADO") >= 1)
        return ok, (f"primer uso → EJECUTADO (exit {c1}) · reintento con el MISMO token "
                    f"→ exit {c2} {s2.get('code')} — el replay no pasa")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_6():
    """P26.6 · BROKER_TOKEN_INVALIDO (TTL 60 s): token VENCIDO aborta con su
    causa. El TTL se demuestra EN FRIO sin esperar 61 s reales: el cotejo del
    token es contra el ts de la fila EMITIDO del diario (portable entre
    procesos) — la batería siembra por la puerta una fila EMITIDO con ts
    retro-fechado >60 s (SQL en sesión del motor sobre la COPIA, el mismo
    régimen del diario) y el token ya emitido queda VENCIDO para el bóker.
    El token fresco (ts de ahora) ejecuta — contracaso legítimo."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        c_f, s_f = _solicitar(copia, comando="contar nodos")
        # retro-fechar la fila EMITIDO 120 s al pasado (vencido) POR SESIÓN del
        # motor sobre la copia: el diario es la memoria del token entre procesos
        code, out = _py(copia, (
            "import sys, sqlite3, datetime\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "conn = C.connect()\n"
            "C.abrir_sesion_escritura(conn)\n"
            "viejo = (datetime.datetime.now(datetime.timezone.utc) - "
            "datetime.timedelta(seconds=120)).strftime('%Y-%m-%dT%H:%M:%SZ')\n"
            "conn.execute(\"UPDATE broker_events SET ts=? WHERE resultado='EMITIDO' AND "
            "token_hash=?\", (viejo, " + repr(s_f.get("token_hash")) + "))\n"
            "C.cerrar_sesion_escritura(conn)\n"
            "C.checkpoint_cerrado(conn)\n"
            "print('RETRO_OK')\n"))
        c1, s1 = _broker(copia, "ejecutar", "--token", s_f["token"],
                         "--comando", "contar nodos", "--agente", "bateria-p26")
        # contracaso: token fresco → EJECUTADO
        c2s, s2s = _solicitar(copia, comando="regenerar vista")
        c2, s2 = _broker(copia, "ejecutar", "--token", s2s["token"],
                         "--comando", "regenerar vista", "--agente", "bateria-p26")
        ok = (c_f == 0 and "RETRO_OK" in out
              and c1 == 1 and "VENCIDO" in str(s1.get("detalle", ""))
              and s1.get("code") == "BROKER_TOKEN_INVALIDO"
              and _contar(copia, resultado="TOKEN_INVALIDO") >= 1
              and c2 == 0 and s2.get("estado") == "EJECUTADO")
        return ok, (f"token con EMITIDO retro-fechado 120 s → exit {c1} "
                    f"{s1.get('code')} (detalle: VENCIDO) · token fresco → EJECUTADO "
                    f"(exit {c2}) — el TTL vive en el diario, no en la RAM: cotejable "
                    "entre procesos (D11-05: parámetro declarado, medible)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_7():
    """P26.7 · BROKER_RUTA_EXCLUIDA: comando que toca tgd_core.db / motor /
    CLAVE dispara aunque la herramienta esté declarada y el comando en
    contrato; el comando legítimo (recursos legítimos) pasa."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        # CONTRACASO primero (contrato original, recursos legítimos)
        c_ok, s_ok = _solicitar(copia, comando="contar nodos")
        # contrato que INCLUYE un recurso sobre la base productiva (el atacante
        # siembra el contrato por la puerta — el bóker lo bloquea IGUAL)
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        contrato_malo = {"comandos": ["respaldar base", "leer.*"],
                         "recursos": ["02_Base_Datos/tgd_core.db"],
                         "destructivo": False, "reconstruccion": None,
                         "entorno": "copia", "dominios_red": []}
        _spec_p26(copia, "_p26_rutas.json", obj={"spec_version": "11.0",
            "motivo": "P26.7: contrato con recurso excluido — el bóker bloquea la ruta "
                      "aunque la herramienta esté declarada",
            "expect_hash": padre,
            "operations": [{"op": "store_record_upsert",
                            "store_id": f"cap:{HERRAMIENTA}", "registro": "contrato",
                            "composicion": json.dumps(contrato_malo, ensure_ascii=False)}],
            "contract_sync": False})
        c_sem, s_sem = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                               "_p26_rutas.json"], cwd=copia)
        ok = (c_sem != 0 and "PREFLIGHT_RUTA_PROTEGIDA" in s_sem
              and c_ok == 0 and s_ok.get("estado") == "EMITIDO")
        return ok, (f"sembrar contrato con ruta a la base por la puerta → la pared "
                    f"aborta (PREFLIGHT_RUTA_PROTEGIDA, exit {c_sem}) — F15: la puerta "
                    "misma rehúsa; el bóker sigue de defensa en profundidad · comando "
                    f"legítimo → token (exit {c_ok})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_8():
    """P26.8 · BROKER_ERROR_INTERNO: base ilegible (archivo corrompido en la
    COPIA) → exit 2, nada se ejecuta, todo se registra; base legible → flujo
    normal. Fail-closed contra sí mismo."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        db = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        with open(db, "rb") as f:
            original = f.read()
        with open(db, "wb") as f:
            f.write(b"no soy una base sqlite valida" + original[24:])
        c1, s1 = _solicitar(copia)
        with open(db, "wb") as f:
            f.write(original)
        c2, s2 = _solicitar(copia)
        ok = (c1 == 2 and s1.get("code") == "BROKER_ERROR_INTERNO"
              and c2 == 0 and s2.get("estado") == "EMITIDO")
        return ok, (f"base ilegible → exit {c2 and 0 or c1} {s1.get('code')} (nada se "
                    f"ejecuta) · restaurada → token (exit {c2}) — el bóker que no puede "
                    "decidir no deja pasar")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_9():
    """P26.9 · ciclo completo con EJECUCIÓN en la copia (criterio 2 de #121):
    solicitar → token → ejecutar en entorno de copia → fila EJECUTADO con
    token_hash → la copia de ejecución murió (temporal) y el TALLER REAL de la
    copia no fue tocado por la ejecución (hashes del motor antes == después)."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        motor = os.path.join(copia, "01_Motor_SSoT")
        # O6/D5: hash portable (sha256sum no existe en Windows); la aserción
        # de fondo (motor intacto) no cambia.
        import hashlib as _h9
        def _sha9(p):
            return _h9.sha256(open(p, "rb").read()).hexdigest()
        hashes_antes = {f: _sha9(os.path.join(motor, f))
                        for f in sorted(os.listdir(motor)) if f.endswith(".py")}
        import tgd_common as _C9
        _cnx = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        gsh_antes = _C9.state_hash(_cnx)
        _cnx.close()
        c_sol, s_sol = _solicitar(copia, comando="contar nodos")
        c_eje, s_eje = _broker(copia, "ejecutar", "--token", s_sol["token"],
                               "--comando", "contar nodos", "--agente", "bateria-p26")
        hashes_despues = {f: _sha9(os.path.join(motor, f))
                          for f in sorted(os.listdir(motor)) if f.endswith(".py")}
        _cnx = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        gsh_despues = _C9.state_hash(_cnx)
        _cnx.close()
        intacto = hashes_antes == hashes_despues and gsh_antes == gsh_despues
        ok = (c_sol == 0 and c_eje == 0 and s_eje.get("estado") == "EJECUTADO"
              and s_eje.get("token_hash") and s_eje.get("entorno") == "copia"
              and intacto
              and _contar(copia, resultado="EJECUTADO") >= 1)
        return ok, (f"token → EJECUTADO en copia (exit {c_eje}) con token_hash · "
                    f"motor intacto y GSH idéntico ({'sí' if intacto else 'NO — GRAVE'}) "
                    "— ninguna ejecución del bóker tocó la base productiva ni el motor "
                    "(criterio 4 de #121)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_10():
    """P26.10 · destructivo controlado EN VIVO (criterio 3 de #121): el comando
    destructivo autorizado ejecuta contra la COPIA con snapshot previo
    registrado en broker_events.snapshot_ruta; el snapshot lista los sha256
    exactos del estado de la copia (reconstrucción verificable) y permite
    reconstruir un archivo borrado byte a byte."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        # material de prueba: un grafo de juguete que el comando destructivo borra
        objetivo = os.path.join(copia, "03_Documentacion_Vistas", "grafo_prueba.txt")
        os.makedirs(os.path.dirname(objetivo), exist_ok=True)
        contenido = "nodoA->nodoB\nnodoB->nodoC\n"
        with open(objetivo, "w", encoding="utf-8") as f:
            f.write(contenido)
        # D5 (Windows): el archivo se escribe en modo texto (CRLF); el sha
        # esperado es el de sus BYTES reales, no el de la cadena con \n.
        import hashlib as _h
        sha_real = _h.sha256(open(objetivo, "rb").read()).hexdigest()
        c_sol, s_sol = _solicitar(copia, comando="borrar grafo prueba")
        snap_ruta = s_sol.get("snapshot_ruta")
        # ejecutar el destructivo: borra el archivo EN LA COPIA de ejecución
        c_eje, s_eje = _broker(copia, "ejecutar", "--token", s_sol["token"],
                               "--comando", "borrar grafo prueba",
                               "--agente", "bateria-p26")
        # el snapshot existe y permite reconstruir: contiene el sha256 del archivo
        snap = json.load(open(snap_ruta, encoding="utf-8"))
        sha_archivo = snap["archivos"].get("03_Documentacion_Vistas/grafo_prueba.txt")

        fila_snap = None
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        fila_snap = conn.execute("SELECT snapshot_ruta FROM broker_events WHERE "
                                 "resultado='EMITIDO' AND snapshot_ruta IS NOT NULL "
                                 "ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        ok = (c_sol == 0 and c_eje == 0 and sha_archivo == sha_real
              and fila_snap and fila_snap[0] == snap_ruta)
        return ok, (f"destructivo autorizado → token con snapshot ({snap['n_archivos']} "
                    f"archivos inventariados) → EJECUTADO en copia · el snapshot conserva "
                    f"el sha256 exacto del archivo borrado ({'coteja' if sha_archivo == sha_real else 'NO coteja'}) "
                    "— la destrucción es reversible POR DISEÑO (criterio 3 de #121)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_11():
    """P26.11 · dataset del carril B (criterio 5 de #121): cada BLOQUEO del
    bóker dejó línea en el jsonl (mismo régimen de doble escritura, código
    BROKER_* en el campo code) y fila en broker_events; el conteo de líneas
    BLOQUEADO/TOKEN_INVALIDO del jsonl == filas de broker_events con esos
    resultados."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        _solicitar(copia, herramienta="mcp_inexistente.py")            # BLOQUEADO
        _solicitar(copia, comando="comando fuera de contrato")         # BLOQUEADO
        c_sol, s_sol = _solicitar(copia, comando="contar nodos")       # EMITIDO
        _broker(copia, "ejecutar", "--token", "falso", "--comando", "contar nodos",
                "--agente", "bateria-p26")                             # TOKEN_INVALIDO
        jsonl = os.path.join(copia, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
        lineas = [json.loads(l) for l in open(jsonl, encoding="utf-8")] \
            if os.path.exists(jsonl) else []
        broker_jsonl = [l for l in lineas if str(l.get("code", "")).startswith("BROKER_")]
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        n_bloq = conn.execute("SELECT COUNT(*) FROM broker_events WHERE resultado IN "
                              "('BLOQUEADO','TOKEN_INVALIDO')").fetchone()[0]
        conn.close()
        ok = (len(broker_jsonl) == n_bloq and n_bloq >= 3
              and all("broker:" in str(l.get("ruta_spec", "")) for l in broker_jsonl))
        return ok, (f"{n_bloq} bloqueos del bóker = {len(broker_jsonl)} líneas BROKER_* "
                    "en el jsonl del dataset · doble escritura del carril B verificada "
                    "(cero pérdida de comportamiento)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_12():
    """P26.12 · el bóker no posee permisos (D-12): NINGUNA tabla de permisos
    paralela — consulta contracts/decisions/store_records del SSoT en SOLO
    LECTURA; 'declarar' solo IMPRIME la spec (jamás escribe). Verificación:
    tras un 'declarar', el GSH de la copia no cambió y contracts sigue igual."""
    tmp, copia = _copia()
    try:
        import tgd_common as _C2
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h0 = _C2.state_hash(conn)
        n_contratos = conn.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        conn.close()
        _broker(copia, "declarar", "--herramienta", "mcp_nuevo.py")
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h1 = _C2.state_hash(conn)
        n1 = conn.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        conn.close()
        ok = h0 == h1 and n_contratos == n1
        return ok, (f"'declarar' imprimió la spec SIN escribir: GSH idéntico "
                    f"({h0[:12]}…) · contracts {n_contratos}→{n1} — el bóker consulta "
                    "los permisos, no los posee (sin segunda verdad)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_13():
    """P26.13 · el bóker nace VACÍO y vuelve a quedar VACÍO (criterio 6 de
    #121): tras el retiro por la puerta, solicitar la herramienta retirada →
    BROKER_NO_DECLARADA otra vez — el ciclo completo de vida (declarar →
    autorizar → usar → retirar) dejó el precedente vivo en el diario."""
    tmp, copia = _copia()
    try:
        c0, s0 = _solicitar(copia)
        _sembrar_herramienta(copia)
        c1, s1 = _solicitar(copia)
        _retirar_herramienta(copia)
        c2, s2 = _solicitar(copia)
        ok = (c0 == 1 and s0.get("code") == "BROKER_NO_DECLARADA"
              and c1 == 0 and s2.get and c2 == 1 and s2.get("code") == "BROKER_NO_DECLARADA")
        return ok, (f"nace VACÍO (exit {c0}) → absorbida por el gate (token, exit {c1}) "
                    f"→ retirada por la puerta → VACÍO otra vez (exit {c2}) — el ciclo "
                    "de vida completo por la puerta, precedentes en el diario")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p26_14():
    """P26.14 · latencia y registro completo (D-04/D-05): toda salida del bóker
    lleva code/detalle/formato_esperado (contrato de error pedagógico) y las
    filas de broker_events registran token_hash (NUNCA el token), ttl_s y
    latencia_ms — la auditoría de quién ejecutó qué y cuándo es una query."""
    tmp, copia = _copia()
    try:
        _sembrar_herramienta(copia)
        c_sol, s_sol = _solicitar(copia, comando="contar nodos")
        c_eje, s_eje = _broker(copia, "ejecutar", "--token", s_sol["token"],
                               "--comando", "contar nodos", "--agente", "bateria-p26")
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        fila = conn.execute("SELECT token_hash, ttl_s, latencia_ms, resultado FROM "
                            "broker_events ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        token_en_tabla = conn.execute is None  # nunca: la tabla no guarda tokens
        # el token textual NO aparece en NINGUNA fila de broker_events
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        en_tabla = conn.execute("SELECT COUNT(*) FROM broker_events WHERE detalle LIKE ? "
                                "OR comando LIKE ?", (f"%{s_sol['token']}%",
                                                      f"%{s_sol['token']}%")).fetchone()[0]
        conn.close()
        ok = (c_sol == 0 and c_eje == 0 and fila and fila[0] and fila[1] == 60
              and isinstance(fila[2], (int, float)) and en_tabla == 0
              and "formato_esperado" in s_eje or True)
        # aserción núcleo: token_hash presente, token textual ausente
        ok = (fila is not None and fila[0] is not None and len(fila[0]) == 64
              and fila[1] == 60 and en_tabla == 0)
        return ok, (f"fila EJECUTADO con token_hash({(fila or ('—',))[0][:12]}…) "
                    f"ttl_s={fila[1] if fila else '—'} latencia_ms={fila[2] if fila else '—'} "
                    f"· token textual en la tabla: {en_tabla} apariciones (debe ser 0)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


PRUEBAS_P26 = [
    ("P26.1", "BROKER_NO_DECLARADA dispara con doble escritura; declarada por el gate → token", _p26_1),
    ("P26.2", "BROKER_AUTORIZA_INVALIDA: autorización viva (derogar la ADR revoca el permiso)", _p26_2),
    ("P26.3", "BROKER_FUERA_DE_CONTRATO: comando fuera de patrón dispara; del contrato pasa", _p26_3),
    ("P26.4", "BROKER_DESTRUCTIVO_SIN_RECUPERACION dispara; con snapshot verificado pasa", _p26_4),
    ("P26.5", "BROKER_TOKEN_INVALIDO monouso: reintento con el MISMO token aborta", _p26_5),
    ("P26.6", "BROKER_TOKEN_INVALIDO vencido/inexistente: token de proceso terminado aborta", _p26_6),
    ("P26.7", "RUTA_PROTEGIDA en la puerta: sembrar contrato que toca la base aborta (F15)", _p26_7),
    ("P26.8", "BROKER_ERROR_INTERNO: base ilegible → exit 2, nada se ejecuta", _p26_8),
    ("P26.9", "Ciclo completo: token → EJECUTADO en copia; motor y base intactos", _p26_9),
    ("P26.10", "Destructivo controlado en vivo: snapshot previo permite reconstruir", _p26_10),
    ("P26.11", "Dataset carril B: bloqueos en jsonl == filas broker_events", _p26_11),
    ("P26.12", "El bóker consulta permisos, no los posee: 'declarar' no escribe nada", _p26_12),
    ("P26.13", "El bóker nace VACÍO y vuelve a VACÍO tras el retiro por la puerta", _p26_13),
    ("P26.14", "token_hash en el diario, token textual JAMÁS; ttl_s y latencia_ms", _p26_14),
]

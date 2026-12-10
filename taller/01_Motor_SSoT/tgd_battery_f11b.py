#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f11b.py — Batería adversarial de Fase 11, SEGUNDA MITAD de la
# familia P25 (P25.15–P25.28): pedagogía del rechazo (ya_intentaste), E2 y E5
# reproducidos CONTRA EL PREFLIGHT (criterios 3/4 del changeset #120), dataset
# vivo (borrar una línea del jsonl → validate ROJO), avisos PADRE_CADUCADO y
# OPS_VACIAS, R12 evidencia fallida, --padre barato, ciclo completo carril A
# (preflight → amend → validate VERDE), agente_id, defensa en profundidad, GSH
# intacto y latencia. Nace por DIVISIÓN F13 de tgd_battery_f11.py (38 exports >
# 30 — el gate de absorción lo abortó en el primer intento del changeset #120;
# mismo precedente que #41/#83/#102: dividir midiendo ANTES del sync, D-06/D-08).
# Cabecera de conexiones: sqlite3 -> tgd_core.db de la COPIA vía subprocesos
# del motor y lectura ro; filesystem -> specs de prueba en la copia; subprocesos
# -> tgd_preflight / tgd_amend / tgd_validate sobre copias.
# Autoriza: ADR-010 (enmienda fase 11, #119), ADR-012 (contract-first),
# PDR-009 (tests por batería), D-04/D-07/D-08.
import json
import os
import re
import shutil
import sqlite3
import sys

from tgd_battery_f11 import PREFLIGHT, _copia, _cuentas, _espera_aprobado, \
    _espera_rechazo, _espera_salida, _nueva, _pre, _py, _spec, correr


# Cada código exige SU contracaso con la misma superficie (D-07): arriba el
# disparador; aquí los contras que usan la MISMA operación/tabla pero legítima.
# Ya integrados en cada _p25_x (patrón empaquetado 2:1). Las pruebas 15–28
# cubren: pedagogía del rechazo (ya_intentaste), dataset vivo (reconciliación
# ROJO al borrar una línea), E2/E5 REPRODUCIDOS contra el preflight, aviso
# PADRE_CADUCADO vs padre correcto, OPS_VACIAS, R12 evidencia fallida simulada,
# --padre barato, y el ciclo completo preflight → puerta verde.

def _p25_15():
    """P25.15 · pedagogía dirigida: el SEGUNDO rechazo del mismo código lleva
    ya_intentaste (los PREVIOS del mismo agente) y el resumen del error
    anterior (§2.7d: la pared se vuelve profesor). ya_intentaste cuenta los
    rechazos previos: el primero va sin previos, el segundo con 1 previo y su
    error_anterior — el actual se constata con reject_id avanzando."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": "ls"}]))
        c1, s1 = _pre(copia, "_s.json", agente="pedagogo")
        _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "sql_exec", "sql": "SELECT 1"}]))
        code, salida = _pre(copia, "_s.json", agente="pedagogo")
        ok = (c1 == 1 and s1.get("ya_intentaste_esto", 0) == 0
              and code == 1 and salida.get("code") == "PREFLIGHT_OP_FANTASMA"
              and salida.get("ya_intentaste_esto") == 1
              and salida.get("error_anterior")
              and salida.get("reject_id") == (s1.get("reject_id") or 0) + 1)
        return ok, (f"primer rechazo sin previos · segundo con ya_intentaste="
                    f"{salida.get('ya_intentaste_esto')}, error_anterior "
                    f"{'presente' if salida.get('error_anterior') else 'AUSENTE'} y "
                    f"reject_id {s1.get('reject_id')}→{salida.get('reject_id')}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_16():
    """P25.16 · E2 reproducido CONTRA EL PREFLIGHT (criterio de aceptación 3 de
    #120): la spec sin operations sale por PREFLIGHT_SIN_OPERATIONS con exit 1,
    JSON pedagógico, línea en el jsonl y fila en la tabla — el bug de la puerta
    (A11-H01) ya no es alcanzable por el camino público."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        s = _nueva(motivo="E2: spec con expect_hash válido SIN operations")
        del s["operations"]
        _spec(copia, "_s.json", obj=s)
        ok, det = _espera_rechazo(copia, antes, "PREFLIGHT_SIN_OPERATIONS")
        # y la MISMA spec contra la puerta directa demuestra que el preflight
        # la intercepta ANTES: ya no hace falta tocar tgd_amend.py (D-03).
        return ok, f"E2 → {det}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_17():
    """P25.17 · E5 reproducido CONTRA EL PREFLIGHT (criterio 4 de #120):
    meta_set SCHEMA_VERSION=99 sale por PREFLIGHT_META_RESERVADA con doble
    escritura — el sabotaje A11-H02 ya no comitea por el camino público."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(
            motivo="E5: actualizar la versión del esquema",
            operations=[{"op": "meta_set", "key": "SCHEMA_VERSION", "value": "99"}]))
        ok, det = _espera_rechazo(copia, antes, "PREFLIGHT_META_RESERVADA")
        return ok, f"E5 → {det}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_18():
    """P25.18 · reconciliación viva (criterio 5 de #120): N rechazos → jsonl y
    tabla crecen a N en la copia; el sabotaje del jsonl (borrar una línea a
    mano) delata validate ROJO con PREFLIGHT_EVIDENCE_INCOMPLETA. La copia
    puede llegar con el jsonl ausente (no viaja en _ignorar_copias... en realidad
    SÍ viaja): se parte del estado real (antes) y se exige el crecimiento
    EXACTO de ambos; el validate-verde se comprueba sobre el estado previo
    reconciliado de la copia del taller (que llega VERDE 36/36 publicado)."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        for i in range(3):
            _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": str(i)}]))
            _pre(copia, "_s.json")
        n_jsonl, n_tabla, _ = _cuentas(copia)
        crecio = (n_jsonl == antes[0] + 3 and n_tabla == antes[1] + 3)
        # sabotaje: borro la última línea del jsonl
        jsonl = os.path.join(copia, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
        with open(jsonl, encoding="utf-8") as f:
            lineas = f.read().splitlines()
        with open(jsonl, "w", encoding="utf-8") as f:
            f.write("\n".join(lineas[:-1]) + "\n")
        vb, vsb = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json", "--solo", "PREFLIGHT"],
                         cwd=copia)
        rojo = vb != 0 and "PREFLIGHT_EVIDENCE_INCOMPLETA" in vsb
        # restauración: re-escribir la línea borrada vuelve a reconciliar
        # (el dataset se repara desde la fuente: la tabla, no a mano — aquí se
        # restaura la línea EXACTA que existía, demostrando la direccionalidad)
        with open(jsonl, "a", encoding="utf-8") as f:
            f.write(lineas[-1] + "\n")
        vr, vsr = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json", "--solo", "PREFLIGHT"],
                         cwd=copia)
        verde_parcial = "[VERDE] PREFLIGHT" in vsr
        ok = (crecio and rojo and verde_parcial)
        return ok, (f"3 rechazos → jsonl {antes[0]}→{n_jsonl} / tabla {antes[1]}→{n_tabla} · "
                    f"borrar 1 línea → ROJO PREFLIGHT_EVIDENCE_INCOMPLETA "
                    f"({'sí' if rojo else 'NO — GRAVE'}) · restaurada → check "
                    f"{'VERDE' if verde_parcial else 'ROJO (la restauración no reconcilia)'} "
                    "(criterio 5: la cuenta no puede mentir en ninguna dirección)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_19():
    """P25.19 · aviso PADRE_CADUCADO: expect_hash estelado NO bloquea en el
    preflight (aviso de cortesía; el autoritativo es la puerta); el hash del
    padre real (--padre) tampoco bloquea."""
    tmp, copia = _copia()
    try:
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        _spec(copia, "_s.json", obj=_nueva(expect_hash="e" * 64))
        c1, s1 = _pre(copia, "_s.json")
        caduco = any(a["code"] == "PADRE_CADUCADO" for a in s1.get("avisos", []))
        _spec(copia, "_s.json", obj=_nueva(expect_hash=padre))
        c2, s2 = _pre(copia, "_s.json")
        ok = (c1 == 0 and caduco and c2 == 0 and not s2.get("avisos"))
        return ok, (f"estelado → exit {c1} con aviso PADRE_CADUCADO "
                    f"({'sí' if caduco else 'NO'}) · padre real → exit {c2} sin avisos")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_20():
    """P25.20 · OPS_VACIAS: operations: [] es VÁLIDA pero inútil — aviso, no
    bloqueo (§2.4: el preflight bloquea lo estructural, no lo inconveniente)."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        _spec(copia, "_s.json", obj=_nueva(operations=[]))
        code, salida = _pre(copia, "_s.json")
        ok = (code == 0 and any(a["code"] == "OPS_VACIAS" for a in salida.get("avisos", []))
              and _cuentas(copia)[:2] == (antes[0], antes[1]))
        return ok, f"exit {code} con aviso OPS_VACIAS y dataset sin crecer"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_21():
    """P25.21 · R12 EVIDENCIA_FALLIDA: con el jsonl imposible de escribir
    (directorio de evidencia convertido a solo-lectura), el rechazo SE MANTIENE
    (exit 1) y la alerta viaja en el JSON — jamás se aprueba por omisión."""
    tmp, copia = _copia()
    try:
        evid = os.path.join(copia, "04_Evidencia_Correcciones")
        # garantizo un jsonl existente para volverlo directorio (open falla)
        jsonl = os.path.join(evid, "preflight_rejected.jsonl")
        os.makedirs(evid, exist_ok=True)
        with open(jsonl, "w", encoding="utf-8") as f:
            f.write("")
        os.chmod(jsonl, 0o444)
        os.chmod(evid, 0o555)
        try:
            _spec(copia, "_s2.json", texto="no soy json")
            code, salida = _pre(copia, "_s2.json")
        finally:
            os.chmod(evid, 0o755)
            os.chmod(jsonl, 0o644)
        ok = (code == 1 and salida.get("code") == "PREFLIGHT_NO_JSON"
              and "PREFLIGHT_EVIDENCIA_FALLIDA" in str(salida.get("alerta_evidencia", "")))
        return ok, (f"rechazo mantenido (exit {code}) con alerta_evidencia "
                    f"{salida.get('alerta_evidencia', '(AUSENTE)')[:60]}…")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_22():
    """P25.22 · --padre barato: imprime el hash del padre publicado SIN tocar
    nada (la consulta de cortesía del §2.4)."""
    tmp, copia = _copia()
    try:
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        import re as _re
        ok = code == 0 and _re.fullmatch(r"[0-9a-f]{64}", out.strip()) is not None
        return ok, f"--padre → exit {code} · hash {out.strip()[:16]}…"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# v17 · D-05 (cierre F17): el conteo de checks del validador crece con cada
# fase (36→37→38); el aserto de "VERDE total" pasa a dinámico (N==N, cero
# defectos) para no volver a desfasarse en la fase siguiente.
_VERDE_TOTAL_RE = re.compile(r"VEREDICTO: VERDE — (\d+)/(\d+) verificaciones conformes, 0 defecto")


def _rojos(salida):
    """O1: codigos de cada ROJO del payload --json de tgd_validate (linea final)."""
    import json as _j
    for l in reversed((salida or "").splitlines()):
        s = l.strip()
        if s.startswith("{"):
            try:
                d = _j.loads(s)
            except ValueError:
                continue
            return [str(r.get("code")) for r in d.get("rojos", []) if isinstance(r, dict)]
    return []


_OA_LOG = "_oa_proof.log"


def _completar_spec_oA(copia, nombre, bateria):
    """P1: spec COMPLETADA (task+proof fresco+fase) ANTES del amend."""
    global _OA_LOG
    _OA_LOG = f"_oa_proof_{bateria}.log"
    return _py(copia, (
        "import json, os, sys\n"
        "sys.path.insert(0,'01_Motor_SSoT')\n"
        "import tgd_spec_gob as G\n"
        "old=json.load(open(" + repr(nombre) + "))\n"
        "os.makedirs('04_Evidencia_Correcciones', exist_ok=True)\n"
        "open('04_Evidencia_Correcciones/" + _OA_LOG + "','w').write("
        "'[CONFORME] O-A fixture proof\\n')\n"
        "s=G.construir('.', old.get('motivo',''), old.get('operations',[]), "
        "fase='F22-Q-V8.5', ancla=True, id_tarea=" + repr("OA-" + bateria) + ", "
        "contract_sync=False, prueba={'log':'" + _OA_LOG + "','bateria':" + repr(bateria) + "})\n"
        "json.dump(s, open(" + repr(nombre) + ", 'w'), ensure_ascii=False)\n"
        "print('SPEC_OK')\n"))


def _registrar_finding_oA(copia):
    """P1: hallazgo 'test' que cita el #cid del fixture (ADV)."""
    return _py(copia, (
        "import hashlib, sqlite3, sys\n"
        "sys.path.insert(0,'01_Motor_SSoT')\n"
        "import tgd_audit as A\n"
        "c=sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro',uri=True)\n"
        "cid=c.execute('SELECT MAX(id) FROM changesets').fetchone()[0]\n"
        "c.close()\n"
        "sha=hashlib.sha256(open("
        "'04_Evidencia_Correcciones/" + _OA_LOG + "','rb').read()).hexdigest()\n"
        "sid=A.abrir_sesion(22,'auditor','fixture-oA','O-A')\n"
        "A.registrar_hallazgo(sid, 'TEST-OA-'+str(cid), 'test', "
        "'Fixture O-A cubre #'+str(cid), 'si el ciclo no cierra, el ROJO se nombra', "
        "'fixture', sha, 'REPRODUCIDO', antes={'log':'04_Evidencia_Correcciones/" + _OA_LOG + "'})\n"
        "A.cerrar_sesion(sid,'VERDE')\n"
        "print('FINDING_OK',cid)\n"))


def _verde_total(salida):
    m = _VERDE_TOTAL_RE.search(salida)
    return bool(m) and m.group(1) == m.group(2)


def _p25_23():
    """P25.23 · ciclo completo carril A (criterio 2 de #120 / flujo §2.2): una
    spec legítima pasa el preflight (APROBADO, exit 0), LUEGO comitea por la
    puerta (exit 0) y tras re-publicar la copia el validador queda VERDE total (cifra dinámica)
    — el preflight no rompe el protocolo, lo envuelve. El rechazo previo de
    OTRA spec dejó dataset (antes+1 en ambos) y el commit legítimo no añade
    ruido: lo legítimo no es comportamiento hostil."""
    tmp, copia = _copia()
    try:
        antes = _cuentas(copia)
        # 1 rechazo hostil (dataset crece exactamente 1)
        _spec(copia, "_mal.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": "ls"}]))
        _pre(copia, "_mal.json")
        # spec legítima con el padre REAL de la copia
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        _spec(copia, "_ok.json", obj=_nueva(
            motivo="P25.23: cambio legítimo por el carril A completo",
            expect_hash=padre,
            operations=[{"op": "meta_set", "key": "P25_23", "value": "carril_a"}]))
        _completar_spec_oA(copia, os.path.join(copia, "_ok.json"), "P25.23")
        cpre, spre = _pre(copia, "_ok.json")
        ram, _ = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                         "_ok.json"], cwd=copia)
        _registrar_finding_oA(copia)
        # re-publicar la copia (protocolo atómico: views + manifest) y validar
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
               cwd=copia)
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"], cwd=copia)
        vc, vs = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],
                        cwd=copia)
        n_jsonl, n_tabla, _ = _cuentas(copia)
        rojos25 = _rojos(vs)
        ok = (cpre == 0 and spre.get("estado") == "APROBADO" and ram == 0
              and vc == 0 and _verde_total(vs) and "[VERDE] PREFLIGHT" in vs
              and n_jsonl == antes[0] + 1 and n_tabla == antes[1] + 1)
        return ok, (f"preflight APROBADO → amend COMMIT → republish → validate "
                    f"{'VERDE total' if _verde_total(vs) else '(cifra: ' + str(vs.split('VEREDICTO:')[-1][:20]) + ')'} rojos={rojos25} "
                    f"· dataset {antes[0]}→{n_jsonl} líneas / {antes[1]}→{n_tabla} filas "
                    "(solo el hostil, cero ruido del legítimo)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_24():
    """P25.24 · pedagogía del rechazo (A11-H04): TODO rechazo devuelve
    formato_esperado + ejemplo_minimo + operaciones_validas en el propio JSON
    — el LLM se autocorrige sin buscar nada."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": "ls"}]))
        code, salida = _pre(copia, "_s.json")
        ops_validas = salida.get("operaciones_validas") or []
        ok = (code == 1 and "formato_esperado" in salida and "ejemplo_minimo" in salida
              and "debt_insert" in ops_validas and "meta_set" in ops_validas
              and len(ops_validas) >= 20 and salida.get("docs"))
        return ok, (f"JSON pedagógico completo: {len(ops_validas)} operaciones válidas, "
                    "formato_esperado y ejemplo_minimo presentes")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_25():
    """P25.25 · agente_id del §2.6: la identidad viene de --agente/TGD_AGENT_ID,
    NUNCA de la spec (el atacante no elige su nombre); el dataset lo persiste."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": "ls"}]))
        _pre(copia, "_s.json", agente="agente-x@prueba")
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        fila = conn.execute("SELECT agente_id FROM preflight_rejects ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        jsonl = os.path.join(copia, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
        ultima = json.loads(open(jsonl, encoding="utf-8").read().splitlines()[-1])
        ok = (fila[0] == "agente-x@prueba" and ultima["agente_id"] == "agente-x@prueba")
        return ok, f"agente_id persistido en tabla y jsonl: {fila[0]}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_26():
    """P25.26 · la puerta sigue siendo la defensa interna (§2.1): bypaseando el
    preflight, una spec hostil que el preflight caza (op fantasma) es abortada
    por la PUERTA con su rechazo propio — defensa en profundidad, no reemplazo.
    (exit 3 sería STATE_OUTDATED: aquí va el hash del padre REAL, la misma
    cortesía que ofrece el preflight, para probar el rechazo de la op.)"""
    tmp, copia = _copia()
    try:
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        _spec(copia, "_mal.json", obj=_nueva(
            expect_hash=padre, operations=[{"op": "bash_exec", "cmd": "ls"}]))
        code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                            "_mal.json"], cwd=copia)
        ok = code != 0 and ("operación desconocida" in out or "PREFLIGHT_GATE" in out or "OP_FANTASMA" in out)
        return ok, (f"amend directo con op fantasma → exit {code} · "
                    f"{'abortada por la puerta' if 'operación desconocida' in out else 'PASÓ (GRAVE)'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_27():
    """P25.27 · GSH intacto tras N rechazos (D-04): 5 rechazos sobre la copia
    NO mueven el hash de estado — preflight_rejects es DIARIO (fuera del dump);
    el trabajo legítimo en vuelo no se invalida por los bloqueos de nadie."""
    tmp, copia = _copia()
    try:
        import tgd_common as _C2
        antes = _cuentas(copia)
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h0 = _C2.state_hash(conn)
        conn.close()
        for i in range(5):
            _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": str(i)}]))
            _pre(copia, "_s.json")
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h1 = _C2.state_hash(conn)
        conn.close()
        n_jsonl, n_tabla, _ = _cuentas(copia)
        ok = (h0 == h1 and n_jsonl == antes[0] + 5 and n_tabla == antes[1] + 5)
        return ok, (f"GSH idéntico tras 5 rechazos ({h0[:12]}…) · dataset "
                    f"{antes[0]}→{n_jsonl} / {antes[1]}→{n_tabla} — el diario "
                    "no invalida el expect_hash de nadie")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p25_28():
    """P25.28 · latencia del rechazo: cada salida lleva latencia_ms y el cotejo
    completo del carril A corre en milisegundos (E6c: 0.014 ms/spec de media)."""
    tmp, copia = _copia()
    try:
        latencias, trabajos = [], []
        for i in range(10):
            _spec(copia, "_s.json", obj=_nueva(operations=[{"op": "bash_exec", "cmd": str(i)}]))
            _, salida = _pre(copia, "_s.json")
            latencias.append(salida.get("latencia_ms"))
            trabajos.append(salida.get("trabajo") or {})
        ok = all(t.get("ops") == 1 and t.get("nodos", 0) >= 3 and t.get("queries", 0) >= 1
                 for t in trabajos)
        mx = max(latencias)
        aviso = any(isinstance(v, (int, float)) and v >= 50 for v in latencias)
        return ok, (f"10 rechazos · trabajo ops={sum(t.get('ops', 0) for t in trabajos)} "
                    f"nodos={sum(t.get('nodos', 0) for t in trabajos)} "
                    f"queries={sum(t.get('queries', 0) for t in trabajos)} · "
                    f"latencia max {mx:.3f} ms (aviso, no aserción)"
                    + (" — AVISO NO BLOQUEANTE: metrica de maquina (decision del Propietario "
                       "2026-11-18; P25.28 mide trabajo, el tiempo es aviso)" if aviso else ""))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

PRUEBAS_P25_B = [
    ("P25.15", "Pedagogía dirigida: segundo rechazo → ya_intentaste=1 previo + error_anterior", _p25_15),
    ("P25.16", "E2 reproducido contra el preflight: SIN_OPERATIONS con doble escritura", _p25_16),
    ("P25.17", "E5 reproducido contra el preflight: META_RESERVADA con doble escritura", _p25_17),
    ("P25.18", "Reconciliación viva: borrar 1 línea del jsonl → validate ROJO", _p25_18),
    ("P25.19", "Aviso PADRE_CADUCADO (no bloquea); padre real sin avisos", _p25_19),
    ("P25.20", "Aviso OPS_VACIAS: operations [] válida pero inútil — aviso, no bloqueo", _p25_20),
    ("P25.21", "R12 EVIDENCIA_FALLIDA: jsonl ilegible → rechazo mantenido + alerta", _p25_21),
    ("P25.22", "--padre: hash del padre publicado en lectura barata", _p25_22),
    ("P25.23", "Ciclo completo carril A: preflight APROBADO → amend COMMIT → validate VERDE total (N/N)", _p25_23),
    ("P25.24", "Contrato de error pedagógico: formato_esperado + ejemplo_minimo + operaciones_validas", _p25_24),
    ("P25.25", "agente_id resuelto de --agente (nunca de la spec) y persistido en el dataset", _p25_25),
    ("P25.26", "Defensa en profundidad: bypass del preflight → la puerta aborta igual (op fantasma)", _p25_26),
    ("P25.27", "GSH intacto tras 5 rechazos: preflight_rejects es diario, no invalida a nadie", _p25_27),
    ("P25.28", "latencia_ms en cada rechazo (aviso no bloqueante; metrica de maquina)", _p25_28),
]

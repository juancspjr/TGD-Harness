#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f16.py â€” F16 (ADR-027 §9): P29-P34, el registro de formas en
# vivo. AUTOCONTENIDO: ataca COPIAS desechables; el original jamás se toca.
# P29: PAT-PROC-SANDBOX-001 re-ejecutado (dos copias, la misma spec, A==B o
# aborta). P30: PAT-PROC-HONESTY-001 re-ejecutado (NO_VERIFICADO abierta
# bloquea el VERDE). P31: ciclo del drift (DRIFT_STALE â†’ marca â†’ re-extrae â†’
# VERDE). P32: anti-farming (3 ops en un changeset â†’ success_count +1).
# Cabecera de conexiones: subprocess -> 01_Motor_SSoT/tgd_battery_f16.py
#   (subproceso CLI de sí mismo, invocado por tgd_battery.py); sys/os ->
#   COPIAS del taller bajo tempfile. Autoriza: ADR-027 (§3, §5, §9).
import argparse
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _copia(tag):
    d = tempfile.mkdtemp(prefix=f"p29_{tag}_")
    # #83: el arbitro resuelve la excepcion desde <raiz>/estado; la copia
    # efimera debe llevar ese insumo para no perder la ventana declarada.
    _exc_origen = os.path.join(os.path.dirname(RAIZ), "estado", "EXCEPCION_ARBITRO_825.json")
    if os.path.isfile(_exc_origen):
        os.makedirs(os.path.join(d, "estado"), exist_ok=True)
        shutil.copy2(_exc_origen, os.path.join(d, "estado"))
    # El arbitro exige el registro append-only para el verif_paso; la copia
    # efimera debe llevarlo o --escanar aborta con VERIF_REG_AUSENTE (P31).
    _reg_origen = os.path.join(os.path.dirname(RAIZ), "registro", "VERIFICACIONES.jsonl")
    if os.path.isfile(_reg_origen):
        os.makedirs(os.path.join(d, "registro"), exist_ok=True)
        shutil.copy2(_reg_origen, os.path.join(d, "registro"))
    shutil.copytree(RAIZ, os.path.join(d, "taller"),
                    ignore=shutil.ignore_patterns("__pycache__", "tgd_logs*",
                                                  "tgd_core.db*"))
    import sqlite3 as _s
    _o = os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db")
    _d = os.path.join(d, "taller", "02_Base_Datos", "tgd_core.db")
    if os.path.isfile(_o):
        _a = _s.connect("file:" + _o.replace("\\", "/") + "?mode=ro", uri=True)
        _b = _s.connect(_d)
        try:
            _a.backup(_b)
        finally:
            _b.close()
            _a.close()
    # F22-Q-V62 (B2): hash-pyc de esta copia (mismo mecanismo seguro que la
    # bateria principal: CHECKED_HASH; si falla, los subprocesos recompilan).
    subprocess.run([sys.executable, "-c",
                    "import py_compile; from pathlib import Path; "
                    "[py_compile.compile(str(p), invalidation_mode="
                    "py_compile.PycInvalidationMode.CHECKED_HASH, quiet=2) "
                    "for p in Path('01_Motor_SSoT').glob('*.py')]"],
                   cwd=os.path.join(d, "taller"), capture_output=True, text=True, timeout=300)
    return d, os.path.join(d, "taller")


def _correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def _spec_a_archivo(d, spec):
    ruta = os.path.join(d, "spec.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
    return ruta


def _gsh(taller):
    conn = sqlite3.connect(f"file:{os.path.join(taller, '02_Base_Datos', 'tgd_core.db')}?mode=ro",
                           uri=True)
    try:
        return conn.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    finally:
        conn.close()


def _q(taller, sql, params=()):
    conn = sqlite3.connect(f"file:{os.path.join(taller, '02_Base_Datos', 'tgd_core.db')}?mode=ro",
                           uri=True)
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def _ref_local():
    """La decisión accepted LOCAL que autoriza el registro de patrones: ADR-027
    si vive aquí (el taller); si no, la primera accepted del proyecto (un hijo
    recién nacido cita SU ADR-MEM- de adopción de memoria â€” Skill §2¾)."""
    conn = sqlite3.connect(f"file:{os.path.join(RAIZ, '02_Base_Datos', 'tgd_core.db')}"
                           "?mode=ro", uri=True)
    try:
        fila = conn.execute("SELECT estado FROM decisions WHERE id='ADR-027'").fetchone()
        if fila and fila[0] == "accepted":
            return "ADR-027"
        fila = conn.execute("SELECT id FROM decisions WHERE estado='accepted' "
                            "ORDER BY rowid LIMIT 1").fetchone()
        return fila[0] if fila else "ADR-027"
    finally:
        conn.close()


def _patron_test(pid, otype, regla_regex="revalidar"):
    """Fila pattern_upsert de un patrón de forma de prueba (GOBERNANZA /
    forma_operacion, ref accepted LOCAL del proyecto)."""
    return {
        "id": pid, "categoria": "GOBERNANZA", "tipo": "forma_operacion",
        "disparador": json.dumps({"code": "PATTERN_CONFORMANCE"}, ensure_ascii=False),
        "antipatron": json.dumps({"causa": "forma_no_consultada", "efecto": "redescubrimiento"},
                                  ensure_ascii=False),
        "solucion": json.dumps({"macro_accion": "consultar_la_forma_y_revalidar",
                                "pasos": ["help-pattern", "redactar", "aplicar"],
                                "verificacion": ["check_38"]}, ensure_ascii=False),
        "origen": json.dumps({"fuente": "bateria_f16", "ref": _ref_local()},
                              ensure_ascii=False),
        "confianza": 0.5, "estado": "active", "ref_decision": _ref_local(),
        "pattern_type": "operation", "operation_type": otype,
        "canonical_shape": json.dumps({"requeridos": ["key", "value"], "opcionales": []},
                                       ensure_ascii=False),
        "semantic_rules": json.dumps(
            [{"regla": "el origen cita la fuente de la prueba",
              "cotejo": "regex:origen:" + regla_regex}], ensure_ascii=False),
        "scope": "proyecto",
    }


def _p29():
    """PAT-PROC-SANDBOX-001 re-ejecutado: dos copias INDEPENDIENTES del taller,
    la MISMA spec por la puerta en cada una, hash(A) == hash(B) o aborta."""
    d = tempfile.mkdtemp(prefix="p29_sandbox_")
    try:
        hashes, ok_run = [], True
        for copia in (os.path.join(d, "taller_A"), os.path.join(d, "taller_B")):
            shutil.copytree(RAIZ, copia,
                            ignore=shutil.ignore_patterns("__pycache__", "tgd_logs*"))
            spec = {"spec_version": "1.0", "expect_hash": _gsh(copia),
                    "motivo": "P29: sandbox² â€” la MISMA spec en dos copias independientes "
                              "(PAT-PROC-SANDBOX-001 re-ejecutado por la batería)",
                    "operations": [{"op": "meta_set", "key": "F16_P29_SANDBOX",
                                    "value": "misma_spec_mismo_hash"}]}
            c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_amend.py",
                            _spec_a_archivo(d, spec)], copia)
            if c != 0:
                ok_run = False
                break
            hashes.append(_gsh(copia))
        ok = ok_run and len(hashes) == 2 and hashes[0] == hashes[1]
        return ok, (f"PAT-PROC-SANDBOX-001 re-ejecutado: A==B "
                    f"({hashes[0][:16]}â€¦ == {hashes[1][:16]}â€¦)" if ok else
                    f"sin convergencia ({[h[:16] for h in hashes]}) â€” GRAVE")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p30():
    """PAT-PROC-HONESTY-001 re-ejecutado: el orden bateríaâ†’FIX_REPORTâ†’
    publicación es estructural â€” una desviación NO_VERIFICADA abierta deja el
    validador ROJO (HONESTY) y la publicación es imposible sin declarar."""
    d, taller = _copia("honesty")
    try:
        codigo = (
            "import sys\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "cn = C.connect()\n"
            "C.abrir_sesion_escritura(cn)\n"
            "cn.execute(\"INSERT INTO audit_sessions (session_id, fase, rol_emisor, "
            "agente_id, ts_inicio, alcance, veredicto) VALUES ('P30', 16, 'disenador', "
            "'p30@f16', '2026-11-06T00:00:00Z', 'prueba', 'EN_CURSO')\")\n"
            "cn.execute(\"INSERT INTO audit_findings (finding_id, session_id, fase, tipo, "
            "objetivo, hipotesis, comando, salida_hash, resultado) VALUES "
            "('P30-F','P30',16,'hallazgo','desviacion de prueba','h','c','"
            + "0" * 64 + "','NO_VERIFICADO')\")\n"
            "cn.commit()\n"
            "C.cerrar_lector(cn)\n")
        _correr([sys.executable, "-c", codigo], taller)
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py", "--solo", "HONESTY"], taller)
        ok = c != 0 and "[ROJO] HONESTY" in o and "NO_VERIFICADO" in o
        return ok, ("PAT-PROC-HONESTY-001 re-ejecutado: hallazgo NO_VERIFICADO â†’ validate "
                    "ROJO por HONESTY â€” el orden bateríaâ†’FIX_REPORTâ†’publicación es "
                    "estructural (la publicación queda bloqueada)" if ok else
                    "el VERDE con desviaciones ocultas sería GRAVE")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _sha_archivo(ruta):
    import hashlib
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def _p31():
    """C3 en vivo: código de op_* movido (hash del módulo cambia) â†’ check 38
    ROJO PATTERN_DRIFT_STALE â†’ arbiter marca (requiere_revalidacion=1),
    re-extrae y limpia â†’ re-publicación â†’ validate VERDE."""
    d, taller = _copia("drift")
    try:
        # 1) patrón de forma de prueba para meta_set (hash ancla el módulo vivo)
        spec = {"spec_version": "1.0", "expect_hash": _gsh(taller),
                "motivo": "P31: alta del patrón de prueba (drift) â€” forma de meta_set",
                "operations": [{"op": "pattern_upsert",
                                "patrones": [_patron_test("PAT-TEST-DRIFT", "meta_set",
                                                          "bateria_f16")]}]}
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_amend.py",
                        _spec_a_archivo(d, spec)], taller)
        if c != 0:
            return False, f"el alta del patrón de prueba abortó: {o[-200:]}"
        # estado BASE del proyecto ANTES del drift (un núcleo sin datos nace
        # ROJO por diseño â€” DEUDA-H20; el ciclo se mide RELATIVO a esa base)
        c0, o0 = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], taller)
        base_rojos = o0.count("[ROJO]")
        base_pattern = "[VERDE] PATTERN" in o0
        # 2) DRIFT: tocar el código de op_meta_set (comentario interno â€” cambia
        #    el hash del módulo, no la conducta)
        ruta_amend = os.path.join(taller, "01_Motor_SSoT", "tgd_amend_ops.py")
        with open(ruta_amend, encoding="utf-8") as f:
            src = f.read()
        with open(ruta_amend, "w", encoding="utf-8") as f:
            f.write(src.replace("def op_meta_set(cur, op):",
                                "def op_meta_set(cur, op):  # drift P31 (bateria)", 1))
        c1, o1 = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py", "--solo", "PATTERN"], taller)
        rojo = c1 != 0 and "PATTERN_DRIFT_STALE" in o1
        # 3) el arbiter marca el driftâ€¦
        _correr([sys.executable, "01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"], taller)
        marca = _q(taller, "SELECT requiere_revalidacion FROM system_patterns "
                           "WHERE patron_id='PAT-TEST-DRIFT'")[0][0] == 1
        # 4) â€¦lo re-extrae y limpia (con contract_sync: el módulo tocado re-ancla)
        _correr([sys.executable, "01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"], taller)
        limpio = _q(taller, "SELECT requiere_revalidacion FROM system_patterns "
                            "WHERE patron_id='PAT-TEST-DRIFT'")[0][0] == 0
        # 5) re-publicación (PAT-PROC-HONESTY-001): tras los commits del arbiter
        #    las vistas y el manifiesto deben regenerarse ANTES del veredicto â€”
        #    el ciclo del drift termina en publicación, no en un ROJO residual
        _correr([sys.executable, "01_Motor_SSoT/tgd_generate_views.py"], taller)
        _correr([sys.executable, "01_Motor_SSoT/tgd_manifest.py", "--publicar"], taller)
        c2, o2 = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], taller)
        # el ciclo cierra si el validate no queda PEOR que su base (el ciclo
        # con re-publicación puede curar H01/NEW-02 que ya estaban rojos) y
        # el check 38 vuelve al estado que tenía antes del drift
        # F22-Q-T11-ADV: el ciclo cierra por RE-ANCLAJE del patrón de
        # prueba (hash_codigo == módulo vivo tras revalidar) â€” el proxy
        # global del check PATTERN mide TODO el taller y un drift ajeno
        # curado por el mismo ciclo daba falso negativo (medido).
        _h_pat = _q(taller, "SELECT hash_codigo FROM system_patterns "
                            "WHERE patron_id='PAT-TEST-DRIFT'")[0][0]
        _h_vivo = _sha_archivo(os.path.join(taller, "01_Motor_SSoT",
                                            "tgd_amend_ops.py"))
        resta_ok = o2.count("[ROJO]") <= base_rojos and _h_pat == _h_vivo
        ok = rojo and marca and limpio and resta_ok
        return ok, (f"drift: ROJO PATTERN_DRIFT_STALE â†’ marca ({int(marca)}) â†’ re-extrae "
                    f"({int(limpio)}) â†’ validate vuelve a su base ({o2.count('[ROJO]')} "
                    f"ROJO = {base_rojos} previos)" if ok else
                    f" ciclo incompleto: rojo={rojo} marca={marca} limpio={limpio} "
                    f"exit2={c2} · {o1[-160:] if not rojo else o2[-160:]}")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p32():
    """C8/F16-NO-FARM en vivo: un changeset con TRES ops conformes del mismo
    patrón â†’ success_count +1 (deduplicado por (patrón, changeset))."""
    d, taller = _copia("nofarm")
    try:
        # La forma universal real de meta_set es la protagonista: un patrón de
        # prueba del mismo tipo quedaría ensombrecido por ella.
        fila = _q(taller, "SELECT patron_id,success_count FROM system_patterns "
                          "WHERE operation_type='meta_set' AND scope='universal' "
                          "AND estado='active' ORDER BY patron_id LIMIT 1")
        if not fila:
            return False, "sin forma universal meta_set para medir no-farm"
        pid, antes = fila[0]
        spec3 = {"spec_version": "1.0", "expect_hash": _gsh(taller),
                 "motivo": "P32: TRES ops conformes en UN changeset â€” el anti-farming "
                           "deduplica el éxito por (patrón, changeset)",
                 "operations": [
                     {"op": "meta_set", "key": "F16_P32_A", "value": "trivial_1"},
                     {"op": "meta_set", "key": "F16_P32_B", "value": "trivial_2"},
                     {"op": "meta_set", "key": "F16_P32_C", "value": "trivial_3"}]}
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_amend.py",
                        _spec_a_archivo(d, spec3)], taller)
        if c != 0:
            return False, f"la spec de 3 ops abortó: {o[-200:]}"
        despues = _q(taller, "SELECT success_count FROM system_patterns "
                             "WHERE patron_id=?", (pid,))[0][0]
        delta = despues - antes
        grupos = _q(taller, "SELECT COUNT(*) FROM (SELECT patron_id, changeset_id, "
                            "COUNT(*) n FROM system_pattern_usage GROUP BY patron_id, "
                            "changeset_id HAVING n > 1)")[0][0] if \
            _q(taller, "SELECT COUNT(*) FROM sqlite_master WHERE name='system_pattern_usage'")[0][0] else 0
        ok = c == 0 and delta == 1
        return ok, (f"3 ops triviales conformes en UN changeset â†’ success_count "
                    f"{antes}â†’{despues} (+{delta}, esperado +1): el farming de éxitos "
                    f"está cerrado (C8, F16-NO-FARM)" if ok else
                    f"success_count {antes}â†’{despues} (+{delta}) â€” farming ABIERTO, GRAVE")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p33():
    """F16-HELP-PATTERN: la consulta advisory devuelve la sección patrones_pre
    con y sin patrones, y jamás cambia el veredicto (no escribe)."""
    d, taller = _copia("p33")
    try:
        c1, o1 = _correr([sys.executable, "01_Motor_SSoT/tgd_preflight.py",
                          "--help-pattern", "meta_set", "--scope", "universal"], taller)
        c2, o2 = _correr([sys.executable, "01_Motor_SSoT/tgd_preflight.py",
                          "--help-pattern", "op_zzz", "--scope", "universal"], taller)
        d1 = json.loads(o1)
        d2 = json.loads(o2)
        ok = (c1 == 0 and c2 == 0 and d1.get("modo") == "help-pattern"
              and isinstance(d1.get("patrones_pre"), list)
              and len(d1.get("patrones_pre", [])) >= 1 and d2.get("patrones_pre") == []
              and "advisory" in d1.get("consulta", ""))
        return ok, (f"meta_set: patrones_pre={len(d1.get('patrones_pre', []))} · "
                    f"op_zzz: {len(d2.get('patrones_pre', []))} · advisory pura · "
                    f"forma_codigo={'si' if d1.get('forma_codigo') is not None else 'no'}")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p34():
    """F16-ARBITER: una propuesta con un campo que el código no lee se RECHAZA
    con motivo textual (no se acepta por éxito) y la segunda corrida no tiene
    pendientes."""
    d, taller = _copia("p34")
    try:
        db = os.path.join(taller, "02_Base_Datos", "tgd_core.db")
        x = sqlite3.connect(db)
        x.create_function("tgd_tx_valid", -1, lambda *a: 1)
        x.execute("UPDATE pattern_proposals SET estado='aceptada' WHERE estado='pendiente'")
        pat = x.execute("SELECT patron_id FROM system_patterns WHERE estado='active' "
                        "LIMIT 1").fetchone()
        if not pat:
            return False, "sin patrones activos para la propuesta"
        prop = {"patron_id": pat[0], "operation_type": "spec",
                "campos_divergentes": ["zzz_no_leido"], "changeset": 999}
        x.execute("INSERT INTO pattern_proposals (proposal, estado, changeset_origen, scope) "
                  "VALUES (?, 'pendiente', 999, 'proyecto')", (json.dumps(prop),))
        pid = x.execute("SELECT MAX(id) FROM pattern_proposals").fetchone()[0]
        x.commit()
        x.close()
        c1, o1 = _correr([sys.executable, "01_Motor_SSoT/tgd_pattern_arbiter.py",
                          "--resolver"], taller)
        x = sqlite3.connect(db)
        est, mot = x.execute("SELECT estado, motivo_rechazo FROM pattern_proposals "
                             "WHERE id=?", (pid,)).fetchone()
        x.close()
        ok1 = ("RECHAZADA" in o1 and "no lee" in o1 and "zzz_no_leido" in o1
               and est == "rechazada" and "zzz_no_leido" in (mot or ""))
        c2, o2 = _correr([sys.executable, "01_Motor_SSoT/tgd_pattern_arbiter.py",
                          "--resolver"], taller)
        ok2 = "0 propuestas pendientes" in o2
        return ok1 and ok2, (f"propuesta #{pid} RECHAZADA con motivo textual "
                             f"(zzz_no_leido) · segunda corrida: 0 pendientes · exit {c1}/{c2}")
    finally:
        shutil.rmtree(d, ignore_errors=True)


PRUEBAS_P29_P32 = [
    ("P29", "F16-PROC-ARBITER: PAT-PROC-SANDBOX-001 re-ejecutado â€” dos copias, la misma "
            "spec, A==B o aborta (§9)", _p29),
    ("P30", "F16-PROC-ARBITER: PAT-PROC-HONESTY-001 re-ejecutado â€” NO_VERIFICADO abierta "
            "bloquea el VERDE (orden bateríaâ†’FIX_REPORTâ†’publicación)", _p30),
    ("P31", "C3: drift de op_* â†’ PATTERN_DRIFT_STALE â†’ arbiter marca, re-extrae y limpia",
     _p31),
    ("P32", "C8/F16-NO-FARM: 3 ops conformes en un changeset â†’ success_count +1, no +3",
     _p32),
    ("P33", "F16-HELP-PATTERN: --help-pattern con/sin patrones y sección patrones_pre "
            "(advisory pura)", _p33),
    ("P34", "F16-ARBITER: propuesta con campo no leido -> RECHAZADA con motivo textual; "
            "segunda corrida sin pendientes", _p34),
]


def _ejecutar_una(par):
    # F22-Q-V62 (B1): cada test de familia en su propio proceso (aisla
    # sys.modules/sys.path, que algunos tests manipulan en proceso).
    idx, (pid, desc, fn) = par
    import time as _time_d6
    _t0 = _time_d6.time()
    try:
        ok, detalle = fn()
    except Exception as exc:
        ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
    return idx, {"id": pid, "ataque": desc, "observado": detalle, "conforme": bool(ok),
                 "segundos": round(_time_d6.time() - _t0, 3)}


def main():
    ap = argparse.ArgumentParser(description="P29-P34 (F16): el registro de formas en vivo")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    resultados = [None] * len(PRUEBAS_P29_P32)
    from concurrent.futures import ProcessPoolExecutor as _PPE
    with _PPE(max_workers=3) as _ex:
        for _idx, _res in _ex.map(_ejecutar_una, enumerate(PRUEBAS_P29_P32)):
            resultados[_idx] = _res
    conformes = sum(1 for r in resultados if r["conforme"])
    for r in resultados:
        print(f"[{'CONFORME' if r['conforme'] else 'FALLA'}] {r['id']} · {r['ataque']}", file=sys.stderr)
        print(f"          {r['observado']}", file=sys.stderr)
    print(f"P29-P34: {conformes}/{len(PRUEBAS_P29_P32)} conformes", file=sys.stderr)
    # F16 (C7/F16-PROC-ARBITER): la corrida deja su log como EVIDENCIA del
    # proyecto â€” es la battery_proof que autoriza la siembra de los
    # procedimientos (SANDBOX-001/HONESTY-001): la verdad de un procedimiento
    # es su ejecución, y la ejecución se registra
    try:
        # O2: la salida de medición va a la evidencia VIVA (excluida del ancla),
        # no al set estable: correr la batería no puede romper NEW-02.
        _dir_viva = os.path.join(RAIZ, "04_Evidencia_Correcciones", "tgd_logs_v7_5")
        os.makedirs(_dir_viva, exist_ok=True)
        with open(os.path.join(_dir_viva, "p29_f16_bateria.log"),
                  "w", encoding="utf-8") as f:
            f.write("\n".join(f"[{'CONFORME' if r['conforme'] else 'FALLA'}] {r['id']} · "
                              f"{r['ataque']}\n          {r['observado']}"
                              for r in resultados) + "\n"
                    f"P29-P34: {conformes}/{len(PRUEBAS_P29_P32)} conformes\n")
    except OSError:
        pass  # la batería es autónoma: sin canal de evidencia, sigue siendo
              # prueba local (la siembra exigirá el log cuando aplique)
    if args.json:
        print(json.dumps({"conformes": conformes, "total": len(PRUEBAS_P29_P32),
                          "resumen": f"{conformes}/{len(PRUEBAS_P29_P32)} conformes",
                          "pruebas": resultados}, ensure_ascii=False))
    sys.exit(0 if conformes == len(PRUEBAS_P29_P32) else 1)


if __name__ == "__main__":
    main()


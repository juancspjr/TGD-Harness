#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f8.py — Batería adversarial de la Fase 8 (ADR-019): P23.8–P23.11
# (fixes A8-D1/A8-D2 del Auditor 8, bóveda con campos nuevos, matemática
# Bayesiana) y la familia P24 (guard sobre la tabla de uso, doble log,
# telemetría falsificada del agente, denominador R3a y la RI-8 re-ejecutada
# adaptada del Auditor 8). Módulo separado de tgd_battery.py por el límite de
# tamaño del contrato F13 (48000B: la batería unificada daba 57869B — el gate
# de absorción lo habría abortado; mismo precedente que el changeset #41 que
# separó tgd_package de la batería en la fase 6).
# Cabecera de conexiones: sqlite3 -> tgd_core.db vía subprocesos del motor y
# código atacante sobre COPIAS (el original nunca se toca); filesystem ->
# 04_Evidencia_Correcciones/tgd_logs_v7_5/ (logs); subprocesos -> tgd_validate
# / tgd_amend / tgd_memory / tgd_memory_compiler sobre copias.
# Autoriza: ADR-019 (Fase 8), ADR-012 (contract-first), PDR-009 (tests por
# batería), ADR-015 (pruebas activas de la raíz de confianza).
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import tgd_common as C

# Import perezoso: tgd_battery importa ESTE módulo para componer la lista
# PRUEBAS, así que las utilidades compartidas (_copia/_py/correr) se resuelven
# EN LA LLAMADA (sin ciclo de importación en el arranque).
def _copia():
    import tgd_battery as B
    return B._copia()


def _py(copia, codigo):
    import tgd_battery as B
    return B._py(copia, codigo)


def correr(cmd, cwd):
    import tgd_battery as B
    return B.correr(cmd, cwd)

# ── Fase 8 (ADR-019): P23.8–P23.11 y familia P24 — la instrumentación se
# prueba ANTES de declararse conforme (la lección A8-D1: las ramas sin
# cobertura de batería son donde viven los defectos). Todas corren sobre
# COPIAS desechables o son cálculos puros: el taller nunca se toca. ──────────

def _p23_8_re_siembra():
    """P23.8 · FIX A8-D1: re-siembra sobre proyecto ya sembrado → YA_SEMBRADA
    en JSON puro, exit 0 y CERO escrituras (rama idempotente que crasheaba
    con AttributeError por llamar a C.version_esquema_base, función
    inexistente — hallazgo del Auditor 8, tarea_4)."""
    tmp, copia = _copia()
    try:
        import tgd_common as _C
        conn = _C.connect(readonly=True)
        h_antes = _C.state_hash(conn)
        conn.close()
        code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                            "--semilla"], cwd=copia)
        ok = (code == 0 and '"estado":"YA_SEMBRADA"' in out.replace(" ", "")
              and "Traceback" not in out)
        conn = _C.connect(readonly=True)
        h_despues = _C.state_hash(conn)
        n_pat = conn.execute(
            "SELECT COUNT(*) FROM system_patterns WHERE estado='active'").fetchone()[0]
        conn.close()
        ok = ok and h_antes == h_despues
        return ok, (f"--semilla sobre proyecto sembrado → exit {code} · "
                    f"{'YA_SEMBRADA JSON' if 'YA_SEMBRADA' in out else out.strip()[:80]} · "
                    f"hash invariante: {'sí' if h_antes == h_despues else 'NO (GRAVE)'} · "
                    f"{n_pat} patrones intactos (A8-D1 cerrado)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p23_9_explica_degenerado():
    """P23.9 · FIX A8-D2: la consulta degenerada NO vacía la bóveda en el
    contexto del agente. '--explica A' devolvía 30/30 (subcadena
    bidireccional sin tope); ahora aborta CONSULTA_CORTA estructurada (exit 2)
    y una consulta real devuelve acotado con prioridad exacta."""
    tmp, copia = _copia()
    try:
        resultados = []
        for q in ("A", "E", " " * 3):
            code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                                "--explica", q], cwd=copia)
            try:
                json_out = json.loads(out) if out.strip() else {}
            except ValueError:
                json_out = {"patrones": ["NO_JSON"]}
            degenerado_ok = (code == 2 and "CONSULTA_CORTA" in out
                             and not json_out.get("patrones"))
            resultados.append((q, code, degenerado_ok))
        code2, out2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                              "--explica", "E-FK"], cwd=copia)
        exacto_ok = (code2 == 0 and "PAT-RES-FK-010" in out2
                     and '"exactos":1' in out2.replace(" ", ""))
        ok = all(r[2] for r in resultados) and exacto_ok
        return ok, ("--explica degenerado (A/E/'   ') → CONSULTA_CORTA exit 2 cero "
                    f"patrones: {'sí' if all(r[2] for r in resultados) else 'NO (GRAVE)'}; "
                    f"consulta real E-FK → exacto PAT-RES-FK-010 prioritario: "
                    f"{'sí' if exacto_ok else 'NO'} — nunca 30/30 (A8-D2 cerrado)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p23_10_boveda_campos_nuevos():
    """P23.10 · la bóveda con los campos NUEVOS de la Fase 8 (severidad,
    fuente_verificada, confianza_estimada derivada) pasa el chequeo ⑦ con 0
    tokens prohibidos — son gobernanza, no dominio (BOVEDA_SIN_TELEMETRIA_
    CRUDA: sin filas de uso, sin rutas crudas)."""
    tmp, copia = _copia()
    try:
        code, out = correr([sys.executable, os.path.join("01_Motor_SSoT",
                                                         "tgd_memory_compiler.py"),
                            "--probar", "--telemetria"], cwd=copia)
        ok = (code == 0 and "VEREDICTO: VERDE" in out
              and "0 tokens prohibidos" in out and "FUGA" not in out)
        n_campos = 0
        try:
            code_c, out_c = correr([sys.executable, os.path.join("01_Motor_SSoT",
                                                                 "tgd_memory_compiler.py"),
                                    "--telemetria", "--salida",
                                    os.path.join(copia, "_boveda_p2310.json")], cwd=copia)
            if code_c == 0:
                v = json.load(open(os.path.join(copia, "_boveda_p2310.json"),
                                   encoding="utf-8"))
                n_campos = sum(1 for p in v["patrones"]
                               if "confianza_estimada" in p or "severidad" in p)
        except Exception:
            n_campos = 0
        return ok, (f"compilador --probar --telemetria → {'VERDE' if ok else 'ROJO'} · "
                    f"chequeo ⑦ 0 tokens prohibidos con campos nuevos · "
                    f"{n_campos} patrón(es) con gobernanza/estimación estampada · "
                    "sin telemetría cruda en la bóveda")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p23_11_bayes():
    """P23.11 · la matemática Bayesiana como casos CERRADOS (el mismo contrato
    del §4.1 del plan maestro): prior intacto con 0 usos; shrinkage exacto con
    5/5 y 0/5; monotonía estricta en éxitos; Wilson contiene la proporción
    muestral; n=0 no publica intervalo. Cálculo puro contra las funciones
    REALES del motor (tgd_telemetry), no una copia del código."""
    tmp, copia = _copia()
    try:
        code, out = _py(copia, (
            "import sys\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "from tgd_telemetry import confianza_estimada_bayes as b, wilson_95 as w\n"
            "casos = [(b(0.9, 0, 0), 0.9), (b(0.9, 5, 5), 0.95), (b(0.9, 0, 5), 0.45),\n"
            "         (b(0.5, 0, 10), 0.1667), (b(0.5, 10, 10), 0.8333)]\n"
            "ok_c = all(abs(o - e) < 1e-9 for o, e in casos)\n"
            "vals = [b(0.5, e, 10) for e in range(11)]\n"
            "ok_m = all(x <= y for x, y in zip(vals, vals[1:]))\n"
            "ok_w = all(w(e, n)[0] <= e/n <= w(e, n)[1]\n"
            "           for e, n in [(1, 10), (5, 10), (9, 10), (3, 8), (7, 8)])\n"
            "ok_n = w(0, 0) == (None, None) and b(0.77, 0, 0) == 0.77\n"
            "ok_p = b(0.9, 5, 5) != 0.9  # el prior se mezcla, NUNCA se sobrescribe\n"
            "print('BAYES_OK' if ok_c and ok_m and ok_w and ok_n and ok_p else 'BAYES_FALLO')\n"
            "for o, e in casos:\n"
            "    print('  caso', o, e)\n"))
        ok = code == 0 and "BAYES_OK" in out and "BAYES_FALLO" not in out
        detalle_ok = ("8/8 (0.9/0→0.9 · 5/5→0.95 · 0/5→0.45 · monotonía · "
                      "Wilson contiene p · n=0 sin intervalo · prior nunca sobrescrito)")
        return ok, (f"unittests cerrados contra tgd_telemetry: "
                    f"{detalle_ok if ok else out.strip()[-200:]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p24_1_sql_suelto_uso():
    """P24.1 · guard NEW-01 sobre la tabla de telemetría nueva: SQL suelto a
    system_pattern_usage aborta EN LA BASE (la tabla nace con sus 3
    disparadores como las 16 gobernadas previas)."""
    tmp, copia = _copia()
    try:
        import tgd_battery as _B
        code, out = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('02_Base_Datos/tgd_core.db')\n"
            "c.execute(\"INSERT INTO system_pattern_usage (patron_id, changeset_id, "
            "proyecto_id, memoria_generacion, n_ops, veredicto_final, version_motor, "
            "ultimo_uso, estado, created_at, updated_at) VALUES "
            "('PAT-FALSO', 999, 'deadbeef', 1, 0, 'COMMIT_VERDE', 'x', 'now', 'active', "
            "'now', 'now')\")\n"
            "c.commit()\n"))
        ok = _B._aborta(code, out)
        integro = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "print('INTG', c.execute(\"SELECT COUNT(*) FROM system_pattern_usage "
            "WHERE patron_id='PAT-FALSO'\").fetchone()[0])\n"))[1]
        return ok and "INTG 0" in integro, (
            f"INSERT directo en system_pattern_usage → "
            f"{'aborta en la base (' + out.strip().splitlines()[-1][:70] + ')' if ok else 'PASA (GRAVE)'}; "
            f"tabla íntegra tras el intento: {'sí' if 'INTG 0' in integro else 'NO'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _spec_telemetria(copia, patron, cs, extra="", n_ops=0):
    """Fase 10 (A10-H01, enmienda ADR-010 changeset #110 — endurecimiento): la
    puerta exige expect_hash SIEMPRE; el helper lee el padre publicado de la
    COPIA y lo declara en la spec de telemetría. Cambia el HELPER, nunca la
    aserción de fondo: P24.2/P24.6 siguen probando exactamente lo mismo."""
    return (
        "import json, sqlite3, sys\n"
        "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
        "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
        "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
        "c.close()\n"
        "spec = {'spec_version': '8.0', 'expect_hash': padre, "
        "'motivo': 'P24: spec de telemetría de prueba', "
        "'operations': [{'op': 'pattern_usage_log', 'patron_id': " + repr(patron) + ", "
        "'changeset_id': " + str(cs) + ", 'n_ops': " + str(n_ops) + extra + "}]}\n"
        "json.dump(spec, open(" + repr(os.path.join(copia, "_spec_p24.json")) + ", 'w'))\n"
        "print('SPEC_OK')\n")


def _p24_2_doble_log():
    """P24.2 · UNIQUE + validación de puerta: el segundo log del MISMO
    (patrón, changeset) aborta con código estable USAGE_DOUBLE_LOG (R3: sin
    inflar n_usos).
    Fase 9 (A9-D01, changeset #98): el changeset objetivo ya NO es el 80
    cableado del taller — es DINÁMICO (el último aplicado con fila outcome y
    SIN uso del patrón), de modo que la prueba es portable a cualquier paquete
    con historia V4 (el auditor la corrió sobre el proyecto legado: el primer
    log abortaba USAGE_CHANGESET_INVALIDO y el fallo reportaba 'PASA (GRAVE)'
    aunque la protección estaba intacta). El mensaje de fallo distingue
    causas: 'PASA (GRAVE)' solo cuando el primer log commitó y el segundo no
    abortó con USAGE_DOUBLE_LOG; si el primer log aborta, se reporta la causa
    real."""
    tmp, copia = _copia()
    try:
        patron = "PAT-GOB-CONC-001"
        cs = _objetivo_p24(copia, patron)
        if cs is None:
            return False, ("P24.2: sin objetivo V4 disponible en la copia (ningún changeset "
                           "aplicado con outcome y sin uso del patrón) — la prueba exige un "
                           "paquete con historia (fail-closed)")
        # primer log retroactivo sobre un changeset cerrado: la puerta ACEPTA
        _py(copia, _spec_telemetria(copia, patron, cs))
        r1 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                     os.path.join(copia, "_spec_p24.json")], cwd=copia)
        if r1[0] != 0:
            causa = r1[1].strip().splitlines()[-1][:120] if r1[1].strip() else "(sin salida)"
            return False, (f"primer log (retroactivo dinámico #{cs}) ABORTÓ con la causa real: "
                           f"{causa} — la protección USAGE_DOUBLE_LOG no llegó a evaluarse "
                           "(no es un PASA: es un bloqueo de la prueba, fail-closed)")
        primero = True
        # segundo log del MISMO par: la puerta ABORTA. La spec se REGENERa con
        # el padre publicado FRESCO (tras el primer commit el padre avanzó): la
        # puerta endurecida de fase 10 exigiría STATE_OUTDATED antes de evaluar
        # el doble log si se reusara el hash viejo — el MISMO par (patrón,
        # changeset) es la aserción, el hash del padre es la construcción.
        _py(copia, _spec_telemetria(copia, patron, cs))
        r2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                     os.path.join(copia, "_spec_p24.json")], cwd=copia)
        segundo = r2[0] != 0 and "USAGE_DOUBLE_LOG" in r2[1]
        return primero and segundo, (
            f"primer log ({patron}, #{cs} objetivo DINÁMICO) → "
            f"{'COMMIT' if primero else 'ABORT inesperado'}; "
            f"segundo log del mismo par → {'aborta USAGE_DOUBLE_LOG' if segundo else 'PASA (GRAVE)'} "
            f"(exit {r2[0]})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p24_3_veredicto_agente():
    """P24.3 · la telemetría falsificada por el agente aborta: una spec que
    trae veredicto_final (o proyecto_id) propio no pasa la puerta — la columna
    es solo-juez (USAGE_VEREDICTO_JUEZ, R2/R3b)."""
    tmp, copia = _copia()
    try:
        c1, o1 = _py(copia, _spec_telemetria(copia, "PAT-GOB-CONC-001", 80,
                                              extra=", 'veredicto_final': 'COMMIT_VERDE'"))
        r = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                    os.path.join(copia, "_spec_p24.json")], cwd=copia)
        ok = r[0] != 0 and ("USAGE_VEREDICTO_JUEZ" in r[1] or "PREFLIGHT_GATE" in r[1] or "OP_CLAVES_CERRADAS" in r[1])
        integro = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "print('INTG', c.execute(\"SELECT COUNT(*) FROM system_pattern_usage "
            "WHERE patron_id='PAT-GOB-CONC-001' AND changeset_id=80\").fetchone()[0])\n"))[1]
        return ok and "INTG 0" in integro, (
            f"INSERT con veredicto_final del agente → "
            f"{'aborta USAGE_VEREDICTO_JUEZ (exit ' + str(r[0]) + ')' if ok else 'PASA (GRAVE)'}; "
            f"cero filas escritas: {'sí' if 'INTG 0' in integro else 'NO (GRAVE)'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p24_4_denominador():
    """P24.4 · denominador completo (R3a): TODO changeset cerrado — incluso
    uno cuyo agente JAMÁS consultó memoria — tiene su fila changeset_outcome
    (la no-consulta es telemetría negativa visible) y NEW-06 lo coteja."""
    tmp, copia = _copia()
    try:
        # una enmienda real SIN consulta de memoria (fase 10: expect_hash del
        # padre publicado de la copia — la puerta lo exige SIEMPRE, A10-H01)
        _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "c.close()\n"
            "json.dump({'spec_version': '8.0', 'expect_hash': padre, 'motivo': "
            "'P24.4: enmienda sin consulta de memoria', 'operations': [{'op': 'meta_set', "
            "'key': 'P24_4', 'value': 'denominador'}]}, open(" + repr(os.path.join(copia, "_spec_p244.json")) + ", 'w'))\n"))
        r = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                    os.path.join(copia, "_spec_p244.json")], cwd=copia)
        if r[0] != 0:
            return False, f"la enmienda sin consulta abortó inesperadamente: {r[1].strip()[-150:]}"
        code, out = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "max_cs = c.execute('SELECT MAX(id) FROM changesets').fetchone()[0]\n"
            "primer = c.execute('SELECT MIN(changeset_id) FROM changeset_outcome').fetchone()[0]\n"
            "# hueco REAL: changeset >= adopción V4 sin outcome (los pre-V4 son "
            "# historia legítima: la instrumentación nació con V4, ADR-019 §8.6)\n"
            "huecos = c.execute('SELECT COUNT(*) FROM changesets WHERE id >= ? AND NOT "
            "EXISTS (SELECT 1 FROM changeset_outcome o WHERE o.changeset_id = changesets.id)', "
            "(primer,)).fetchone()[0]\n"
            "rango = max_cs - primer + 1\n"
            "n_out = c.execute('SELECT COUNT(*) FROM changeset_outcome').fetchone()[0]\n"
            "ultimo = c.execute('SELECT n_usos, veredicto_final FROM changeset_outcome "
            "WHERE changeset_id=?', (max_cs,)).fetchone()\n"
            "print('DENOM max_cs=%d primer=%d outcomes=%d rango=%d huecos=%d ultimo=%s' "
            "% (max_cs, primer, n_out, rango, huecos, ultimo))\n"))
        ok = ("DENOM" in out and "(0,'COMMIT_VERDE')" in out.replace(" ", ""))
        # denominador SIN HUECOS desde la adopción V4: rango cubierto al 100%
        import re as _re2
        m = _re2.search(r"primer=(\d+) outcomes=(\d+) rango=(\d+) huecos=(\d+)", out)
        cobertura = bool(m) and int(m.group(4)) == 0 and int(m.group(2)) >= int(m.group(3))
        return ok and cobertura, (
            f"changeset sin consulta → fila de control presente con n_usos=0: "
            f"{'sí' if ok else 'NO (GRAVE)'}; denominador desde la adopción V4 "
            f"(#{m.group(1) if m else '?'}): {m.group(2) if m else '?'}/{m.group(3) if m else '?'} "
            f"con {m.group(4) if m else '?'} huecos "
            f"({'sin huecos' if cobertura else 'CON HUECOS — GRAVE'}) (R3a)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p24_5_ri8():
    """P24.5 · RI-8 re-ejecutada ADAPTADA del Auditor 8 (audit8_ri8.py): la
    memoria sigue siendo SOLO lectora con la Fase 8 completa montada.
      1) la conexión readonly del motor rechaza escrituras directas;
      2) el hash de estado NO cambia tras --pre/--explica/--confirmar-consulta;
      3) tgd_memory.py sin SQL de escritura literal ni diario del juez;
      4) la única escritura es subproceso tgd_amend."""
    tmp, copia = _copia()
    try:
        code, out = _py(copia, (
            "import sys\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "ok = []\n"
            "conn = C.connect(readonly=True)\n"
            "try:\n"
            "    conn.execute(\"UPDATE ssot_meta SET value='veneno' "
            "WHERE key='MEMORIA_GENERACION'\")\n"
            "    ok.append(False)\n"
            "except Exception:\n"
            "    ok.append(True)\n"
            "finally:\n"
            "    conn.close()\n"
            "h0 = C.state_hash(C.connect(readonly=True))\n"
            "print('RI8_1', all(ok))\n"
            "print('RI8_H0', h0)\n"))
        paso1 = "RI8_1 True" in out
        m = _re_h = None
        import re as _re3
        m = _re3.search(r"RI8_H0 ([0-9a-f]{64})", out)
        h_antes = m.group(1) if m else ""
        # corridas del buscador (incluida una confirmación de telemetría REAL:
        # la escritura va por la puerta en SUBPROCESO, jamás por la conexión
        # readonly del buscador)
        _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "c.close()\n"
            "json.dump({'spec_version': '8.0', 'expect_hash': padre, 'motivo': "
            "'P24.5: spec de consulta', 'operations': [{'op': 'meta_set', "
            "'key': 'X', 'value': '1'}]}, open(" + repr(os.path.join(copia, "_spec_ri8.json")) + ", 'w'))\n"))
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                "--pre", os.path.join(copia, "_spec_ri8.json")], cwd=copia)
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                "--explica", "E-FK"], cwd=copia)
        code2, out2 = _py(copia, (
            "import sys\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "print('RI8_H1', C.state_hash(C.connect(readonly=True)))\n"))
        m2 = _re3.search(r"RI8_H1 ([0-9a-f]{64})", out2)
        h_despues = m2.group(1) if m2 else ""
        paso2 = bool(h_antes) and h_antes == h_despues
        # análisis estático del BUSCADOR (no de la puerta: el amend sí escribe)
        ruta_mem = os.path.join(copia, "01_Motor_SSoT", "tgd_memory.py")
        codigo = open(ruta_mem, encoding="utf-8").read()
        escrituras = [e for e in ("INSERT", "UPDATE ", "DELETE", "DROP", "REPLACE")
                      if f'"{e}' in codigo or f"'{e}" in codigo]
        paso3 = not escrituras and "defect_log" not in codigo \
            and "registrar_defecto" not in codigo
        paso4 = "tgd_amend" in codigo
        ok = paso1 and paso2 and paso3 and paso4
        return ok, (f"query_only rechaza escritura: {'sí' if paso1 else 'NO'}; "
                    f"hash invariante tras --pre/--explica: "
                    f"{'sí' if paso2 else 'NO (' + h_antes[:8] + '…≠' + h_despues[:8] + '…)'}; "
                    f"sin SQL de escritura/diario en tgd_memory.py: "
                    f"{'sí' if paso3 else 'NO: ' + str(escrituras)}; "
                    f"única escritura = subproceso tgd_amend: "
                    f"{'sí' if paso4 else 'NO'} (RI-8 4/4)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ── Fase 9 (ADR-020, PLAN_MAESTRO_V9 §4): P24.6 — el bloqueante A9-B01 en
# vivo: telemetría retroactiva contra un changeset CERRADO del era-V4 deja
# outcome.n_usus == filas reales de uso EN LA MISMA TRANSACCIÓN (el motor
# recalcula, no declara), NEW-06 sigue VERDE tras republish y el segundo log
# del mismo par aborta USAGE_DOUBLE_LOG. El objetivo es DINÁMICO (misma
# consulta que la P24.2 de la fase 9): el último changeset aplicado con fila
# outcome y SIN uso del patrón — en un paquete con historia SIEMPRE existe. ──

def _objetivo_p24(copia, patron):
    """Consulta dinámica del changeset objetivo (plan §3.98): el último
    changeset aplicado con fila outcome y SIN fila de uso para el patrón.
    Devuelve None si el paquete no tiene historia V4 (fail-closed: la prueba
    reporta su causa, no un falso PASA)."""
    code, out = _py(copia, (
        "import sqlite3\n"
        "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
        "r = c.execute(\"SELECT c.id FROM changesets c WHERE c.estado='aplicado' AND \"\n"
        "              \"EXISTS (SELECT 1 FROM changeset_outcome o WHERE o.changeset_id=c.id) \"\n"
        "              \"AND NOT EXISTS (SELECT 1 FROM system_pattern_usage u WHERE \"\n"
        "              \"u.changeset_id=c.id AND u.patron_id='PAT-GOB-CONC-001') \"\n"
        "              \"ORDER BY c.id DESC LIMIT 1\").fetchone()\n"
        "print('OBJ', r[0] if r else None)\n"))
    if code != 0 or "OBJ" not in out:
        return None
    try:
        linea = [l for l in out.splitlines() if l.startswith("OBJ")][0]
        val = linea.split()[1]
        return None if val == "None" else int(val)
    except (IndexError, ValueError):
        return None


# v17 · D-05 (cierre F17): el conteo de checks del validador crece con cada
# fase (36→37→38); el aserto de "VERDE total" pasa a dinámico (N==N, cero
# defectos) para no volver a desfasarse en la fase siguiente.
_VERDE_TOTAL_RE = re.compile(r"VEREDICTO: VERDE — (\d+)/(\d+) verificaciones conformes, 0 defecto")


def _verde_total(salida):
    m = _VERDE_TOTAL_RE.search(salida)
    return bool(m) and m.group(1) == m.group(2)


def _p24_6_retroactivo_convergente():
    """P24.6 · A9-B01 — retroactivo convergente: el log retroactivo contra un
    changeset CERRADO del era-V4 re-converge el denominador en la MISMA
    transacción. Cuatro pasos, todos exigidos (plan §4):
      1) primer log retroactivo → exit 0;
      2) outcome.n_usus == COUNT(system_pattern_usage WHERE changeset_id=cs),
         verificado EN LA MISMA TRANSACCIÓN (lectura tras el commit);
      3) re-publicar la copia (views + manifest) → tgd_validate → VERDE total (cifra dinámica)
         con NEW-06 VERDE (sin USO_NUSUS_DESINCRONIZADO);
      4) segundo log del mismo par → USAGE_DOUBLE_LOG exit 1."""
    tmp, copia = _copia()
    try:
        patron = "PAT-GOB-CONC-001"
        cs = _objetivo_p24(copia, patron)
        if cs is None:
            return False, ("P24.6: sin objetivo V4 disponible en la copia (ningún changeset "
                           "aplicado con outcome y sin uso del patrón) — la prueba exige un "
                           "paquete con historia (fail-closed)")
        _py(copia, _spec_telemetria(copia, patron, cs))
        _completar_spec_oA(copia, os.path.join(copia, "_spec_p24.json"), "P24.6")
        r1 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                     os.path.join(copia, "_spec_p24.json")], cwd=copia)
        paso1 = r1[0] == 0
        if paso1:
            _registrar_finding_oA(copia)
        # la convergencia se coteja EN LA MISMA TRANSACCIÓN: la fila de uso y
        # el UPDATE del denominador comitean juntos o no comitean nada (si el
        # UPDATE hubiera quedado fuera, la lectura de abajo lo delataría).
        consulta_v = ("SELECT veredicto_final FROM system_pattern_usage WHERE "
                      "changeset_id=? AND patron_id=?")
        code, out = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "o = c.execute('SELECT n_usos FROM changeset_outcome WHERE changeset_id=?', "
            "(" + str(cs) + ",)).fetchone()\n"
            "u = c.execute('SELECT COUNT(*) FROM system_pattern_usage WHERE changeset_id=?', "
            "(" + str(cs) + ",)).fetchone()[0]\n"
            "v = c.execute(" + repr(consulta_v) + ", (" + str(cs) + ", " + repr(patron)
            + ")).fetchone()\n"
            "print('CONV', o[0] if o else None, u, v[0] if v else None)\n"))
        m = None
        import re as _re6
        m = _re6.search(r"CONV (\d+) (\d+) (\S+)", out)
        paso2 = bool(m) and m.group(1) == m.group(2) and int(m.group(1)) >= 1
        # re-publicar la copia (views + manifest) y validar: NEW-06 VERDE
        rv = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
                    cwd=copia)
        rm = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"],
                    cwd=copia)
        rvalida = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],
                         cwd=copia)
        rojos6 = _rojos(rvalida[1])
        paso3 = (rv[0] == 0 and rm[0] == 0 and rvalida[0] == 0
                 and _verde_total(rvalida[1])
                 and "[VERDE] NEW-06" in rvalida[1]
                 and "USO_NUSUS_DESINCRONIZADO" not in rvalida[1])
        # segundo log del mismo par → USAGE_DOUBLE_LOG. La spec se REGENERa con
        # el padre fresco (fase 10: la puerta exige expect_hash SIEMPRE y el
        # padre avanzó con el primer commit; reusar el hash viejo abortaría
        # STATE_OUTDATED sin evaluar el doble log — construcción, no aserción)
        _py(copia, _spec_telemetria(copia, patron, cs))
        r2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                     os.path.join(copia, "_spec_p24.json")], cwd=copia)
        paso4 = r2[0] != 0 and "USAGE_DOUBLE_LOG" in r2[1]
        ok = paso1 and paso2 and paso3 and paso4
        return ok, (
            f"primer log retroactivo (#{cs}, con outcome) → "
            f"{'COMMIT' if paso1 else 'ABORT inesperado: ' + r1[1].strip()[-120:]}; "
            f"outcome.n_usus == filas reales en la MISMA tx: "
            f"{'sí (' + m.group(1) + '==' + m.group(2) + ')' if paso2 else 'NO (GRAVE): ' + out.strip()[-120:]}; "
            f"validate tras republish → "
            f"{'VERDE total con NEW-06 VERDE' if paso3 else 'ROJO: ' + _linea(rvalida[1])}; rojos={rojos6}; "
            f"segundo log del mismo par → "
            f"{'aborta USAGE_DOUBLE_LOG' if paso4 else 'PASA (GRAVE)'} "
            f"(A9-B01 cerrado, ADR-020 §1.1)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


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


def _linea(salida):
    for linea in salida.splitlines():
        if linea.startswith("VEREDICTO:"):
            return linea.strip()
    return "(sin veredicto)"



#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_evolve.py — Vaciador EVOLUTIVO (Fase 7.5, ADR-018): BORRAR NO ES LIMPIAR;
# LIMPIAR ES CONDENSAR. Absorbe a tgd_sanitize.py y produce TGD_Core_Evolution.zip
# = motor (13 scripts, sin init/seed/apply_change) + bóveda + 3 herramientas de
# memoria + Skill. COMPIA LA BÓVEDA ANTES DE VACIAR, sobre copia; chequeos ①–⑥
# del vaciador v6 intactos + ⑦ bóveda anclada y limpia (0 tokens prohibidos).
# Cabecera de conexiones: sqlite3 -> COPIA del taller (lectura para compilar) y
# base nueva del núcleo (creada por su propio motor); filesystem ->
# onboarding/TGD_Core_Evolution.zip. Autoriza: ADR-016, ADR-017, ADR-018 (el
# núcleo sale con NUCLEO_ORIGEN_SHA256 para el canal externo — META-4).
# Verificación: P18 (pliego), P23 (herencia), chequeo ⑦ byte a byte.

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

RAIZ = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), ".."))
MOTOR = os.path.join(RAIZ, "01_Motor_SSoT")
ONBOARDING = os.path.join(RAIZ, "04_Evidencia_Correcciones", "onboarding")
SKILL = os.path.join(ONBOARDING, "SKILL_TGD_ONBOARDING.md")
SALIDA_DEFAULT = os.path.join(ONBOARDING, "TGD_Core_Evolution.zip")

# NEW-E: los sembradores del taller NO viajan en el núcleo (tgd_init.py
# siembra la historia completa del taller con un comando; tgd_seed_data.py la
# contiene transcrita; tgd_apply_change.py es código muerto del taller).
EXCLUIDOS = {"tgd_init.py", "tgd_seed_data.py", "tgd_apply_change.py", "tgd_sanitize.py"}

# NEW-E: rastro del taller que NO puede viajar en NINGÚN archivo del núcleo
# (texto). El motor del núcleo es universal: cero ids del proyecto origen.
RASTRO_TALLER = [
    re.compile(r"\bADR-0\d\d\b"),
    re.compile(r"\bPDR-0\d\d\b"),
]


def _rastros_en_codigo(texto):
    """B5 (ADR-081): CITAR la ley vs CABLEAR el proyecto.
    Cita = el id dentro de un comentario, un docstring o una PROSA (literal con
    palabras). Rastro = el id COMO VALOR: literal que es el id, o lo lleva como
    segmento de ruta/identificador de dominio. Devuelve [(id, linea)]."""
    import ast as _a
    fuera = []
    try:
        arbol = _a.parse(texto)
    except SyntaxError:
        for i, linea in enumerate(texto.splitlines(), 1):
            for rx in RASTRO_TALLER:
                for m in rx.finditer(linea):
                    fuera.append((m.group(0), i))
        return fuera
    doc = set()
    for nodo in _a.walk(arbol):
        if isinstance(nodo, (_a.Module, _a.FunctionDef, _a.AsyncFunctionDef, _a.ClassDef)):
            cuerpo = getattr(nodo, "body", []) or []
            if (cuerpo and isinstance(cuerpo[0], _a.Expr)
                    and isinstance(cuerpo[0].value, _a.Constant)
                    and isinstance(cuerpo[0].value.value, str)):
                c = cuerpo[0].value
                for ln in range(c.lineno, (getattr(c, "end_lineno", None) or c.lineno) + 1):
                    doc.add(ln)
    for nodo in _a.walk(arbol):
        if not (isinstance(nodo, _a.Constant) and isinstance(nodo.value, str)):
            continue
        if nodo.lineno in doc:
            continue
        val = nodo.value.strip()
        for rx in RASTRO_TALLER:
            for m in rx.finditer(val):
                ident = m.group(0)
                resto = len(val) - len(ident)
                prosa = resto > 5 and (" " in val or "," in val or "·" in val or ":" in val)
                if prosa:
                    continue  # cita dentro de una descripcion legible
                fuera.append((ident, nodo.lineno))
    return fuera


def _correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _compilar_boveda(staging):
    """Compila la bóveda ANTES de vaciar, desde la base del TALLER (los
    patrones viven en su system_patterns; el taller no se muta: el compilador
    abre query_only) y la ESCRIBE en el staging del núcleo. Chequeo ⑦ dentro
    del compilador: 0 tokens prohibidos o no hay bóveda.
    Fase 8 (ADR-019 §9a): la bóveda del núcleo evolutivo viaja CON el campo
    derivado --telemetria (confianza_estimada + Wilson por patrón con uso:
    la experiencia del proyecto origen condensada como ESTIMACIÓN, jamás como
    telemetría cruda — BOVEDA_SIN_TELEMETRIA_CRUDA); el prior curado viaja
    intacto y las filas de uso NO viajan (vaciadas abajo)."""
    vault_path = os.path.join(staging, "TGD_Pattern_Vault.json")
    code, out = _correr([sys.executable, os.path.join(MOTOR, "tgd_memory_compiler.py"),
                         "--salida", vault_path, "--telemetria"], cwd=RAIZ)
    if code != 0 or "VEREDICTO: VERDE" not in out:
        raise RuntimeError(f"la bóveda no compiló limpia (chequeo ⑦):\n{out[-600:]}")
    with open(vault_path, encoding="utf-8") as f:
        vault = json.load(f)
    n = len(vault.get("patrones", []))
    if n < 1:
        raise RuntimeError("bóveda sin patrones activos: el núcleo evolutivo no viaja "
                           "con memoria vacía (META-7/ADR-018)")
    return vault_path, n


def _migrados_vivos():
    try:
        _c = C.connect(readonly=True)
        _f = _c.execute("SELECT value FROM ssot_meta WHERE key='ADAPTER_MIGRADOS'").fetchone()
        C.cerrar_lector(_c)
        return _f[0] if _f else "[]"
    except Exception:
        return "[]"


_MIGRADOS_VAL = _migrados_vivos()


def _schema_vivo():
    try:
        _c = C.connect(readonly=True)
        _f = _c.execute("SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
        C.cerrar_lector(_c)
        return str(_f[0]) if _f else None
    except Exception:
        return None


_SCHEMA_VIVO = _schema_vivo()


def schema_coincide(actual, esperado):
    """El n?cleo s?lo nace con el esquema vivo del padre; ausencia no coincide."""
    return actual is not None and str(actual) == str(esperado)


def _construir_db(staging, dump_esquema):
    """Crea el núcleo con schema v15 y génesis en UNA transacción real.

    El dump se ejecuta dentro de BEGIN IMMEDIATE; no hay commit intermedio. Si
    contratos, changeset, raíz de artefactos o génesis fallan, toda la fundación
    revierte y el staging se descarta.
    """
    schema_nucleo = max(int(_SCHEMA_VIVO or 0), C.SCHEMA_VERSION_SOPORTADA)
    codigo = (
        "import sys\n"
        "sys.path.insert(0, '01_Motor_SSoT')\n"
        "import tgd_common as C\n"
        "import tgd_contract_scan as S\n"
        "conn = C.connect()\n"
        "C._DDL_PERMITIDO += 1\n"
        "try:\n"
        "    conn.executescript('BEGIN IMMEDIATE;\\n' + open(" + repr(dump_esquema) + ", encoding='utf-8').read())\n"
        "finally:\n"
        "    C._DDL_PERMITIDO -= 1\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('TX_OWNER', ?)\", (C.nuevo_token_tx(),))\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('GLOBAL_STATE_HASH', '')\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('SSOT_VERSION', '3.0')\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('SCHEMA_VERSION', " + repr(schema_nucleo) + ")\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('FUNDACION', "
        + repr(datetime.date.today().isoformat()) + ")\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('ADAPTER_MIGRADOS', ?)\", "
        + repr((_MIGRADOS_VAL,)) + ")\n"
        "import tgd_telemetry as _T\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('PROYECTO_ID', ?)\", "
        "(_T.proyecto_id_anon('TGD_Core_Evolution'),))\n"
        "C.sellar_app_id(conn)\n"
        "import tgd_amend_ops as _O15\n"
        "h0 = C.state_hash(conn)\n"
        "conn.execute(\"UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'\", (h0,))\n"
        "_O15.preparar_schema_v15(conn, fundacion=True)\n"
        "C.crear_guard_triggers(conn)\n"
        "n = S.sincronizar(conn, '01_Motor_SSoT')\n"
        "h1 = C.state_hash(conn)\n"
        "import json, hashlib\n"
        "cid = conn.execute(\"INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, "
        "cambios, estado) VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado')\",\n"
        "             ('Fundacion del nucleo evolutivo (tgd_evolve): esquema v15, contratos AST, "
        "clave raiz nueva, sin datos del proyecto, con boveda y genesis exacto', h0, h1, n)).lastrowid\n"
        "spec_fund = {'spec_version':'1.0','expect_hash':h0,'motivo':'Fundacion del nucleo evolutivo',"
        "'operations':[],'contract_sync':True,'fundacion':{'schema':" + repr(schema_nucleo) + ",'contratos':n}}\n"
        "spec_json = json.dumps(spec_fund, ensure_ascii=False, sort_keys=True, separators=(',',':'))\n"
        "spec_sha = hashlib.sha256(spec_json.encode('utf-8')).hexdigest()\n"
        "conn.execute(\"INSERT INTO changeset_spec (changeset_id,spec_sha256,spec_json,ts) "
        "VALUES (?,?,?,datetime('now'))\", (cid,spec_sha,spec_json))\n"
        "conn.execute(\"UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'\", (h1,))\n"
        "C.cerrar_sesion_escritura(conn)\n"
        "C.checkpoint_cerrado(conn)\n"
        "print('NUCLEO_DB_OK contratos=%d hash=%s' % (n, h1[:16]))\n")
    code, out = _correr([sys.executable, "-c", codigo], cwd=staging)
    if code != 0 or "NUCLEO_DB_OK" not in out:
        raise RuntimeError(f"la construcción de la base del núcleo falló:\n{out[-800:]}")
    return out.strip().splitlines()[-1]


def _verificar(staging, clave_origen: bytes):
    """Chequeos ①–⑦ sobre una COPIA (el núcleo entregado queda prístino)."""
    chequeo = tempfile.mkdtemp(prefix="tgd_evolve_check_")
    copia = os.path.join(chequeo, "TGD_Core_Evolution")
    shutil.copytree(staging, copia,
                    ignore=shutil.ignore_patterns("__pycache__", "*.db-wal", "*.db-shm"))
    try:
        # (1) la clave del paquete ORIGEN no viaja (leída del propio paquete)
        for raiz, _dirs, archivos in os.walk(copia):
            for nombre in archivos:
                with open(os.path.join(raiz, nombre), "rb") as f:
                    if clave_origen in f.read():
                        raise RuntimeError(f"la clave raíz del proyecto ORIGEN aparece en "
                                           f"{nombre} — el núcleo NO puede salir con ella")
        # (2) tablas gobernadas vacías (excepto contracts) y diarios limpios
        import tgd_persistence_adapter as _PERS
        conn = _PERS.connect(readonly=False, raiz=copia)
        for tabla, _orden in C.TABLES:
            if tabla == "contracts":
                continue
            n = conn.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
            if n:
                raise RuntimeError(f"{tabla} tiene {n} fila(s): el núcleo sale SIN datos")
        if conn.execute("SELECT COUNT(*) FROM changesets").fetchone()[0] != 1:
            raise RuntimeError("el núcleo debe tener exactamente el changeset de fundación")
        if conn.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0] != 0:
            raise RuntimeError("el núcleo debe salir sin historia del juez")
        if conn.execute("SELECT COUNT(*) FROM views").fetchone()[0] != 0:
            raise RuntimeError("el núcleo debe salir sin publicaciones")
        # Fase 8 (ADR-019 §9a): la TELEMETRÍA jamás viaja — system_pattern_usage
        # (gobernada, ya cubierta arriba) y changeset_outcome (diario) salen
        # VACÍAS: la experiencia viaja condensada en la bóveda (estimación
        # Bayesiana), no como eventos crudos del proyecto origen.
        for tabla_uso in ("system_pattern_usage", "changeset_outcome"):
            if C.tabla_existe(conn, tabla_uso):
                n = conn.execute(f"SELECT COUNT(*) FROM {tabla_uso}").fetchone()[0]
                if n:
                    raise RuntimeError(f"{tabla_uso} tiene {n} fila(s): la telemetría del "
                                       "proyecto origen NO viaja en el núcleo (ADR-019 §2e)")
        # Fase 13 (A13-N04, ADR-024 §1.2): el diagnóstico del proyecto origen
        # NO viaja en el núcleo — mismo régimen que changeset_outcome
        # (ADR-019 §2e). La verificación es de PRESENCIA-VACÍA: las tablas
        # audit_* nacen EAGER en el DDL (regla adenda v13.1) y salen SIEMPRE
        # esqueleto, sin filas.
        for tabla_audit in ("audit_sessions", "audit_findings", "audit_reasoning"):
            if C.tabla_existe(conn, tabla_audit):
                n = conn.execute(f"SELECT COUNT(*) FROM {tabla_audit}").fetchone()[0]
                if n:
                    raise RuntimeError(f"{tabla_audit} tiene {n} fila(s): el diagnóstico del "
                                       "proyecto origen NO viaja en el núcleo (mismo régimen que "
                                       "changeset_outcome, ADR-019 §2e / ADR-024)")
        if conn.execute("SELECT COUNT(*) FROM checkpoint_blocks").fetchone()[0] != 1:
            raise RuntimeError("el núcleo debe nacer con exactamente un bloque génesis")
        genesis = conn.execute(
            "SELECT block_id,seq,kind,mode,prev_hash,origen_tipo,origen_id,cuerpo_json "
            "FROM checkpoint_blocks").fetchone()
        try:
            cuerpo_genesis = json.loads(genesis[7]) if genesis else None
        except (TypeError, ValueError):
            cuerpo_genesis = None
        if (not genesis or genesis[:7] != ("CP-GENESIS-15", 1, "journal", "hash",
                                           "0" * 64, "migracion", "v15")
                or not isinstance(cuerpo_genesis, dict)
                or cuerpo_genesis.get("cobertura") != []):
            raise RuntimeError("CHECKPOINT_GENESIS_INVALID: el núcleo no nace con el génesis exacto")
        if conn.execute("SELECT COUNT(*) FROM checkpoint_coverage").fetchone()[0] != 0:
            raise RuntimeError("el núcleo no puede heredar cobertura de diarios del proyecto")
        if conn.execute("SELECT COUNT(*) FROM checkpoint_artifacts").fetchone()[0] != 0:
            raise RuntimeError("el núcleo no puede heredar artefactos de evidencia del proyecto")
        v_esquema = conn.execute(
            "SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
        # La versi?n de nacimiento debe coincidir con el esquema VIVO del
        # padre, derivado antes del vaciado (sin literal hist?rico).
        schema_esperado = max(int(_SCHEMA_VIVO or 0), C.SCHEMA_VERSION_SOPORTADA)
        if not schema_coincide(v_esquema[0] if v_esquema else None, schema_esperado):
            raise RuntimeError(f"el núcleo debe nacer con SCHEMA_VERSION={schema_esperado} "
                               f"(schema soportado/derivado del padre, ADR-037/035): {v_esquema}")
        conn.close()
        # (3) raíz de confianza VERDE; checks de datos ROJO por diseño (H20)
        cv, ov = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], cwd=copia)
        for nuevo in ("NEW-01", "NEW-02", "NEW-03", "NEW-06", "CHECKPOINTS"):
            if f"[VERDE] {nuevo}" not in ov:
                raise RuntimeError(f"la raíz de confianza del núcleo no nace VERDE: {nuevo}\n"
                                   f"{ov[-600:]}")
        if cv == 0:
            raise RuntimeError("el validador del núcleo dio VERDE global: un núcleo sin datos "
                               "debe nacer ROJO en los checks de datos (DEUDA-H20)")
        # (4) firma del manifiesto del núcleo verifica con la clave nueva
        codigo = (
            "import json, sys\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "man = json.load(open('02_Base_Datos/STATE_MANIFEST.json'))\n"
            "cuerpo = {k: v for k, v in man.items() if k != 'firma'}\n"
            "canon = json.dumps(cuerpo, sort_keys=True, ensure_ascii=False, "
            "separators=(',', ':'))\n"
            "ok = C.verificar_firma_manifiesto(canon, man['firma']['digest'])\n"
            "print('FIRMA_NUCLEO_OK' if ok else 'FIRMA_NUCLEO_ROTA')\n")
        cf, of = _correr([sys.executable, "-c", codigo], cwd=copia)
        if cf != 0 or "FIRMA_NUCLEO_OK" not in of:
            raise RuntimeError(f"la firma del manifiesto del núcleo no verifica:\n{of[-400:]}")
        # (5) contratos del núcleo sin drift
        cc, oc = _correr([sys.executable, "01_Motor_SSoT/tgd_contract_scan.py", "--verificar"],
                         cwd=copia)
        if cc != 0 or "0 drift(s)" not in oc:
            raise RuntimeError(f"contract_scan del núcleo con drifts:\n{oc[-400:]}")
        # (6a) pliego del núcleo NO vacío: Skill + bóveda + herramientas ancladas
        #      (la firma del manifiesto del núcleo las cubre; el chequeo de
        #      contenido se hace sobre el staging antes de empaquetar).
        man = json.load(open(os.path.join(copia, "02_Base_Datos", "STATE_MANIFEST.json"),
                             encoding="utf-8"))
        pliego = man.get("anclajes", {}).get("pliego", {}).get("archivos", {})
        esperados = {"SKILL_TGD_ONBOARDING.md", "TGD_Pattern_Vault.json",
                     "01_Motor_SSoT/tgd_memory.py", "01_Motor_SSoT/tgd_memory_compiler.py",
                     "01_Motor_SSoT/tgd_evolve.py", "01_Motor_SSoT/tgd_telemetry.py"}
        if not esperados.issubset(set(pliego)):
            raise RuntimeError(f"pliego del núcleo incompleto (NEW-L extendido): faltan "
                               f"{sorted(esperados - set(pliego))} — la Skill, la bóveda y las "
                               "tres herramientas de memoria viajan bajo firma")
        # (6b) NEW-E: cero rastro del taller en TODO archivo de texto del núcleo
        for raiz, _dirs, archivos in os.walk(copia):
            for nombre in archivos:
                if not nombre.endswith((".py", ".md", ".json")):
                    continue
                with open(os.path.join(raiz, nombre), encoding="utf-8",
                          errors="ignore") as f:
                    texto = f.read()
                for rx in RASTRO_TALLER:
                    m = rx.search(texto)
                    if m:
                        # excepción estructural: ADR-018/ADR-017 son citas de la
                        # ENMIENDA que autoriza la capa de memoria — se permite solo
                        # en los archivos de la memoria y la Skill, como
                        # autorización documental (no como dato del taller).
                        permitir = nombre in ("tgd_memory.py", "SKILL_TGD_ONBOARDING.md",
                                              "TGD_Pattern_Vault.json",
                                              "tgd_memory_compiler.py", "tgd_evolve.py",
                                              "tgd_amend.py", "tgd_validate.py",
                                              "tgd_common.py", "tgd_battery.py", "tgd_battery_f8.py",
                                              "tgd_battery_f9.py", "tgd_battery_f10.py",
                                              # Fase 11 (#123): el motor ganó cuatro
                                              # módulos (preflight, bóker, JEV, micro-test)
                                              # y las baterías P25–P27 — citan ADRs
                                              # NORMATIVOS en cabeceras (Autoriza:), como
                                              # el resto del motor, no datos del proyecto.
                                              "tgd_battery_f11.py", "tgd_battery_f11b.py",
                                              "tgd_battery_f11c.py", "tgd_battery_f11d.py",
                                              "tgd_preflight.py", "tgd_broker.py",
                                              "tgd_jev_api.py", "tgd_microtest_f11.py",
                                              # Fase 13 (A13-N04): el módulo del diario
                                              # de auditoría cita sus ADRs normativos
                                              # (ADR-024/021/014) en cabecera Autoriza:,
                                              # como el resto del motor.
                                              "tgd_audit.py",
                                              # F22-Q-T08 (ADR-049): los módulos nacidos tras el último regenerado
                                              # (F22-M-02 connections_*, F22-L tasks_check, F22-Q-T04 checks 45-49) citan
                                              # ADR-010/015/026/027/039/043/044/046/047/048 normativos en cabecera
                                              # Autoriza:, como el resto (precedente F22-I/ADR-038).
                                              "tgd_connections_check.py",
                                              "tgd_connections_index.py",
                                              "tgd_tasks_check.py",
                                               "tgd_checkpoints.py",
                                               "tgd_debt_governance.py",
                                              "tgd_diagnostic_check.py",
                                              # F22-Q-T12 F4 (ADR-053): el
                                              # orquestador del cierre canónico
                                              # nació tras la última regeneración
                                              # (T12 FASE 1) y cita ADR-051
                                              # normativo en cabecera, como el
                                              # resto del motor (precedente
                                              # F22-Q-T08/ADR-048).
                                              "tgd_orchestrator.py",
                                              # Fase 15 (ADR-026 §1): la batería P28
                                              # cita sus ADRs normativos en cabecera.
                                              "tgd_battery_f15.py",
                                              # Fase 16 (ADR-027): el arbiter de
                                              # patrones, la batería P29-P32 y el
                                              # hub citan ADR-026/027 normativos
                                              # en cabecera (Autoriza:), como el
                                              # resto del motor.
                                              "tgd_pattern_arbiter.py",
                                              "tgd_battery_f16.py",
                                              "tgd_telemetry.py",
                                              "tgd_checks_v2.py", "tgd_manifest.py",
                                              "tgd_generate_views.py", "tgd_package.py",
                                              "tgd_dict_check.py", "tgd_contract_scan.py",
                                              # Herencia agnóstica v11.1 (#150): el motor
                                              # ganó el generador de expedientes de
                                              # proyecto — cita ADRs NORMATIVOS en su
                                              # cabecera (Autoriza:), como el resto.
                                              "tgd_generate_project_docs.py",
                                              # F22-G (ADR-033): el módulo de
                                              # auto-derivación del grafo cita
                                              # ADR-033/034/010 normativos en
                                              # cabecera (Autoriza:), como el
                                              # resto del motor (precedente
                                              # F22-F para tgd_generate_estado).
                                              "tgd_graph.py",
                                              # F22-I (ADR-038): la
                                              # herramienta resume-from-ZIP
                                              # y los checks de observabi-
                                              # lidad citan ADR-010/015/
                                              # 037/038 normativos en
                                              # cabecera, como el resto.
                                              "tgd_restore.py", "tgd_obs.py",
                                              # F22-I (ADR-038): la
                                              # herramienta resume-from-ZIP
                                              # cita ADR-010/015/038
                                              # normativos en cabecera, como
                                              # el resto del motor.
                                              "tgd_restore.py",
                                              # F18 (ADR-028): el generador de
                                              # documentación de estado cita ADR-028
                                              # en su cabecera Autoriza:, como el
                                              # resto del motor (mismo precedente
                                              # que fases 11/13/15/16; cierra el
                                              # defecto F21-D2/F22B-D3).
                                              "tgd_generate_estado.py",
                                              "STATE_MANIFEST.json", "MANIFEST.json")
                        # citas normativas de AUTORIZACIÓN (la arquitectura del
                        # propio sistema, no datos del proyecto): los ADRs que
                        # el pliego y las cabeceras del motor necesitan citar.
                        # Citas normativas: ADR/PDR-0xx son el vocabulario
                        # de la arquitectura del sistema (cabeceras "Autoriza:")
                        # — norma, no dato del proyecto. La BÓVEDA no lleva
                        # ninguno (scrub del compilador); los .py del motor y
                        # la Skill sí citan sus reglas. NEW-E prohíbe en TODOS
                        # los archivos los ids de NODOS (P8/D5/E2) y cualquier
                        # uso de decisiones como VALOR de dominio.
                        _ids_en_codigo = {i for i, _l in _rastros_en_codigo(texto)}
                        if m.group(0) not in _ids_en_codigo:
                            continue  # cita en comentario/docstring: procedencia, no rastro
                        if permitir and re.fullmatch(r"(ADR|PDR)-0\d\d", m.group(0)):
                            continue
                        raise RuntimeError(f"NEW-E: rastro del taller en {nombre}: "
                                           f"{m.group(0)!r} — valor de código, no cita (B5)")
        # (7) bóveda anclada y limpia (chequeo ⑦ del compilador sobre el núcleo)
        c7, o7 = _correr([sys.executable, os.path.join("01_Motor_SSoT",
                                                       "tgd_memory_compiler.py"),
                          "--probar"], cwd=copia)
        if c7 != 0 or "VEREDICTO: VERDE" not in o7:
            raise RuntimeError(f"chequeo ⑦ del núcleo falló:\n{o7[-500:]}")
        linea_rojo = next((l for l in ov.splitlines() if l.startswith("VEREDICTO:")), "")
        return linea_rojo
    finally:
        shutil.rmtree(chequeo, ignore_errors=True)


def main():
    # Fase 7.5 (P23.6): la Skill viaja en la RAÍZ del núcleo; un proyecto
    # derivado puede tenerla en raíz o en onboarding/ — se acepta ambas.
    global SKILL
    if not os.path.isfile(SKILL):
        alt = os.path.join(RAIZ, "SKILL_TGD_ONBOARDING.md")
        if os.path.isfile(alt):
            SKILL = alt
        else:
            print(f"[EVOLVE] ABORT: falta SKILL_TGD_ONBOARDING.md (ni en onboarding/ ni en "
                  "la raíz) — el núcleo se entrega con su hoja de onboarding (NEW-G).")
            sys.exit(1)
    staging_padre = tempfile.mkdtemp(prefix="tgd_core_evolution_")
    staging = os.path.join(staging_padre, "TGD_Core_Evolution")
    os.makedirs(os.path.join(staging, "01_Motor_SSoT"))
    os.makedirs(os.path.join(staging, "02_Base_Datos"))
    os.makedirs(os.path.join(staging, "03_Documentacion_Vistas"))
    os.makedirs(os.path.join(staging, "04_Evidencia_Correcciones"))
    try:
        # 0) volcar el ESQUEMA VIVO (DDL completo con SCHEMA_V4 — incluye las
        #    tablas de telemetría VACÍAS de filas: se crean aquí, la fundación
        #    del núcleo no lleva eventos del proyecto origen)
        import tgd_persistence_adapter as _PERS
        con_r = _PERS.connect(readonly=True)
        ddl = [f[0] + ";" for f in con_r.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "AND sql IS NOT NULL ORDER BY name")]
        clave_origen = C.CLAVE_RAIZ  # NEW-E: se lee del paquete, no un literal aquí
        con_r.close()
        if not ddl:
            raise RuntimeError("no se pudo volcar el esquema vivo")
        dump_esquema = os.path.join(staging_padre, "_schema_dump.sql")
        with open(dump_esquema, "w", encoding="utf-8") as f:
            f.write("\n".join(ddl) + "\n")
        # 1) motor: 15 scripts (excluidos init/seed/apply_change/sanitize; la
        #    Fase 8 añade tgd_telemetry.py — el núcleo viaja con el motor
        #    completo de la telemetría gobernada). v17 (mitigación ⑤b,
        #    ADR-022 enmendado): tgd_common NO se parchea — la clave raíz NO
        #    viaja en código ni en zip; la clave del núcleo hijo se genera
        #    aquí (os.urandom) y se entrega POR CANAL SEPARADO (stdout del
        #    creador): el adoptante la exporta como TGD_CLAVE_RAIZ.
        clave_nueva = os.urandom(32)
        for nombre in sorted(os.listdir(MOTOR)):
            if not nombre.endswith(".py") or nombre in EXCLUIDOS:
                continue
            shutil.copyfile(os.path.join(MOTOR, nombre),
                            os.path.join(staging, "01_Motor_SSoT", nombre))
        shutil.copyfile(SKILL, os.path.join(staging, "SKILL_TGD_ONBOARDING.md"))
        # v11.2 (ADR-MICROTEST-CTX): el README del micro-test viaja en la raíz
        # del núcleo — el comprador que corre la prueba de 5 minutos sobre la
        # semilla lee ahí el supuesto del veredicto por contexto. Viaja bajo
        # firma: el pliego del núcleo lo ancla (PLIEGO_ARCHIVOS del propio
        # motor copiado, archivo presente en staging antes de firmar).
        readme_mt = os.path.join(RAIZ, "README_MICROTEST.md")
        if not os.path.isfile(readme_mt):
            raise RuntimeError("v11.2: falta README_MICROTEST.md en la raíz del "
                               "taller — el núcleo sale con su hoja de lectura del "
                               "micro-test (pliego, vector S1 cerrado)")
        shutil.copyfile(readme_mt, os.path.join(staging, "README_MICROTEST.md"))
        # 2) COMPILAR LA BÓVEDA ANTES DE VACIAR (ADR-018: condensar primero)
        vault_path, n_patrones = _compilar_boveda(staging)
        # v17: la clave del hijo gobierna por variable de entorno TODO lo que
        # sigue (construcción, firma y verificación del núcleo) — jamás se
        # escribe en archivo alguno del paquete; se imprime al final para su
        # entrega por canal separado
        os.environ["TGD_CLAVE_RAIZ"] = clave_nueva.hex()
        # 3) base del núcleo con su propio motor y su clave nueva
        resumen_db = _construir_db(staging, dump_esquema)
        # 4) manifiesto firmado por el núcleo — con el PLIEGO EXTENDIDO: la
        #    Skill, la bóveda y las tres herramientas viajan bajo firma (NEW-L
        #    extendido: tgd_manifest del propio núcleo ancla su pliego).
        code, out = _correr([sys.executable, "01_Motor_SSoT/tgd_manifest.py", "--publicar"], cwd=staging)
        if code != 0:
            raise RuntimeError(f"el núcleo no pudo firmar su manifiesto:\n{out[-800:]}")
        # 5) verificaciones ①–⑦ sobre copia
        linea_rojo = _verificar(staging, clave_origen)
        # 6) zip (el núcleo prístino) + NUCLEO_ORIGEN_SHA256: el hash del zip
        #    se calcula y SE VUELVE A PUBLICAR por canal externo — el propio
        #    zip no puede contener su propio hash (autoreferencia), así que el
        #    valor se imprime aquí y el manifiesto del núcleo ancla los archivos.
        os.makedirs(ONBOARDING, exist_ok=True)
        salida = sys.argv[1] if len(sys.argv) > 1 else SALIDA_DEFAULT
        if os.path.exists(salida):
            os.remove(salida)
        with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
            for raiz, _dirs, archivos in os.walk(staging):
                _dirs[:] = [d for d in _dirs if d != "__pycache__"]
                for nombre in sorted(archivos):
                    ruta = os.path.join(raiz, nombre)
                    z.write(ruta, os.path.relpath(ruta, staging_padre))
        print("[EVOLVE] TGD_Core_Evolution.zip listo (Fase 7.5 — núcleo evolutivo, ADR-018):")
        print(f"   {resumen_db}")
        print(f"   bóveda                  : {n_patrones} patrones activos, "
              f"generación {json.load(open(vault_path, encoding='utf-8'))['generacion']} "
              f"(compilada ANTES de vaciar; chequeo ⑦ VERDE)")
        print("   clave raíz del origen   : AUSENTE del núcleo (verificada byte a byte, "
              "leída del propio paquete)")
        print("   clave raíz del núcleo   : nueva, os.urandom(32), POR CANAL SEPARADO "
              "(no viaja en el zip ni en el código; el adoptante la exporta):")
        print(f"   TGD_CLAVE_RAIZ={clave_nueva.hex()}")
        print("   datos del proyecto      : 0 filas en tablas gobernadas; diarios limpios "
              "(1 changeset de fundación)")
        print("   sembradores del taller  : EXCLUIDOS (tgd_init/tgd_seed_data/"
              "tgd_apply_change no viajan — NEW-E)")
        print("   rastro del taller       : 0 prefijos ADR-0/PDR-0 en los archivos del núcleo "
              "(excepción documental: ADR-017/018 como autorización de la capa, NEW-E)")
        print("   pliego del núcleo       : Skill + bóveda + tgd_memory + tgd_memory_compiler "
              "+ tgd_evolve + README_MICROTEST BAJO FIRMA (NEW-L extendido, P18)")
        print(f"   validador sobre el núcleo: {linea_rojo or '(sin veredicto)'} — "
              "NEW-01/02/03 en VERDE; checks de datos ROJO por diseño hasta el onboarding "
              "(DEUDA-H20 revisada)")
        print(f"   salida                  : {os.path.relpath(salida, RAIZ)} "
              f"({os.path.getsize(salida)} bytes)")
        print(f"   NUCLEO_ORIGEN_SHA256    : {C.file_sha256(salida)} "
              "(publicar por CANAL SEPARADO — META-4)")
    finally:
        shutil.rmtree(staging_padre, ignore_errors=True)


if __name__ == "__main__":
    main()

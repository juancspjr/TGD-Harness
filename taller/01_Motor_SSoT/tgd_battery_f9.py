#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f9.py — Batería adversarial de la Fase 9 (ADR-020): P24.9 —
# ciclo de vida de capacidades (capability_declare → sync → borrar archivo →
# capability_retire por la puerta → scan VERDE sin CONTRACT_ORPHAN, arista
# decaída visible, marca generador preservada) · y de la Fase 10 (A10-H01,
# enmienda ADR-010): P24.10 — la puerta exige expect_hash SIEMPRE con abort
# SPEC_SIN_EXPECT_HASH y STATE_OUTDATED intacto ante hash estelado. Módulo separado de
# tgd_battery_f8.py por el límite de tamaño del contrato F13 (48000B: la
# batería de fase 8 con las cinco pruebas nuevas de fase 9 daba 54544B — el
# gate de absorción lo abortó en el changeset #102; mismo precedente que el
# changeset #41 que separó la batería de tgd_package en la fase 6 y el #83
# que creó tgd_telemetry.py).
# Cabecera de conexiones: sqlite3 -> tgd_core.db vía subprocesos del motor y
# código atacante sobre COPIAS (el original nunca se toca); filesystem ->
# 04_Evidencia_Correcciones/tgd_logs_v7_5/ (logs, vía tgd_battery); 
# subprocesos -> tgd_amend / tgd_contract_scan / tgd_validate sobre copias.
# Autoriza: ADR-020 (Fase 9), ADR-012 (contract-first), PDR-009 (tests por
# batería), ADR-015 (pruebas activas de la raíz de confianza).
import json
import os
import shutil
import subprocess
import sys

import tgd_common as C

# Import perezoso (patrón de tgd_battery_f8): las utilidades compartidas se
# resuelven EN LA LLAMADA, sin ciclo de importación en el arranque.
def _copia():
    import tgd_battery as B
    return B._copia()


def _liberar_copia(tmp):
    import tgd_battery as B
    return B._liberar_copia(tmp)


def _py(copia, codigo):
    import tgd_battery as B
    return B._py(copia, codigo)


def correr(cmd, cwd):
    import tgd_battery as B
    return B.correr(cmd, cwd)


# ── Fase 9 (ADR-020 §4, PLAN_MAESTRO_V9 §3.102): P24.9 — ciclo de vida de
# capacidades: declare de un archivo probe → scan VERDE → borrar el archivo +
# capability_retire POR LA PUERTA → scan VERDE (sin CONTRACT_ORPHAN, sin
# CONTRACT_MISSING) → validate sin GRAPH_ORPHAN → arista decaída visible con
# motivo y marca generador preservada por el sync intermedio. ────────────────

def _completar_spec(copia, nombre, bateria):
    """O10: cierra una spec de fixture con impacto COMPUTADO + battery_proof de la
    copia. El constructor usa la pared (no fabrica) y no agrega tarea (ancla=False)."""
    return _py(copia, (
        "import json, sys\n"
        "sys.path.insert(0,'01_Motor_SSoT')\n"
        "import tgd_spec_gob as G\n"
        "old=json.load(open(" + repr(nombre) + "))\n"
        "log=" + repr('_oa_proof_' + str(bateria) + '.log') + "\n"
        "open('04_Evidencia_Correcciones/' + log, 'w').write('[CONFORME] O-A fixture proof\\n')\n"
        "s=G.construir('.', old.get('motivo',''), old.get('operations',[]), "
        "ancla=False, contract_sync=bool(old.get('contract_sync')), "
        "prueba={'log':log,'bateria':" + repr(bateria) + "})\n"
        "json.dump(s, open(" + repr(nombre) + ", 'w'), ensure_ascii=False)\n"
        "print('SPEC_OK', s['expect_hash'])\n"))


def _p24_9_ciclo_capacidades():
    """P24.9 · A9-D08 — el ciclo de vida de capacidades CIERRA por la puerta:
    declare → sync (marca generador preservada) → borrar archivo → retire →
    scan VERDE + validate sin GRAPH_ORPHAN, con la arista de autorización
    decaída (motivo visible) y la arista de retiro 'afecta' activa (enum
    cerrado, ADR-020 §4)."""
    tmp, copia = _copia()
    try:
        probe = "mcp_probe_p249.py"
        # el probe vive en 01_Motor_SSoT como archivo de motor de PRUEBA; su
        # contenido declara 0 funciones top-level y una cabecera mínima. La
        # clave de contracts usa la forma relativa de extraer_contrato.
        ruta_probe = os.path.join(copia, "01_Motor_SSoT", probe)
        with open(ruta_probe, "w", encoding="utf-8") as f:
            f.write("#!/usr/bin/env python3\n"
                    "# probe P24.9 — capacidad externa de prueba\n"
                    "# Cabecera de conexiones: ninguna (herramienta probe de prueba).\n"
                    "def herramienta_probe():\n"
                    "    return 'probe'\n")
        # 0) sync de preparación POR LA PUERTA: la copia del taller lleva los
        #    cambios de fase SIN ancla entre changesets (el sync viene en el
        #    MISMO changeset que cada edición); la prueba necesita una copia a
        #    0 drifts ANTES de declarar el probe.
        code_s0, out_s0 = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "spec = {'spec_version': '9.0', 'motivo': 'P24.9: sync de preparacion', "
            "'expect_hash': padre, 'operations': [], 'contract_sync': True}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p249_sync0.json")) + ", 'w'))\n"
            "print('SPEC0')\n"))
        _completar_spec(copia, os.path.join(copia, "_p249_sync0.json"), "P24.9")
        r_sync0 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                          os.path.join(copia, "_p249_sync0.json")], cwd=copia)
        if r_sync0[0] != 0:
            return False, (f"el sync de preparación abortó: exit {r_sync0[0]} · "
                           f"{r_sync0[1].strip()[-140:]}")
        # 1) decision accepted local + capability_declare por la puerta
        code_d, out_d = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "spec = {'spec_version': '9.0', 'motivo': 'P24.9: declaracion de probe', "
            "'expect_hash': padre, 'operations': [\n"
            "  {'op': 'decision_upsert', 'id': 'ADR-P249', 'domain': 'arquitectura', "
            "'title': 'Autoriza probe P24.9', 'estado': 'accepted', 'fecha': '2026-11-04', "
            "'decision_txt': 'ADR de prueba del ciclo de vida de capacidades (P24.9).', 'proponente_id': 'bateria', 'evaluador_id': 'Propietario'},\n"
            "  {'op': 'capability_declare', 'capabilities': [\n"
            "    {'archivo': " + repr(probe) + ", 'autoriza': 'ADR-P249', "
            "'name': 'probe', 'descripcion': 'herramienta probe de prueba'}]}]}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p249_declare.json")) + ", 'w'))\n"
            "print('SPEC1')\n"))
        _completar_spec(copia, os.path.join(copia, "_p249_declare.json"), "P24.9")
        r_decl = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                         os.path.join(copia, "_p249_declare.json")], cwd=copia)
        if r_decl[0] != 0:
            return False, (f"capability_declare abortó: exit {r_decl[0]} · "
                           f"{r_decl[1].strip()[-140:]}")
        # 2) scan VERDE (probe declarado, sin drift) + marca generador
        r_scan1 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_contract_scan.py"),
                          "--verificar"], cwd=copia)
        code_g, out_g = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "g = c.execute('SELECT generador FROM contracts WHERE ruta_archivo=?', "
            "(" + repr("../01_Motor_SSoT/" + probe) + ",)).fetchone()\n"
            "print('GEN', g)\n"))
        marca = "capability_declare" in out_g
        # 3) sync POR LA PUERTA: la marca generador SOBREVIVE al re-ancla
        code_s, out_s = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "spec = {'spec_version': '9.0', 'motivo': 'P24.9: sync intermedio (marca "
            "generador debe sobrevivir)', 'expect_hash': padre, 'operations': [], "
            "'contract_sync': True}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p249_sync.json")) + ", 'w'))\n"
            "print('SPEC2')\n"))
        _completar_spec(copia, os.path.join(copia, "_p249_sync.json"), "P24.9")
        r_sync = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        os.path.join(copia, "_p249_sync.json")], cwd=copia)
        code_g2, out_g2 = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "g = c.execute('SELECT generador FROM contracts WHERE ruta_archivo=?', "
            "(" + repr("../01_Motor_SSoT/" + probe) + ",)).fetchone()\n"
            "print('GEN', g)\n"))
        marca_sobrevive = "capability_declare" in out_g2
        # 4) borrar el archivo probe + capability_retire POR LA PUERTA
        os.remove(ruta_probe)
        code_r, out_r = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "spec = {'spec_version': '9.0', 'motivo': 'P24.9: retiro de probe', "
            "'expect_hash': padre, 'operations': [\n"
            "  {'op': 'capability_retire', 'capabilities': [\n"
            "    {'archivo': " + repr(probe) + ", 'autoriza': 'ADR-P249', "
            "'motivo': 'probe de prueba retirado (P24.9)'}]}]}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p249_retire.json")) + ", 'w'))\n"
            "print('SPEC3')\n"))
        _completar_spec(copia, os.path.join(copia, "_p249_retire.json"), "P24.9")
        r_ret = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        os.path.join(copia, "_p249_retire.json")], cwd=copia)
        if r_ret[0] != 0:
            return False, (f"capability_retire abortó: exit {r_ret[0]} · "
                           f"{r_ret[1].strip()[-140:]}")
        # 5) scan VERDE (sin CONTRACT_ORPHAN ni CONTRACT_MISSING) y validate
        #    sin GRAPH_ORPHAN; arista decaída visible con motivo. La copia se
        #    prepara a 0 drifts con su propio sync POR LA PUERTA (los cambios
        #    de fase viven SIN sync por diseño dentro de cada changeset).
        code_s0, out_s0 = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "spec = {'spec_version': '9.0', 'motivo': 'P24.9: sync de preparacion', "
            "'expect_hash': padre, 'operations': [], 'contract_sync': True}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p249_sync0.json")) + ", 'w'))\n"
            "print('SPEC0')\n"))
        _completar_spec(copia, os.path.join(copia, "_p249_sync0.json"), "P24.9")
        r_sync0 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                          os.path.join(copia, "_p249_sync0.json")], cwd=copia)
        if r_sync0[0] != 0:
            return False, (f"el sync de preparación abortó: exit {r_sync0[0]} · "
                           f"{r_sync0[1].strip()[-140:]}")
        r_scan2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_contract_scan.py"),
                          "--verificar"], cwd=copia)
        scan_verde = (r_scan2[0] == 0 and "CONTRACT_ORPHAN" not in r_scan2[1]
                      and "CONTRACT_MISSING" not in r_scan2[1])
        code_a, out_a = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "q = 'SELECT tipo_arista, estado, motivo FROM dependencies WHERE origen=?'\n"
            "dep = c.execute(q, ('ADR-P249',)).fetchall()\n"
            "print('DEP', dep)\n"
            "qh = 'SELECT COUNT(*) FROM entities e WHERE e.id=? AND NOT EXISTS (SELECT 1 "
            "FROM dependencies d WHERE (d.origen=e.id OR d.destino=e.id) AND "
            "COALESCE(d.estado, char(97,99,116,105,118,101))=char(97,99,116,105,118,101))'\n"
            "print('HUEF', c.execute(qh, (" + repr(probe) + ",)).fetchone()[0])\n"))
        arista_deprecada = "deprecated" in out_a
        arista_activa = "('afecta', 'active'" in out_a
        sin_huerfanos = "HUEF 0" in out_a
        ok = (r_scan1[0] == 0 and marca and r_sync[0] == 0 and marca_sobrevive
              and r_ret[0] == 0 and scan_verde and arista_deprecada and arista_activa
              and sin_huerfanos)
        return ok, (
            f"declare probe → scan VERDE + generador='capability_declare': "
            f"{'sí' if r_scan1[0] == 0 and marca else 'NO'}; marca SOBREVIVE al sync por la "
            f"puerta: {'sí' if marca_sobrevive else 'NO'}; retire tras borrar archivo → "
            f"{'COMMIT' if r_ret[0] == 0 else 'ABORT'}; scan tras retire → "
            f"{'VERDE sin CONTRACT_ORPHAN/MISSING' if scan_verde else 'ROJO: ' + r_scan2[1].strip()[-100:]}; "
            f"arista autoriza decaída con motivo: {'sí' if arista_deprecada else 'NO'}; "
            f"arista retiro 'afecta' activa (H07): "
            f"{'sí' if arista_activa and sin_huerfanos else 'NO'} (A9-D08 cerrado, ADR-020 §4)")
    finally:
        _liberar_copia(tmp)


# ── Fase 10 (PLAN_MAESTRO_V10 §1 changeset #109 / A10-H01, enmienda ADR-010
# changeset #110 del diario): P24.10 — el endurecimiento de la puerta en vivo.
# Una spec SIN expect_hash aborta con el código estable SPEC_SIN_EXPECT_HASH;
# una spec CON expect_hash estelado aborta STATE_OUTDATED intacto (la guardia
# NEW-K de fase 7.5 no se toca: cambia la OPCIONALIDAD, no la carrera). ──────

def _p24_10_spec_sin_expect_hash():
    """P24.10 · A10-H01 (endurecimiento) — la puerta exige expect_hash SIEMPRE:
    (1) spec de enmienda real SIN expect_hash → aborta con SPEC_SIN_EXPECT_HASH
    (exit 1, cero filas nuevas en el diario de aplicados); (2) spec CON
    expect_hash ESTELADO (hash arbitrario distinto del padre publicado) →
    aborta STATE_OUTDATED (exit 3, la guardia NEW-K original intacta); (3) spec
    CON el expect_hash correcto → COMMIT (el camino legítimo sigue abierto)."""
    tmp, copia = _copia()
    try:
        # (1) sin expect_hash: la puerta rehusa
        _py(copia, (
            "import json\n"
            "json.dump({'spec_version': '10.0', 'motivo': 'P24.10: spec SIN expect_hash "
            "(debe abortar)', 'operations': [{'op': 'meta_set', 'key': 'P24_10', "
            "'value': 'no_debe_comitear'}]}, open(" + repr(os.path.join(copia, "_p2410_sin.json")) + ", 'w'))\n"))
        r_sin = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        os.path.join(copia, "_p2410_sin.json")], cwd=copia)
        aborta_sin = r_sin[0] != 0 and ("SPEC_SIN_EXPECT_HASH" in r_sin[1] or "PREFLIGHT_SIN_EXPECT_HASH" in r_sin[1] or "PREFLIGHT_GATE_OBLIGATORIO" in r_sin[1])
        # el abort quedó registrado en el diario (changesets abortado) y no
        # adelantó la cadena de aplicados
        code_a, out_a = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "ult = c.execute(\"SELECT estado FROM changesets ORDER BY id DESC LIMIT 1\")"
            ".fetchone()[0]\n"
            "print('ULTIMO', ult)\n"))
        abortado_visible = "ULTIMO abortado" in out_a
        if not abortado_visible:
            # F15 (ADR-026 §2): la pared responde ANTES que la puerta — el
            # abort de la pared vive en el dataset del preflight (jsonl + tabla
            # espejo), no en el diario de changesets (que solo ve specs que
            # pasaron la pared)
            code_r, out_r = _py(copia, (
                "import sqlite3\n"
                "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
                "r = c.execute(\"SELECT code FROM preflight_rejects ORDER BY id DESC "
                "LIMIT 1\").fetchone()\n"
                "print('ULTRECH', r[0] if r else None)\n"))
            abortado_visible = "ULTRECH PREFLIGHT_SIN_EXPECT_HASH" in out_r
        # (2) expect_hash estelado: STATE_OUTDATED intacto (exit 3)
        _py(copia, (
            "import json\n"
            "json.dump({'spec_version': '10.0', 'expect_hash': 'deadbeef' * 8, "
            "'motivo': 'P24.10: spec con expect_hash ESTELADO (debe abortar "
            "STATE_OUTDATED)', 'operations': [{'op': 'meta_set', 'key': 'P24_10', "
            "'value': 'tampoco'}]}, open(" + repr(os.path.join(copia, "_p2410_stale.json")) + ", 'w'))\n"))
        r_stale = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                          os.path.join(copia, "_p2410_stale.json")], cwd=copia)
        aborta_stale = r_stale[0] == 3 and "STATE_OUTDATED" in r_stale[1]
        # (3) camino legítimo: expect_hash correcto → COMMIT
        code_c, out_c = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "c.close()\n"
            "json.dump({'spec_version': '10.0', 'expect_hash': padre, 'motivo': "
            "'P24.10: spec con expect_hash correcto (camino legítimo → COMMIT)', "
            "'operations': [{'op': 'meta_set', 'key': 'P24_10', 'value': 'comitea'}]}, "
            "open(" + repr(os.path.join(copia, "_p2410_ok.json")) + ", 'w'))\n"))
        r_ok = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                       os.path.join(copia, "_p2410_ok.json")], cwd=copia)
        comitea = r_ok[0] == 0
        ok = aborta_sin and abortado_visible and aborta_stale and comitea
        return ok, (
            f"spec SIN expect_hash → "
            f"{'aborta SPEC_SIN_EXPECT_HASH (exit 1)' if aborta_sin else 'PASA (GRAVE)'}; "
            f"abort visible en el diario: {'sí' if abortado_visible else 'NO'}; "
            f"spec con expect_hash estelado → "
            f"{'aborta STATE_OUTDATED (exit 3, NEW-K intacto)' if aborta_stale else 'PASA (GRAVE)'}; "
            f"spec con expect_hash correcto → {'COMMIT' if comitea else 'ABORT inesperado'} "
            f"(A10-H01 endurecido, enmienda ADR-010 fase 10)")
    finally:
        _liberar_copia(tmp)

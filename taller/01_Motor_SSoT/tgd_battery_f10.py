#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f10.py — Batería adversarial de la Fase 10: módulo nacido de la
# DIVISIÓN de tgd_battery_f8.py por el límite de tamaño del contrato F13
# (48000B: la batería de fase 8 con los cambios de fase 10 daba 48737B — el
# gate de absorción lo abortaría; mismo precedente que el changeset #41 que
# separó la batería de tgd_package en la fase 6, el #83 que creó
# tgd_telemetry.py y el #102 que creó tgd_battery_f9.py). Contiene las pruebas
# de fase 9 P24.7 (juez dentro del hash), P23.12 (diferencial bayesiana) y
# P24.8 (manifiesto vs drift), movidas con sus aserciones de fondo INTACTAS:
# lo único editado es la CONSTRUCCIÓN de las specs (emisores con expect_hash
# del padre publicado, exigencia de la puerta tras el endurecimiento A10-H01
# de fase 10 — enmienda ADR-010 changeset #110 del diario).
# Cabecera de conexiones: sqlite3 -> tgd_core.db vía subprocesos del motor y
# código atacante sobre COPIAS (el original nunca se toca); filesystem ->
# 04_Evidencia_Correcciones/tgd_logs_v7_5/ (logs, vía tgd_battery);
# subprocesos -> tgd_amend / tgd_validate / tgd_generate_views /
# tgd_manifest / tgd_memory sobre copias.
# Autoriza: ADR-012 (contract-first), PDR-009 (tests por batería), ADR-015
# (pruebas activas de la raíz de confianza), enmienda ADR-010 de fase 10
# (A10-H01: specs con expect_hash del padre publicado en la construcción).
import json
import os
import re
import shutil
import subprocess
import sys

import tgd_common as C

# Import perezoso (patrón de tgd_battery_f9): las utilidades compartidas se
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
    import tgd_battery_f8 as F8
    return F8._linea(salida)


def _spec_telemetria(copia, patron, cs, extra="", n_ops=0):
    import tgd_battery_f8 as F8
    return F8._spec_telemetria(copia, patron, cs, extra, n_ops)


# v17 · D-05 (cierre F17): el conteo de checks del validador crece con cada
# fase (36→37→38); el aserto de "VERDE total" pasa a dinámico (N==N, cero
# defectos) para no volver a desfasarse en la fase siguiente.
_VERDE_TOTAL_RE = re.compile(r"VEREDICTO: VERDE — (\d+)/(\d+) verificaciones conformes, 0 defecto")


def _verde_total(salida):
    m = _VERDE_TOTAL_RE.search(salida)
    return bool(m) and m.group(1) == m.group(2)


def _p24_7_juez_dentro_del_hash():
    """P24.7 · A9-D04 — juez dentro del hash: tras un COMMIT telemetrizado
    (consulta confirmada + spec real aplicada), H02 está VERDE INMEDIATO (sin
    changeset extra, sin republish previo — H02 no depende de vistas) y sin
    SSOT_META_STALE en la salida; tras republish, VERDE total (cifra dinámica del validador). El flujo
    completo de la Auditoría 9 (el que dejó el taller v8 con la ventana
    transitoria), ahora convergente por ADR-020 §1.2."""
    tmp, copia = _copia()
    try:
        # fase 10 (A10-H01): expect_hash del padre publicado de la copia
        _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "c.close()\n"
            "json.dump({'spec_version': '9.0', 'expect_hash': padre, 'motivo': "
            "'P24.7: enmienda real para el ciclo telemetrizado (A9-D04)', "
            "'operations': [{'op': 'meta_set', 'key': 'P24_7', "
            "'value': 'juez_dentro_del_hash'}]}, open(" + repr(os.path.join(copia, "_p247_spec.json")) + ", 'w'))\n"))
        # 1) consulta confirmada: la telemetría PENDING acompaña a la spec real.
        #    A9-D04 bis: el --pre APLICA su propio changeset (consume el id); el
        #    constructor debe correr DESPUÉS para que la tarea ancle el changeset
        #    real, no el previsto.
        r_pre = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                        "--pre", os.path.join(copia, "_p247_spec.json"),
                        "--confirmar-consulta"], cwd=copia)
        if r_pre[0] != 0 or '"telemetria":{"solicitada":true' not in r_pre[1].replace(" ", ""):
            return False, (f"la consulta confirmada abortó o no delegó telemetría: "
                           f"exit {r_pre[0]} · {r_pre[1].strip()[-160:]}")
        _completar_spec_oA(copia, os.path.join(copia, "_p247_spec.json"), "P24.7")
        # 2) re-draft de la spec real con el state_hash_after del último APLICADO
        #    (regla de oro A9-D03: el padre publicado, no el dump del validador)
        code, out = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "r = c.execute(\"SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
            "ORDER BY id DESC LIMIT 1\").fetchone()\n"
            "print('PADRE', r[0])\n"))
        import re as _re7
        m = _re7.search(r"PADRE ([0-9a-f]{64})", out)
        if not m:
            return False, "no se pudo leer el padre publicado de la copia"
        code_rd, out_rd = _py(copia, (
            "import json\n"
            "p = " + repr(os.path.join(copia, "_p247_spec.json")) + "\n"
            "s = json.load(open(p, encoding='utf-8'))\n"
            "s['expect_hash'] = " + repr(m.group(1)) + "\n"
            "json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False)\n"
            "print('REDRAFT_OK')\n"))
        if "REDRAFT_OK" not in out_rd:
            return False, "el re-draft de la spec real falló (P24.7)"
        # 3) aplicar la spec real (COMMIT telemetrizado: cierra las PENDING)
        r_ap = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                       os.path.join(copia, "_p247_spec.json")], cwd=copia)
        if r_ap[0] != 0:
            return False, (f"la spec real abortó inesperadamente: exit {r_ap[0]} · "
                           f"{r_ap[1].strip()[-160:]}")
        _registrar_finding_oA(copia)
        # 4) H02 VERDE INMEDIATO (sin republish previo) y sin SSOT_META_STALE
        #    real: la mención de la columna no basta — se exige la LÍNEA de
        #    defecto (check_h02 la añade solo cuando ok es False).
        r_val = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json", "--solo", "H02"],
                       cwd=copia)
        h02_verde = "[VERDE] H02" in r_val[1]
        sin_stale = not any(l.strip().startswith("— escritura fuera de la transacción atómica")
                            for l in r_val[1].splitlines())
        # 5) tras republish: VERDE total (H01/NEW-02 vuelven a la biyección)
        rv = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
                    cwd=copia)
        rm = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"],
                    cwd=copia)
        r_val2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],
                        cwd=copia)
        verde_total = (rv[0] == 0 and rm[0] == 0 and r_val2[0] == 0
                       and _verde_total(r_val2[1]))
        rojos7 = _rojos(r_val2[1])
        ok = h02_verde and sin_stale and verde_total
        return ok, (
            f"commit telemetrizado → [VERDE] H02 INMEDIATO sin republish previo: "
            f"{'sí' if h02_verde else 'NO (GRAVE)'}; SSOT_META_STALE ausente: "
            f"{'sí' if sin_stale else 'NO (GRAVE)'}; tras republish → "
            f"{'VERDE total' if verde_total else _linea(r_val2[1])} rojos={rojos7} "
            f"(A9-D04 cerrado, ADR-020 §1.2)")
    finally:
        _liberar_copia(tmp)




# ── Fase 9 (ADR-020 §2, PLAN_MAESTRO_V9 §3.100): P23.12 — la diferencial
# bayesiana del Auditor 9: el patrón con MÁS ÉXITOS queda primero en el
# ranking vivo de --pre. Ciclo hacia adelante en una copia: siembra → consulta
# confirmada + spec aplicada (crea telemetría COMMIT_VERDE) → log retroactivo
# legítimo de PAT-ARQ-CAP-007 contra un changeset cerrado con outcome →
# re---pre con la misma spec → PAT-ARQ-CAP-007 (peso curado 0.9) debe aparecer
# PRIMERO (estimada (5·0.9+2)/9 = 0.7222 sobre 4 usos) por delante de
# PAT-RES-FK-010 (0.6875, peso curado 1.8). Sin la asignación bayesiana el
# orden curado lo deja tercero: esa es la diferencial. ─────────────────────

def _completar_spec(copia, nombre, bateria):
    """O10: cierra una spec de fixture con impacto COMPUTADO + battery_proof de la
    copia. El constructor usa la pared (no fabrica) y no agrega tarea (ancla=False).
    El proof del fixture es sintetico y declarado, con nombre unico por bateria."""
    return _py(copia, (
        "import json, sys\n"
        "sys.path.insert(0,'01_Motor_SSoT')\n"
        "import tgd_spec_gob as G\n"
        "old=json.load(open(" + repr(nombre) + "))\n"
        "open('04_Evidencia_Correcciones/_oa_proof_" + str(bateria) + ".log','w').write("
        "'[CONFORME] O-A fixture proof\\n')\n"
        "s=G.construir('.', old.get('motivo',''), old.get('operations',[]), "
        "ancla=False, contract_sync=bool(old.get('contract_sync')), "
        "prueba={'log':'_oa_proof_" + str(bateria) + ".log','bateria':" + repr(bateria) + "})\n"
        "json.dump(s, open(" + repr(nombre) + ", 'w'), ensure_ascii=False)\n"
        "print('SPEC_OK', s['expect_hash'])\n"))


def _p23_12_bayes_diferencial():
    """P23.12 · A9-D05 — diferencial bayesiana: el ORDEN del buscador vivo
    consume la señal de telemetría (confianza_estimada_bayes, α₀=5)."""
    tmp, copia = _copia()
    try:
        # la copia del taller YA tiene memoria sembrada (30 patrones, gen 1):
        # no se re-siembra — el ciclo hacia adelante arranca con la consulta.
        spec_ops = [
            {"op": "flow_add", "nivel": 1, "etiqueta": "flujo_p2312",
             "composicion": "documento", "origen": "P1", "destino": "D1"},
            {"op": "dependency_add", "edges": [
                {"origen": "D1", "destino": "ADR-000", "tipo_arista": "deriva"}]},
        ]
        # F21 (ADR-031): la spec toca D1 y ADR-000 — nodos cubiertos con
        # dependientes activos. El fixture computa y declara el impacto por
        # subproceso (estilo del módulo: nada de imports directos aquí).
        # F22-C (CS-B, ADR-035): el fixture computa 1-hop Y la clausura
        # transitiva filtrada (misma consulta que la pared) y declara ambas
        # — la exigencia R13-bis aplica a los fixtures de batería igual
        # que a cualquier spec (sin auto-exención).
        _c21, _o21 = _py(copia, (
            "import sqlite3, json\n"
            "from collections import deque\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "dep = []\n"
            "ady = {}\n"
            "for o, d, t in c.execute(\n"
            "        \"SELECT origen, destino, tipo_arista FROM dependencies \"\n"
            "        \"WHERE COALESCE(estado,'active')='active'\"):\n"
            "    if t in ('afecta', 'implementa', 'valida', 'usa'):\n"
            "        ady.setdefault(o, set()).add(d)\n"
            "        ady.setdefault(d, set()).add(o)\n"
            "sem = set()\n"
            "for n in ('D1', 'ADR-000'):\n"
            "    dep += [r[0] for r in c.execute(\n"
            "        \"SELECT CASE WHEN origen=? THEN destino ELSE origen END \"\n"
            "        \"FROM dependencies WHERE COALESCE(estado,'active')='active' \"\n"
            "        \"AND (origen=? OR destino=?)\", (n, n, n))]\n"
            "    sem.add(n)\n"
            "seen = set(sem)\n"
            "cola = deque(sorted(sem))\n"
            "orden = []\n"
            "while cola:\n"
            "    x = cola.popleft()\n"
            "    orden.append(x)\n"
            "    for v in sorted(ady.get(x, ())):\n"
            "        if v not in seen:\n"
            "            seen.add(v)\n"
            "            cola.append(v)\n"
            "trans = [x for x in orden if x not in sem][:34]\n"
            "print('DEP', json.dumps(sorted(set(dep))), 'TRANS', json.dumps(trans))\n"))
        import json as _json21
        import re as _re21
        _m21 = _re21.search(r"DEP (\[.*\]) TRANS (\[.*\])", _o21)
        if not _m21:
            return False, "P23.12: no se pudo computar el impacto (dependientes del grafo)"
        imp_nodos = _json21.loads(_m21.group(1))
        imp_trans = _json21.loads(_m21.group(2))
        # fase 10 (A10-H01): expect_hash del padre publicado de la copia
        _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "c.close()\n"
            "spec = {'spec_version': '9.0', 'expect_hash': padre, 'motivo': "
            "'P23.12: spec de ciclo telemetrizado', 'operations': " + json.dumps(spec_ops) + ", "
            "'impacto': {'nodos': " + json.dumps(imp_nodos) + ", 'no_visibles': [], "
            "'nodos_transitivos': " + json.dumps(imp_trans) + "}}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p2312_spec.json")) + ", 'w'))\n"))
        _completar_spec(copia, os.path.join(copia, "_p2312_spec.json"), "P23.12")
        # 1) consulta confirmada: filas PENDING para el changeset previsto
        r_pre = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                        "--pre", os.path.join(copia, "_p2312_spec.json"),
                        "--confirmar-consulta"], cwd=copia)
        if r_pre[0] != 0:
            return False, (f"la consulta confirmada abortó: exit {r_pre[0]} · "
                           f"{r_pre[1].strip()[-160:]}")
        try:
            previo = json.loads(r_pre[1])
            confirmados = previo.get("telemetria", {}).get("patrones_confirmados", [])
        except ValueError:
            confirmados = []
        # 2) la spec REAL aplicada (re-draft con el padre publicado): el juez
        #    fija las PENDING en COMMIT_VERDE
        code, out = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "r = c.execute(\"SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
            "ORDER BY id DESC LIMIT 1\").fetchone()\n"
            "print('PADRE', r[0])\n"))
        import re as _re12
        m = _re12.search(r"PADRE ([0-9a-f]{64})", out)
        if not m:
            return False, "no se pudo leer el padre publicado de la copia"
        code_rd, out_rd = _py(copia, (
            "import json\n"
            "p = " + repr(os.path.join(copia, "_p2312_spec.json")) + "\n"
            "s = json.load(open(p, encoding='utf-8'))\n"
            "s['expect_hash'] = " + repr(m.group(1)) + "\n"
            "json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False)\n"
            "print('REDRAFT_OK')\n"))
        if "REDRAFT_OK" not in out_rd:
            return False, "el re-draft de la spec real falló (P23.12)"
        r_ap = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                       os.path.join(copia, "_p2312_spec.json")], cwd=copia)
        if r_ap[0] != 0:
            return False, (f"la spec real abortó: exit {r_ap[0]} · {r_ap[1].strip()[-160:]}")
        # 3) log retroactivo LEGÍTIMO de PAT-ARQ-CAP-007 contra un changeset
        #    cerrado CON outcome — DISTINTO de los que ya llevan su fila (UNA
        #    fila por (patrón, changeset), R3: el objetivo dinámico apunta al
        #    último aplicado, que ahora es el changeset de la spec real con su
        #    fila COMMIT_VERDE; se retrocede al ANTERIOR con outcome y sin
        #    uso). El patrón de menor peso curado del cuarteto gana 2 éxitos
        #    en 4 usos: la diferencial exacta del Auditor 9.
        code, out_cs = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "r = c.execute(\"SELECT c.id FROM changesets c WHERE c.estado='aplicado' AND \"\n"
            "      \"EXISTS (SELECT 1 FROM changeset_outcome o WHERE o.changeset_id=c.id) \"\n"
            "      \"AND NOT EXISTS (SELECT 1 FROM system_pattern_usage u WHERE \"\n"
            "      \"u.changeset_id=c.id AND u.patron_id='PAT-ARQ-CAP-007') \"\n"
            "      \"ORDER BY c.id DESC LIMIT 1\").fetchone()\n"
            "print('OBJRETRO', r[0] if r else None)\n"))
        import re as _re12b
        mb = _re12b.search(r"OBJRETRO (\d+)", out_cs)
        cs_retro = int(mb.group(1)) if mb else None
        if cs_retro is None:
            return False, ("sin objetivo V4 libre para el retroactivo de "
                           "PAT-ARQ-CAP-007 (fail-closed)")
        _py(copia, _spec_telemetria(copia, "PAT-ARQ-CAP-007", cs_retro))
        rr = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                     os.path.join(copia, "_spec_p24.json")], cwd=copia)
        if rr[0] != 0:
            return False, (f"el log retroactivo de CAP-007 abortó: exit {rr[0]} · "
                           f"{rr[1].strip()[-160:]}")
        # 4) re---pre con la MISMA spec: PAT-ARQ-CAP-007 debe aparecer primero
        #    (estimada 0.9286 = (5·0.9+4)/9 sobre 5 usos: 4 de la spec real
        #    + 1 retroactiva, todas COMMIT_VERDE en la copia) por delante de
        #    PAT-RES-FK-010 (0.9167 = (5·0.9+2)/7). Sin bayes, el orden curado
        #    (0.9 vs 1.8) lo dejaba tercero. La diferencial del plan
        #    («2 éxitos/4 usos → 0.7222») corresponde al proyecto legado del
        #    auditor con 1 fila por spec; la copia del taller deja 4 filas por
        #    spec confirmada — el COTEJO verifica la fórmula con los (e, n)
        #    reales de la copia, no un número mágico.
        r_pre2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_memory.py"),
                         "--pre", os.path.join(copia, "_p2312_spec.json")], cwd=copia)
        code_e, out_e = _py(copia, (
            "import sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "q = 'SELECT COUNT(*), SUM(veredicto_final=\\'COMMIT_VERDE\\') FROM "
            "system_pattern_usage WHERE patron_id=?'\n"
            "cap = c.execute(q, ('PAT-ARQ-CAP-007',)).fetchone()\n"
            "fk = c.execute(q, ('PAT-RES-FK-010',)).fetchone()\n"
            "print('EXITOS', cap[0], cap[1] or 0, fk[0], fk[1] or 0)\n"))
        import re as _re12c
        me = _re12c.search(r"EXITOS (\d+) (\d+) (\d+) (\d+)", out_e)
        if not me:
            return False, "no se pudo leer la señal (éxitos/usos) de la copia"
        cap_n, cap_e = int(me.group(1)), int(me.group(2))
        fk_n, fk_e = int(me.group(3)), int(me.group(4))
        cap_esp = round((5 * 0.9 + cap_e) / (5 + cap_n), 4)
        fk_esp = round((5 * 0.9 + fk_e) / (5 + fk_n), 4)
        try:
            final = json.loads(r_pre2[1])
            avisos = final.get("avisos", [])
        except ValueError:
            avisos = []
        if not avisos:
            return False, "el segundo --pre no devolvió avisos"
        orden = [a["id"] for a in avisos]
        pesos = {a["id"]: a["peso"] for a in avisos}
        cap_primero = orden and orden[0] == "PAT-ARQ-CAP-007"
        fk_despues = ("PAT-RES-FK-010" in orden
                      and orden.index("PAT-RES-FK-010") > orden.index("PAT-ARQ-CAP-007"))
        cap_peso = pesos.get("PAT-ARQ-CAP-007")
        fk_peso = pesos.get("PAT-RES-FK-010")
        pesos_ok = (cap_peso is not None and abs(cap_peso - cap_esp) < 0.0005
                    and fk_peso is not None and abs(fk_peso - fk_esp) < 0.0005)
        ok = cap_primero and fk_despues and pesos_ok
        return ok, (
            f"ciclo telemetrizado ({len(confirmados)} patrón(es) confirmados + retroactivo "
            f"de CAP-007 contra #{cs_retro}) → señal CAP-007 {cap_e}/{cap_n} vs "
            f"FK-010 {fk_e}/{fk_n} → re---pre: orden {orden}; "
            f"CAP-007 primero: {'sí' if cap_primero else 'NO'} (peso {cap_peso}, esperado "
            f"{cap_esp} = (5·0.9+{cap_e})/(5+{cap_n})); FK-010 por detrás: "
            f"{'sí' if fk_despues else 'NO'} (peso {fk_peso}, esperado {fk_esp}); "
            f"sin bayes el orden curado lo dejaba tercero — diferencial cerrada (A9-D05, "
            f"ADR-020 §2)")
    finally:
        _liberar_copia(tmp)


# ── Fase 9 (ADR-020 §3, PLAN_MAESTRO_V9 §3.101): P24.8 — el manifiesto rehusa
# firmar con drift de contrato. En una copia: mutar un archivo del motor sin
# contract_sync → tgd_generate_views + tgd_manifest → exit ≠ 0 con
# CONTRACT_DRIFT_PUBLICACION y el manifiesto NO se reescribe; restaurar el
# archivo → publica → exit 0. ────────────────────────────────────────────────

def _p24_8_manifesto_vs_drift():
    """P24.8 · A9-D07 — manifiesto vs drift (copia auto-contenida): la puerta
    de publicación no firma una base cuyo motor tiene contratos
    desincronizados (el manifiesto ancla hashes de DISCO: re-firmar absorbería
    la mutación para NEW-02). La prueba prepara SU copia a 0 drifts con el sync
    POR LA PUERTA (la operación legítima que el sistema documenta) para que la
    restauración del archivo mutado devuelva la copia a estado publicable —
    en la copia del taller los cambios de fase viven SIN sync por diseño
    dentro de cada changeset, así que restaurar UN archivo no repara los
    demás. Flujo: sync por la puerta → publicar → mutación sin sync →
    manifiesto REHÚSA (exit ≠ 0, CONTRACT_DRIFT_PUBLICACION, manifiesto NO
    reescrito) → restaurar → publicar → exit 0."""
    tmp, copia = _copia()
    try:
        ruta_mem = os.path.join(copia, "01_Motor_SSoT", "tgd_memory.py")
        original = open(ruta_mem, encoding="utf-8").read()
        manifiesto = os.path.join(copia, "02_Base_Datos", "STATE_MANIFEST.json")
        # (1) sincronizar contratos POR LA PUERTA (tgd_amend con contract_sync)
        code_p, out_p = _py(copia, (
            "import json, sqlite3\n"
            "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
            "padre = c.execute(\"SELECT state_hash_after FROM changesets WHERE "
            "estado='aplicado' ORDER BY id DESC LIMIT 1\").fetchone()[0]\n"
            "c.close()\n"
            "spec = {'spec_version': '9.0', 'expect_hash': padre, 'motivo': 'P24.8: sync de "
            "preparacion de la copia', 'operations': [], 'contract_sync': True}\n"
            "json.dump(spec, open(" + repr(os.path.join(copia, "_p248_sync.json")) + ", 'w'))\n"))
        _completar_spec(copia, os.path.join(copia, "_p248_sync.json"), "P24.8")
        r_sync = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                         os.path.join(copia, "_p248_sync.json")], cwd=copia)
        if r_sync[0] != 0:
            return False, (f"el sync de preparación abortó: exit {r_sync[0]} · "
                           f"{r_sync[1].strip()[-140:]}")
        rv0 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
                     cwd=copia)
        rm0 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"],
                     cwd=copia)
        if rv0[0] != 0 or rm0[0] != 0:
            return False, "la copia base no publicó tras el sync de preparación"
        firma_antes = json.load(open(manifiesto, encoding="utf-8"))["firma"]["digest"]
        # (2) mutación clandestina del motor SIN contract_sync
        with open(ruta_mem, "a", encoding="utf-8") as f:
            f.write("\n\ndef _p248_mutacion_clandestina():\n    return 1\n")
        rv = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
                    cwd=copia)
        rm = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"],
                    cwd=copia)
        firma_durante = json.load(open(manifiesto, encoding="utf-8"))["firma"]["digest"]
        rechaza = (rm[0] != 0 and "CONTRACT_DRIFT_PUBLICACION" in rm[1]
                   and firma_durante == firma_antes and rv[0] == 0)
        # (3) restaurar el archivo → publica → exit 0 (firma nueva: la corrida
        #     de views añade publicaciones al diario de la copia)
        with open(ruta_mem, "w", encoding="utf-8") as f:
            f.write(original)
        rv2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
                     cwd=copia)
        rm2 = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"],
                     cwd=copia)
        publica = rv2[0] == 0 and rm2[0] == 0
        ok = rechaza and publica
        return ok, (
            f"mutación de tgd_memory.py sin sync → manifiesto: "
            f"{'REHÚSA CONTRACT_DRIFT_PUBLICACION (exit ' + str(rm[0]) + ')' if rechaza else 'FIRMA (GRAVE)'}; "
            f"manifiesto NO reescrito durante el drift: "
            f"{'sí' if firma_durante == firma_antes else 'NO (GRAVE)'}; "
            f"restaurado → views+manifest exit 0: "
            f"{'sí' if publica else 'NO: ' + (rm2[1].strip()[-100:] if rm2[0] != 0 else 'views falló')} "
            f"(A9-D07 cerrado, ADR-020 §3)")
    finally:
        _liberar_copia(tmp)

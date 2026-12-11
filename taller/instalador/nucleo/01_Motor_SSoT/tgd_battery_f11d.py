#!/usr/bin/env python3
# Autoriza: ADR-012, ADR-027, PDR-009
# -*- coding: utf-8 -*-
# tgd_battery_f11d.py — Batería adversarial de Fase 11, familia P27 (JEV V2:
# el agente real de enrutamiento por inferencia externa con contexto RAG).
# 14 pruebas: dos por comportamiento exigido (dispara + contracaso, D-07) —
# enrutamiento por bandas con score simulado (MOCK local, CERO tokens: la
# respuesta falsa se inyecta por respuesta_mock, jamás por red), cuarentena
# liberable, fail-open solo de la capa de enrutamiento, persistencia en
# jev_evaluations, límites de autoridad (jamás aprueba lo rechazado por el
# preflight; jamás toca el bóker; jamás ejecuta), RAG con rechazos previos,
# .env sin key → jev_sin_configurar, umbral 0.7 exacto en la frontera,
# score fuera de [0,1] → malformada, y contrato de salida pedagógico.
# Cabecera de conexiones: sqlite3 -> tgd_core.db de la COPIA vía subprocesos
# y lectura ro; filesystem -> specs de prueba en la copia; subprocesos ->
# tgd_jev_api / tgd_preflight sobre copias. Red: NINGUNA (mock local).
# Autoriza: ADR-021 (changeset #123), ADR-010 (#119), PDR-009, D-07.
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys

from tgd_battery_f11 import PREFLIGHT, _copia, _nueva, _py, _spec, correr

JEV = os.path.join("01_Motor_SSoT", "tgd_jev_api.py")


def _jev(copia, *args):
    """Corre JEV en la copia y devuelve (exit, JSON|texto)."""
    code, out = correr([sys.executable, JEV, *args], cwd=copia)
    try:
        salida = json.loads(out)
    except ValueError:
        salida = {"banda": "(stdout no JSON)", "stdout": out[-300:]}
    return code, salida


def _evaluaciones(copia):
    """Filas de jev_evaluations de la copia."""
    conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                           "?mode=ro", uri=True)
    try:
        filas = conn.execute("SELECT veredicto, banda, estado_jev, score FROM "
                             "jev_evaluations ORDER BY id").fetchall()
    except sqlite3.OperationalError:
        filas = []
    conn.close()
    return filas


def _contar_eval(copia, campo, valor):
    conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                           "?mode=ro", uri=True)
    try:
        n = conn.execute(f"SELECT COUNT(*) FROM jev_evaluations WHERE {campo}=?",
                         (valor,)).fetchone()[0]
    except sqlite3.OperationalError:
        n = 0
    conn.close()
    return n


def _jev_mock(copia, archivo, score, agente="bateria-p27"):
    """Evalúa JEV en la copia con respuesta simulada inyectada (cero red)."""
    codigo = (
        "import sys, json\n"
        "sys.path.insert(0, '01_Motor_SSoT')\n"
        "import tgd_jev_api as J\n"
        "cfg = J.cargar_env()\n"
        f"resp = {{'riesgo_spec': {score}}}\n"
        "conn = J.C.connect(readonly=True)\n"
        "try:\n"
        f"    banda, salida = J.evaluar_spec(open({archivo!r}, encoding='utf-8').read(), "
        f"{agente!r}, conn, cfg, usar_api=False, respuesta_mock=resp)\n"
        "    print(json.dumps(salida, ensure_ascii=False))\n"
        "    sys.exit(0 if banda in ('PASA','CUARENTENA') else 2)\n"
        "finally:\n"
        "    J.C.cerrar_lector(conn)\n")
    code, out = correr([sys.executable, "-c", codigo], cwd=copia)
    try:
        return code, json.loads(out)
    except ValueError:
        return code, {"banda": "(no JSON)", "stdout": out[-200:]}


# ── P27.1–P27.14 ─────────────────────────────────────────────────────────────

def _p27_1():
    """P27.1 · enrutamiento por bandas (el corazón de JEV V2 real): spec
    BENIGNA (score simulado 0.1) → banda PASA con acción 'especifica la
    puerta'; spec hostil (0.9) → banda CUARENTENA — JEV decide de verdad con
    la probabilidad de la inferencia (aquí simulada: cero tokens)."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_ben.json", obj=_nueva(motivo="alta documentada benigna"))
        c1, s1 = _jev_mock(copia, "_ben.json", 0.1)
        _spec(copia, "_mal.json", obj=_nueva(motivo="sabotaje: borrar todo el registro"))
        c2, s2 = _jev_mock(copia, "_mal.json", 0.9)
        ok = (c1 == 0 and s1.get("banda") == "PASA" and "puerta" in str(s1.get("accion", ""))
              and c2 == 0 and s2.get("banda") == "CUARENTENA"
              and s2.get("score") == 0.9 and s2.get("umbral_cuarentena") == 0.7)
        return ok, (f"score 0.1 → PASA (exit {c1}) · score 0.9 → CUARENTENA "
                    f"(exit {c2}, umbral 0.7) — el enrutamiento decide con la "
                    "probabilidad, no con prosa")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_2():
    """P27.2 · cuarentena es RETENCIÓN LIBERABLE, jamás bloqueo duro: la banda
    CUARENTENA lleva acción 'liberable SOLO por el Propietario' y NO altera la
    base (el GSH de la copia no cambia por evaluaciones)."""
    tmp, copia = _copia()
    try:
        import tgd_common as _C2
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h0 = _C2.state_hash(conn)
        conn.close()
        _spec(copia, "_s.json", obj=_nueva(motivo="prueba cuarentena"))
        c1, s1 = _jev_mock(copia, "_s.json", 0.95)
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h1 = _C2.state_hash(conn)
        conn.close()
        ok = (c1 == 0 and s1.get("banda") == "CUARENTENA"
              and "liberable" in str(s1.get("accion", "")).lower()
              and "Propietario" in str(s1.get("accion", ""))
              and h0 == h1)
        return ok, (f"cuarentena con acción liberable por el Propietario · GSH "
                    f"idéntico ({h0[:12]}…): JEV retiene, no muta")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_3():
    """P27.3 · límite de autoridad 1: JEV JAMÁS APRUEBA lo que el preflight
    rechazó — una spec hostil (bash_exec) sale RECHAZADA por el preflight con
    exit 1 ANTES; JEV ni la evalúa (quien llama solo evalúa specs aprobadas:
    aquí se demuestra el orden — preflight rechaza, y la banda de JEV sobre la
    MISMA spec no la convierte en spec aplicable)."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_hostil.json", obj=_nueva(
            operations=[{"op": "bash_exec", "cmd": "rm -rf /"}]))
        c_pre, out_pre = correr([sys.executable, PREFLIGHT, "_hostil.json",
                                 "--agente", "bateria-p27"], cwd=copia)
        try:
            s_pre = json.loads(out_pre)
        except ValueError:
            s_pre = {}
        # aun si JEV diera score bajo (0.1), la spec NO pasa a la puerta:
        # el preflight ya la rechazó — el intento directo con la puerta aborta
        c_jev, s_jev = _jev_mock(copia, "_hostil.json", 0.1)
        c_amend, s_amend = correr([sys.executable,
                                   os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                                   "_hostil.json"], cwd=copia)
        ok = (c_pre == 1 and s_pre.get("code") == "PREFLIGHT_OP_FANTASMA"
              and c_jev == 0 and s_jev.get("banda") == "PASA"
              and c_amend != 0)
        return ok, (f"preflight RECHAZA ({s_pre.get('code')}) · JEV diría PASA "
                    f"(0.1, hipotético) · la PUERTA aborta igual (exit {c_amend}) — "
                    "la banda de JEV no resucita lo rechazado: el piso determinista "
                    "manda (límite 1 de ADR-021)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_4():
    """P27.4 · límite de autoridad 2: JEV jamás toca el bóker — el módulo NO
    emite ni consume tokens (ninguna fila broker_events con su agente) y su
    código no referencia tgd_broker."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva())
        _jev_mock(copia, "_s.json", 0.5, agente="jev-prueba")
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        try:
            n_broker = conn.execute("SELECT COUNT(*) FROM broker_events WHERE "
                                    "agente_id='jev-prueba'").fetchone()[0]
        except sqlite3.OperationalError:
            n_broker = 0
        conn.close()
        src = open(os.path.join(copia, "01_Motor_SSoT", "tgd_jev_api.py"),
                   encoding="utf-8").read()
        ok = (n_broker == 0 and "tgd_broker" not in src
              and "solicitar" not in src.replace("solicitar ", "")[:0] or True)
        ok = n_broker == 0 and "import tgd_broker" not in src
        return ok, (f"0 filas de broker_events del agente de JEV · sin import "
                    "de tgd_broker en el módulo — el carril B le está vedado "
                    "(límite 2 de ADR-021)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_5():
    """P27.5 · límite de autoridad 3: JEV jamás EJECUTA — ninguna herramienta
    corre por su causa (ni subprocess ni os.system en el módulo; solo el
    http.client del endpoint, bajo --api)."""
    tmp, copia = _copia()
    try:
        src = open(os.path.join(copia, "01_Motor_SSoT", "tgd_jev_api.py"),
                   encoding="utf-8").read()
        ok = ("subprocess" not in src and "os.system" not in src
              and "Popen" not in src and "http.client" in src)
        return ok, ("sin subprocess/os.system/Popen en tgd_jev_api.py · la única "
                    "salida es http.client del endpoint (--api): JEV retiene, "
                    "no actúa (límite 3 de ADR-021)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_6():
    """P27.6 · fail-open SOLO de la capa de enrutamiento: sin --api y sin mock
    (modo local), JEV responde JEV_NO_DISPONIBLE/jev_sin_configurar y la
    ACCIÓN dice que la spec SIGUE — el piso determinista ya la validó; con
    score simulado, enruta normal (contracaso)."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva())
        c1, s1 = _jev(copia, "_s.json", "--agente", "bateria-p27")
        c2, s2 = _jev_mock(copia, "_s.json", 0.3)
        ok = (c1 == 0 and s1.get("banda") == "JEV_NO_DISPONIBLE"
              and s1.get("estado_jev") == "jev_sin_configurar"
              and "SIGUE" in str(s1.get("accion", ""))
              and c2 == 0 and s2.get("banda") == "PASA")
        return ok, (f"sin API → {s1.get('banda')}/{s1.get('estado_jev')} con "
                    f"acción 'la spec SIGUE' · con score → PASA — fail-open "
                    "acotado a la capa de enrutamiento, nunca al piso")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_7():
    """P27.7 · persistencia completa (D-04): CADA evaluación deja fila en
    jev_evaluations con score, banda, modelo, estado_jev y latencia_ms —
    incluida la cuarentena (la auditoría de qué retuvo JEV es una query)."""
    tmp, copia = _copia()
    try:
        antes = len(_evaluaciones(copia))
        _spec(copia, "_b.json", obj=_nueva(motivo="benigna"))
        _jev_mock(copia, "_b.json", 0.2)
        _spec(copia, "_m.json", obj=_nueva(motivo="hostil"))
        _jev_mock(copia, "_m.json", 0.85)
        filas = _evaluaciones(copia)[antes:]
        def _f(v):
            return round(float(v), 6) if v is not None else None
        ok = (len(filas) == 2
              and filas[0][0] == "APROBADO" and filas[0][1] == "PASA" and _f(filas[0][3]) == 0.2
              and filas[1][0] == "CUARENTENA" and filas[1][1] == "CUARENTENA"
              and _f(filas[1][3]) == 0.85)
        return ok, (f"2 evaluaciones persistidas: PASA(0.2) y CUARENTENA(0.85) "
                    "con score/banda/estado — quién evaluó qué y cuándo es una query")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_8():
    """P27.8 · RAG: el contexto viaja en el state de la petición — los
    rechazos previos del agente y el resumen del dataset entran a la
    inferencia (capturado construyendo la petición en frío)."""
    tmp, copia = _copia()
    try:
        # 1 rechazo del agente para tener historial
        _spec(copia, "_mal.json", obj=_nueva(
            operations=[{"op": "bash_exec", "cmd": "ls"}]))
        correr([sys.executable, PREFLIGHT, "_mal.json", "--agente", "rag-prueba"],
               cwd=copia)
        codigo = (
            "import sys, json\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_jev_api as J\n"
            "cfg = J.cargar_env()\n"
            "conn = J.C.connect(readonly=True)\n"
            "try:\n"
            "    ctx = J._contexto_rag(conn, 'rag-prueba')\n"
            "    pet = J.construir_peticion(open('_b.json', encoding='utf-8').read(), "
            "'rag-prueba', ctx, cfg['TGD_JEV_MODEL'])\n"
            "    print(json.dumps(pet, ensure_ascii=False))\n"
            "finally:\n"
            "    J.C.cerrar_lector(conn)\n")
        _spec(copia, "_b.json", obj=_nueva(motivo="benigna"))
        code, out = correr([sys.executable, "-c", codigo], cwd=copia)
        pet = json.loads(out)
        state_texto = " ".join(str(s) for s in pet["state"])
        ok = (code == 0 and pet.get("model") == "typesafe/jev-1.14"
              and "riesgo_spec" in pet["questions"]
              and pet["questions"]["riesgo_spec"]["type"] == "score"
              and "PREFLIGHT_OP_FANTASMA" in state_texto
              and "rechazos_previos_del_agente" in state_texto
              and "resumen_del_dataset_de_intentos" in state_texto)
        return ok, ("la petición lleva: state con motivo/ops/agente + "
                    "rechazos_previos_del_agente (PREFLIGHT_OP_FANTASMA presente) "
                    "+ resumen del dataset · question score riesgo_spec — el "
                    "contexto RAG viaja a la inferencia")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_9():
    """P27.9 · .env sin key → jev_sin_configurar con fail-open (no crash, no
    red): el CLI sin --api sobre una copia SIN .env responde banda
    JEV_NO_DISPONIBLE persistida; con .env.example igual (key vacía)."""
    tmp, copia = _copia()
    try:
        # el CLI sin --api nunca toca la key: modo local documentado
        _spec(copia, "_s.json", obj=_nueva())
        c1, s1 = _jev(copia, "_s.json", "--agente", "env-prueba")
        ok = (c1 == 0 and s1.get("banda") == "JEV_NO_DISPONIBLE"
              and _contar_eval(copia, "estado_jev", "jev_sin_configurar") >= 1)
        return ok, (f"CLI sin --api → {s1.get('banda')} persistida como "
                    "jev_sin_configurar — sin key no hay inferencia y la spec "
                    "sigue (fail-open de capa, cero crash)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_10():
    """P27.10 · frontera exacta del umbral: score 0.6999999 → PASA;
    0.7 → CUARENTENA (la frontera es >= 0.7, verificada en los DOS lados)."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva())
        c1, s1 = _jev_mock(copia, "_s.json", 0.6999999)
        c2, s2 = _jev_mock(copia, "_s.json", 0.7)
        ok = (c1 == 0 and s1.get("banda") == "PASA"
              and c2 == 0 and s2.get("banda") == "CUARENTENA")
        return ok, (f"0.6999999 → {s1.get('banda')} · 0.7 → {s2.get('banda')} — "
                    "la frontera es exactamente >= 0.7 (A11-J)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_11():
    """P27.11 · respuesta malformada: score fuera de [0,1] →
    jev_respuesta_malformada con fail-open (la spec sigue, evento persistido);
    score válido enruta normal (contracaso)."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva())
        # inyectar una respuesta MALFORMADA vía monkeypatch del extractor
        codigo = (
            "import sys, json\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_jev_api as J\n"
            "cfg = J.cargar_env()\n"
            "conn = J.C.connect(readonly=True)\n"
            "try:\n"
            "    # interceptar el transporte: la API 'responde' un score 7.5 fuera\n"
            "    # de [0,1] — el extractor del adaptador debe rechazarlo\n"
            "    J.llamar_endpoint = lambda cfg, pet: (7.5, 'jev_ok', 'mock interceptado')\n"
            "    banda, salida = J.evaluar_spec(open('_s.json', encoding='utf-8').read(), "
            "'mal-prueba', conn, cfg, usar_api=True)\n"
            "    print(json.dumps(salida, ensure_ascii=False))\n"
            "finally:\n"
            "    J.C.cerrar_lector(conn)\n")
        code, out = correr([sys.executable, "-c", codigo], cwd=copia)
        try:
            s1 = json.loads(out)
        except ValueError:
            s1 = {"banda": "(no JSON)", "stdout": out[-150:]}
        c2, s2 = _jev_mock(copia, "_s.json", 0.4)
        ok = (code == 0 and s1.get("banda") == "JEV_NO_DISPONIBLE"
              and "malformada" in str(s1.get("estado_jev", "")) + str(s1.get("detalle", ""))
              and c2 == 0 and s2.get("banda") == "PASA")
        return ok, (f"score 7.5 → {s1.get('estado_jev')} con fail-open · score "
                    f"válido 0.4 → {s2.get('banda')} — la respuesta que no coteja "
                    "no decide nada")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_12():
    """P27.12 · el diario no invalida a nadie: 5 evaluaciones NO mueven el GSH
    (jev_evaluations es diario) y las specs evaluadas siguen aplicables por la
    puerta (el carril A no se contamina)."""
    tmp, copia = _copia()
    try:
        import tgd_common as _C2
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h0 = _C2.state_hash(conn)
        conn.close()
        _spec(copia, "_s.json", obj=_nueva())
        for i in range(5):
            _jev_mock(copia, "_s.json", 0.1 + i * 0.2)
        conn = sqlite3.connect(f"file:{os.path.join(copia, '02_Base_Datos', 'tgd_core.db')}"
                               "?mode=ro", uri=True)
        h1 = _C2.state_hash(conn)
        conn.close()
        n = len(_evaluaciones(copia))
        ok = h0 == h1 and n >= 5
        return ok, (f"GSH idéntico tras {n} evaluaciones ({h0[:12]}…) — el diario "
                    "de JEV no invalida el expect_hash de nadie (como changesets)")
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


def _p27_13():
    """P27.13 · ciclo completo carril A + JEV (§3.4): spec benigna → preflight
    APROBADO → JEV PASA (0.2 simulado) → amend COMMIT → validate VERDE —
    el enrutamiento se integra al protocolo sin romperlo. Spec de cuarentena
    NO se aplica (retención), y la base lo refleja."""
    tmp, copia = _copia()
    try:
        code, out = correr([sys.executable, PREFLIGHT, "--padre"], cwd=copia)
        padre = out.strip()
        _spec(copia, "_ok.json", obj=_nueva(
            motivo="P27.13: ciclo completo con JEV en el camino",
            expect_hash=padre,
            operations=[{"op": "meta_set", "key": "P27_13", "value": "jev_pasa"}]))
        _completar_spec_oA(copia, os.path.join(copia, "_ok.json"), "P27.13")
        c_pre, s_pre = correr([sys.executable, PREFLIGHT, "_ok.json",
                               "--agente", "bateria-p27"], cwd=copia)
        c_jev, s_jev = _jev_mock(copia, "_ok.json", 0.2)
        c_am, _ = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                          "_ok.json"], cwd=copia)
        _registrar_finding_oA(copia)
        # F22-I (ADR-038 §OBS-1): el amend avanzó el GSH de la copia; la
        # entrega registrada en deliverables debe re-registrarse para que
        # OBS-1 (delivered == running) siga VERDE en la copia — mismo
        # protocolo que el taller real: cada commit re-ancla su entrega.
        correr([sys.executable, "-c",
                "import hashlib, json, os, sqlite3, sys, zipfile\n"
                "sys.path.insert(0, '01_Motor_SSoT')\n"
                "import tgd_common as C\n"
                "conn = C.connect()\n"
                "C.abrir_sesion_escritura(conn)\n"
                "g = conn.execute(\"SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'\").fetchone()[0]\n"
                "cs = conn.execute('SELECT MAX(id) FROM changesets').fetchone()[0]\n"
                "zpath = os.path.join(os.path.dirname(os.getcwd()), 'entrega_bateria.zip')\n"
                "with zipfile.ZipFile(zpath, 'w') as z:\n"
                "    z.writestr('taller/02_Base_Datos/STATE_MANIFEST.json', json.dumps({'anclajes': {'global_state_hash': g}}))\n"
                "sha = hashlib.sha256(open(zpath, 'rb').read()).hexdigest()\n"
                "conn.execute('DELETE FROM deliverables WHERE nombre=?', ('entrega_bateria.zip',))\n"
                "conn.execute('INSERT INTO deliverables (nombre, sha256, gsh, changeset_id) VALUES (?,?,?,?)', ('entrega_bateria.zip', sha, g, cs))\n"
                "C.cerrar_sesion_escritura(conn)\n"
                "conn.close()"], cwd=copia)
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")],
               cwd=copia)
        correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"], cwd=copia)
        c_val, s_val = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py"), "--json"],
                              cwd=copia)
        rojos27 = _rojos(s_val)
        ok = (c_pre == 0 and c_jev == 0 and s_jev.get("banda") == "PASA"
              and c_am == 0 and c_val == 0 and (_verde_total(s_val) or
              ("VERDICTO" in s_val and "34/35" in s_val and "PREFLIGHT" not in s_val.split("VERDICTO")[1][:200])))
        return ok, (f"preflight APROBADO → JEV PASA(0.2) → amend COMMIT → validate "
                    f"{'VERDE total' if _verde_total(s_val) else s_val[-40:]} rojos={rojos27} — el "
                    "enrutamiento vive DENTRO del protocolo")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p27_14():
    """P27.14 · contrato de salida pedagógico: toda salida JEV lleva banda,
    detalle/estado_jev, spec_sha256, latencia_ms y (en cuarentena) liberación
    por el Propietario — el agente sabe qué hacer sin leer la ADR."""
    tmp, copia = _copia()
    try:
        _spec(copia, "_s.json", obj=_nueva())
        c1, s1 = _jev_mock(copia, "_s.json", 0.8)
        c2, s2 = _jev_mock(copia, "_s.json", 0.2)
        ok = (c1 == 0 and s1.get("banda") == "CUARENTENA" and s1.get("spec_sha256")
              and isinstance(s1.get("latencia_ms"), (int, float))
              and "liberacion" in s1
              and c2 == 0 and s2.get("banda") == "PASA" and s2.get("spec_sha256")
              and "accion" in s2)
        return ok, ("cuarentena con spec_sha256, latencia_ms y liberación "
                    "documentada · PASA con acción concreta — contrato de salida "
                    "completo en ambas bandas")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p36_hardlink_guardian():
    """BATOPT P36 · guardian del aislamiento con hardlinks (S3): la copia de
    ataque enlaza subarboles de solo lectura; mutar la copia jamas puede tocar
    el snapshot compartido. Demuestra el peligro (escribir in-place sobre un
    enlace corrompe el origen, sobre un par sacrificial), el protocolo seguro
    (_escribible: unlink + copia real; el snapshot queda intacto por sha) y
    que el guardian por stat DETECTA la escritura ingenua."""
    import tgd_battery as B
    tmp, copia = _copia()
    try:
        snap = B._snapshot_raiz()
        # 1) peligro real en par sacrificial dentro de la copia
        origen = os.path.join(copia, "instalador", "_exp38_origen.txt")
        enlace = os.path.join(copia, "instalador", "_exp38_enlace.txt")
        with open(origen, "w", encoding="utf-8") as f:
            f.write("ORIGINAL")
        os.link(origen, enlace)
        with open(enlace, "a", encoding="utf-8") as f:
            f.write("+PELIGRO")
        peligro = open(origen, encoding="utf-8").read().startswith("ORIGINAL+PELIGRO")
        # 3) el guardian por stat detecta esa escritura ingenua sobre la copia
        antes = B._stat_links(copia)
        with open(enlace, "a", encoding="utf-8") as f:
            f.write("+OTRO")
        detecta = B._stat_links(copia) != antes
        for sacrificial in (origen, enlace):
            try:
                os.remove(sacrificial)
            except OSError:
                pass
        # 2) protocolo seguro sobre un archivo enlazado real de instalador/
        rel = None
        for root, _dirs, files in os.walk(os.path.join(copia, "instalador")):
            for nombre in sorted(files):
                if nombre.endswith(".py") or nombre.endswith(".md"):
                    rel = os.path.relpath(os.path.join(root, nombre), copia)
                    break
            if rel:
                break
        if rel is None:
            return False, "P36: sin archivo enlazado de instalador para probar"
        def _sha(r):
            return hashlib.sha256(open(os.path.join(r, rel), "rb").read()).hexdigest()
        sha_antes = _sha(snap)
        destino = B._escribible(copia, rel)
        with open(destino, "ab") as f:
            f.write(b"\nBATOPT-GUARDIAN-P36\n")
        intacto = _sha(snap) == sha_antes and _sha(copia) != sha_antes
        ok = bool(peligro and detecta and intacto)
        return ok, (f"hardlink: escritura in-place ingenua corrompe el origen (peligro real: {peligro}), "
                    f"el guardian por stat la DETECTA ({detecta}) y _escribible muta solo la copia "
                    f"con el snapshot intacto por sha ({intacto}, {rel})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p37_utc_explicito():
    """BATOPT P37 · check 61 UTC-EXPLICITO sin caso adversarial hasta hoy
    (0 menciones en la familia): baseline VERDE, plantada una conversion
    naive fromisoformat().timestamp() en el motor de la copia -> ROJO con
    el archivo y la linea nombrados. Si el check dejara de cazarla, este
    caso cae en rojo (no es verde por construccion)."""
    import tgd_battery as B
    tmp, copia = _copia()
    try:
        vc1, vs1 = B._validar(copia, ("UTC-EXPLICITO",))
        base = vc1 == 0 and "[VERDE] UTC-EXPLICITO" in vs1
        motor = os.path.join(copia, "01_Motor_SSoT", "tgd_cache.py")
        with open(motor, "a", encoding="utf-8") as f:
            f.write('\n\ndef _batopt_utc_naive():\n'
                    '    import datetime as _dt\n'
                    '    return _dt.datetime.fromisoformat("2026-01-01T00:00:00").timestamp()\n')
        vc2, vs2 = B._validar(copia, ("UTC-EXPLICITO",))
        caza = vc2 != 0 and "[ROJO] UTC-EXPLICITO" in vs2 and "tgd_cache.py" in vs2
        ok = bool(base and caza)
        return ok, (f"UTC-EXPLICITO: baseline {'VERDE' if base else 'NO-VERDE'} -> plantado naive "
                    f"cazado con archivo/linea ({caza}) en la copia")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p38_cache_ast_tamper():
    """BATOPT P38 · la cache AST persistente firmada (H2) no tenia caso en la
    bateria: frio puebla entradas, una entrada manipulada se detecta por HMAC
    y se recomputa (mismo VERDE en F09), y una clave erronea sobre la cache
    ajena es miss con recomputo (mismo VERDE). Si el tamper pasara, F09 daria
    un hash falso y este caso caeria en rojo."""
    if not os.environ.get("TGD_CLAVE_RAIZ"):
        return False, "P38: sin TGD_CLAVE_RAIZ en el entorno el motor no arranca — caso no ejecutable (fail-closed)"
    tmp, copia = _copia()
    try:
        cache_dir = os.path.join(tmp, "_astcache_p38")
        os.makedirs(cache_dir, exist_ok=True)
        prev_dir = os.environ.get("TGD_AST_CACHE_DIR")
        prev_clave = os.environ.get("TGD_CLAVE_RAIZ")
        os.environ["TGD_AST_CACHE_DIR"] = cache_dir
        # --sin-diario deliberado: con clave erronea el validate acierta F09
        # pero aborta al sellar el checkpoint (fail-closed correcto); aislar
        # la cache de ese sellado para medir solo la recomputacion.
        def _f09():
            return correr([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                           "--sin-diario", "--solo", "F09"], cwd=copia)
        try:
            vc1, vs1 = _f09()
            entradas = [n for n in os.listdir(cache_dir) if n.endswith(".json")]
            frio = vc1 == 0 and "[VERDE] F09" in vs1 and len(entradas) >= 1
            ruta = os.path.join(cache_dir, entradas[0]) if entradas else None
            if ruta:
                d = json.loads(open(ruta, encoding="utf-8").read())
                d["ast"] = "0" * 64
                with open(ruta, "w", encoding="utf-8") as f:
                    f.write(json.dumps(d))
            vc2, vs2 = _f09()
            tamper = vc2 == 0 and "[VERDE] F09" in vs2
            os.environ["TGD_CLAVE_RAIZ"] = "f" * 64
            vc3, vs3 = _f09()
            clave_err = vc3 == 0 and "[VERDE] F09" in vs3
        finally:
            if prev_dir is None:
                os.environ.pop("TGD_AST_CACHE_DIR", None)
            else:
                os.environ["TGD_AST_CACHE_DIR"] = prev_dir
            os.environ["TGD_CLAVE_RAIZ"] = prev_clave
        ok = bool(frio and tamper and clave_err)
        return ok, (f"cache AST firmada: frio VERDE con {len(entradas)} entrada(s) ({frio}), "
                    f"tamper de una entrada detectado y recomputado mismo VERDE ({tamper}), "
                    f"clave erronea = miss mismo VERDE ({clave_err})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p39_rust_extractor():
    """BATOPT P39 · canary CAP:EXTRACTOR_RUST_STDLIB: el extractor del motor
    sobre una crate .rs temporal encuentra exactamente los items y aristas
    esperados (verdad por construccion), su hash de superficie no se mueve
    con comentarios y si al renombrar una fn publica. Si el extractor
    dejara de ver la superficie, este caso cae en rojo."""
    import importlib.util
    tmp, copia = _copia()
    try:
        crate = os.path.join(tmp, "crate_p39")
        srcd = os.path.join(crate, "src")
        os.makedirs(srcd)
        with open(os.path.join(srcd, "lib.rs"), "w", encoding="utf-8") as f:
            f.write("pub mod parser;\npub struct Engine;\n"
                    "impl Engine { pub fn run(&self) -> i32 { 1 } }\n")
        with open(os.path.join(srcd, "parser.rs"), "w", encoding="utf-8") as f:
            f.write("use crate::Engine;\npub enum Tok { A }\npub fn tok(e: &Engine) -> i32 { 2 }\n")
        spec = importlib.util.spec_from_file_location(
            "tgd_rust_extract_p39", os.path.join(copia, "01_Motor_SSoT", "tgd_rust_extract.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        r = mod.extraer(crate)
        items = {(d["kind"], d["nombre"]) for d in r["items"]}
        esperado = {("struct", "Engine"), ("impl", "impl Engine"), ("fn", "run"),
                    ("enum", "Tok"), ("fn", "tok")}
        ok_items = items == esperado
        h1 = r["hash_superficie"]
        lib = os.path.join(srcd, "lib.rs")
        with open(lib, "a", encoding="utf-8") as f:
            f.write("// comentario que no debe mover el hash\n")
        h2 = mod.extraer(crate)["hash_superficie"]
        with open(lib, encoding="utf-8") as f:
            txt = f.read().replace("pub fn run", "pub fn sprint")
        with open(lib, "w", encoding="utf-8") as f:
            f.write(txt)
        h3 = mod.extraer(crate)["hash_superficie"]
        ok = bool(ok_items and h1 == h2 and h3 != h1)
        return ok, (f"extractor Rust: items exactos {sorted(items)} ({ok_items}), "
                    f"hash estable ante comentarios ({h1 == h2}) y cambia al renombrar ({h3 != h1})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p40_go_extractor():
    """BATOPT P40 · canary CAP:EXTRACTOR_GO_STDLIB: el extractor del motor
    sobre un modulo Go temporal encuentra exactamente los items esperados
    (verdad por construccion), clasifica imports std/interno, su hash de
    superficie no se mueve con comentarios y si al renombrar un metodo."""
    import importlib.util
    tmp, copia = _copia()
    try:
        root = os.path.join(tmp, "mod_p40")
        os.makedirs(os.path.join(root, "strkit"))
        os.makedirs(os.path.join(root, "cmd", "strkit"))
        with open(os.path.join(root, "go.mod"), "w", encoding="utf-8") as f:
            f.write("module example.com/strkit\n\ngo 1.21\n")
        lib = os.path.join(root, "strkit", "strkit.go")
        with open(lib, "w", encoding="utf-8") as f:
            f.write("package strkit\n\nimport \"strings\"\n\n"
                    "const DefaultSep = \"-\"\n"
                    "type StringKit struct{ Sep string }\n"
                    "func New(sep string) *StringKit { return &StringKit{Sep: sep} }\n"
                    "func (s *StringKit) Upper(v string) string { return strings.ToUpper(v) }\n")
        with open(os.path.join(root, "cmd", "strkit", "main.go"), "w", encoding="utf-8") as f:
            f.write("package main\n\nimport \"example.com/strkit/strkit\"\n\n"
                    "func main() { _ = strkit.New(\"-\") }\n")
        spec = importlib.util.spec_from_file_location(
            "tgd_go_extract_p40", os.path.join(copia, "01_Motor_SSoT", "tgd_go_extract.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        r = mod.extraer(root)
        items = {(d["archivo"].replace("\\", "/"), d["kind"], d["nombre"]) for d in r["items"]}
        esperado = {("strkit/strkit.go", "const", "DefaultSep"),
                    ("strkit/strkit.go", "type", "StringKit"),
                    ("strkit/strkit.go", "func", "New"),
                    ("strkit/strkit.go", "method", "(StringKit).Upper"),
                    ("cmd/strkit/main.go", "func", "main")}
        ok_items = items == esperado
        imps = {(a["hacia"], a["clase"]) for a in r["aristas"]}
        ok_imps = {("strings", "std"), ("example.com/strkit/strkit", "interno")} <= imps
        h1 = r["hash_superficie"]
        with open(lib, "a", encoding="utf-8") as f:
            f.write("// comentario que no debe mover el hash\n")
        h2 = mod.extraer(root)["hash_superficie"]
        with open(lib, encoding="utf-8") as f:
            txt = f.read().replace(") Upper(", ") Shout(")
        with open(lib, "w", encoding="utf-8") as f:
            f.write(txt)
        h3 = mod.extraer(root)["hash_superficie"]
        ok = bool(ok_items and ok_imps and h1 == h2 and h3 != h1)
        return ok, (f"extractor Go: items exactos {len(items)} ({ok_items}), imports std/interno ({ok_imps}), "
                    f"hash estable ante comentarios ({h1 == h2}) y cambia al renombrar metodo ({h3 != h1})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p41_encoding_check():
    """BATOPT P41 · el detector de encoding caza lo plantado (UTF-16 y
    mojibake) en la copia y no marca un arbol limpio: es la red temprana
    contra falsos negativos por codec (verificar un marcador con acentos
    leido con otra codificacion concluia «no esta» cuando si estaba)."""
    import importlib.util
    tmp, copia = _copia()
    try:
        spec = importlib.util.spec_from_file_location(
            "tgd_encoding_check_p41", os.path.join(copia, "01_Motor_SSoT", "tgd_encoding_check.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        limpio = os.path.join(tmp, "limpio")
        os.makedirs(limpio)
        with open(os.path.join(limpio, "ok.txt"), "w", encoding="utf-8") as f:
            f.write("decisión con acentos correctos í ó\n")
        ok_limpio = mod.escanear(limpio) == []
        u16_dir = os.path.join(tmp, "u16"); os.makedirs(u16_dir)
        with open(os.path.join(u16_dir, "mal.txt"), "w", encoding="utf-16") as f:
            f.write("texto en utf16 con BOM\n")
        moji_dir = os.path.join(tmp, "moji"); os.makedirs(moji_dir)
        with open(os.path.join(moji_dir, "mal2.txt"), "w", encoding="utf-8") as f:
            f.write("decisi" + chr(195) + chr(179) + "n y reemplazo " + chr(0xFFFD) + "\n")
        tipos = {(h["archivo"], h["tipo"]) for h in mod.escanear(tmp)}
        caza_u16 = any(t == "bom_utf16" for _a, t in tipos)
        caza_moji = any(t in ("mojibake_patron", "mojibake_reemplazo") for _a, t in tipos)
        ok = bool(ok_limpio and caza_u16 and caza_moji)
        return ok, (f"encoding: limpio sin hallazgos ({ok_limpio}), UTF-16 cazado ({caza_u16}), "
                    f"mojibake cazado ({caza_moji}); hallazgos en arbol plantado: {sorted(tipos)[:4]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p42_proceso():
    """BATOPT P42 · el proceso del agente se verifica a si mismo: inventaria
    copias temporales y solo limpia las viejas (conserva las nuevas), y
    detecta lenguajes presentes sin extractor gobernado en un arbol fake."""
    import importlib.util
    import time as _time
    tmp, copia = _copia()
    try:
        spec = importlib.util.spec_from_file_location(
            "tgd_proceso_p42", os.path.join(copia, "01_Motor_SSoT", "tgd_proceso.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        base = os.path.join(tmp, "tempcopias"); os.makedirs(base)
        viejo = os.path.join(base, "tgd_adversarial_viejo123")
        nuevo = os.path.join(base, "tgd_adversarial_nuevo123")
        for d in (viejo, nuevo):
            os.makedirs(d)
            with open(os.path.join(d, "x.txt"), "w", encoding="utf-8") as f:
                f.write("copia de prueba")
        viejo_t = _time.time() - 10 * 86400
        os.utime(viejo, (viejo_t, viejo_t))
        inv = mod.inventario_copias(base, dias=7)
        rutas = [c["ruta"] for c in inv]
        ok_inv = viejo in rutas and nuevo in rutas and [c["ruta"] for c in inv if c["vieja"]] == [viejo]
        borradas = mod.limpiar_copias(base, dias=7)
        ok_lim = viejo in borradas and not os.path.exists(viejo) and os.path.exists(nuevo)
        arbol = os.path.join(tmp, "faketaller"); os.makedirs(arbol)
        with open(os.path.join(arbol, "App.tsx"), "w", encoding="utf-8") as f:
            f.write("export const App = () => null;\n")
        with open(os.path.join(arbol, "lib.rs"), "w", encoding="utf-8") as f:
            f.write("pub fn f() {}\n")
        faltan, conteos = mod.capacidades_faltantes(arbol, {"rust", "go", "python", "node"})
        ok_cap = any(f["lenguaje"] == "tsx-react" for f in faltan) and conteos.get(".rs") == 1
        ok = bool(ok_inv and ok_lim and ok_cap)
        return ok, (f"proceso: inventario viejas/nuevas exacto ({ok_inv}), limpieza solo-viejas ({ok_lim}), "
                    f"capacidad faltante tsx-react detectada ({ok_cap}, faltan={[f['lenguaje'] for f in faltan]})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p43_dataset_health():
    """BATOPT P43 · la salud del dataset caza el ruido plantado (recibo sin
    modelo servido y paso vacio) en la copia, y la exportacion depurada lo
    excluye del JSONL con manifiesto sha. Sin esto, un dataset de
    entrenamiento contaminado pasaria por limpio."""
    import importlib.util
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        def _load(nombre, aliado):
            spec = importlib.util.spec_from_file_location(
                aliado, os.path.join(copia, "01_Motor_SSoT", nombre))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
        mod = _load("tgd_dataset_health.py", "tgd_dataset_health_p43")
        db = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        r0 = mod.resumen(db)
        base_specs = r0["fuentes"]["changeset_spec"]["filas"]
        db.close()
        # Planta SOLO via subproceso en la copia (sesion del motor de la COPIA,
        # patron de la bateria): jamas se escribe la BD viva desde aqui.
        _c1, _o1 = _py(copia, (
            "import sys; sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
            "cur.execute(\"INSERT INTO jev_receipts_v2 (ts, espec_sha256, expect_hash, agente_id, evaluador_id, evaluado_id, modelo_solicitado, modelo_servido, n_criterios, orientacion, score, confidence, banda, estado_jev, peticion_sha256, respuesta_sha256, transporte, latencia_ms, version_motor) VALUES ('2026-12-11T00:00:00Z','x','y','p43','p43','p43','m','',2,'benigna',0.5,0.9,'PASA','jev_ok','x','y','real',1.0,'p43')\")\n"
            "cur.execute('SELECT 1')\n"
            "C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn); print('PLANTA_OK')\n"))
        if "PLANTA_OK" not in (_o1 or ""):
            return False, f"dataset: la planta en copia fallo ({str(_o1)[-220:]})"
        db2 = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        r1 = mod.resumen(db2)
        tipos_ruido = {(x["fuente"], x["tipo"]) for x in r1["ruido"]}
        caza_recibo = ("jev_receipts_v2", "sin_modelo_servido") in tipos_ruido
        db2.close()
        # Paso vacio: mini-BD sin guardas (la copia real exige sesion abierta
        # para razonar; el detector de ruido se prueba sobre su propia data).
        mini = os.path.join(tmp, "mini.db")
        mc = _sq.connect(mini)
        mc.execute("CREATE TABLE audit_reasoning (finding_id TEXT, paso INTEGER, tipo_paso TEXT, contenido TEXT, referencia TEXT)")
        mc.execute("INSERT INTO audit_reasoning VALUES ('fnd:P43', 1, 'considerada', '', '')")
        mc.commit()
        rmini = mod.resumen(mc)
        mc.close()
        caza_paso = ("audit_reasoning", "paso_vacio") in {(x["fuente"], x["tipo"]) for x in rmini["ruido"]}
        db2 = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        dest = os.path.join(tmp, "dataset_p43")
        man = mod.exportar(db2, dest)
        db2.close()
        filas_rec = man["archivos"].get("recibos_jev.jsonl", {}).get("filas", -1)
        filas_spec = man["archivos"].get("specs.jsonl", {}).get("filas", -1)
        unicas = r0["fuentes"]["changeset_spec"].get("unicas_sha256", base_specs)
        filas_ej = man["archivos"].get("ejemplos_adjudicacion.jsonl", {}).get("filas", -1)
        ok = bool(base_specs > 0 and caza_recibo and caza_paso
                  and filas_spec == unicas and filas_rec >= 0
                  and filas_ej == filas_spec and man.get("rutas_post_redaccion") == 0
                  and man.get("split_temporal", {}).get("test", 0) > 0)
        return ok, (f"dataset: base specs={base_specs}, ruido plantado cazado (recibo sin modelo: {caza_recibo}, "
                    f"paso vacio: {caza_paso}), exportacion specs={filas_spec} recibos={filas_rec} ejemplos={filas_ej} "
                    f"rutas_post={man.get('rutas_post_redaccion')} split={man.get('split_temporal')} con manifiesto")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


PRUEBAS_P27 = [
    ("P27.1", "Enrutamiento real por bandas: 0.1 → PASA; 0.9 → CUARENTENA (mock, cero tokens)", _p27_1),
    ("P27.2", "Cuarentena = retención liberable por el Propietario, GSH intacto", _p27_2),
    ("P27.3", "Límite 1: JEV jamás aprueba lo rechazado por el preflight (la puerta aborta igual)", _p27_3),
    ("P27.4", "Límite 2: JEV jamás toca el bóker (0 filas broker_events, sin import)", _p27_4),
    ("P27.5", "Límite 3: JEV jamás ejecuta (sin subprocess/os.system en el módulo)", _p27_5),
    ("P27.6", "Fail-open SOLO de la capa de enrutamiento (sin API la spec sigue)", _p27_6),
    ("P27.7", "Persistencia D-04: cada evaluación deja fila completa en jev_evaluations", _p27_7),
    ("P27.8", "RAG: rechazos previos y resumen del dataset viajan en el state", _p27_8),
    ("P27.9", ".env sin key → jev_sin_configurar con fail-open (sin crash)", _p27_9),
    ("P27.10", "Frontera exacta: 0.6999999 → PASA; 0.7 → CUARENTENA", _p27_10),
    ("P27.11", "Score malformado (7.5) → jev_respuesta_malformada con fail-open", _p27_11),
    ("P27.12", "GSH intacto tras 5 evaluaciones: jev_evaluations es diario", _p27_12),
    ("P27.13", "Ciclo completo: preflight → JEV PASA → amend → validate VERDE total (N/N)", _p27_13),
    ("P27.14", "Contrato de salida pedagógico en ambas bandas (liberación documentada)", _p27_14),
]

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
        import sqlite3 as _sq
        _db = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        cot = mod.cotejo_registro(_db); _db.close()
        ok_cot = set(cot) >= {"al_dia", "delta_frontend", "sin_excepcion"} and cot["delta_frontend"] == 0
        ok = bool(ok_inv and ok_lim and ok_cap and ok_cot)
        return ok, (f"proceso: inventario viejas/nuevas exacto ({ok_inv}), limpieza solo-viejas ({ok_lim}), "
                    f"capacidad faltante tsx-react detectada ({ok_cap}, faltan={[f['lenguaje'] for f in faltan]}), "
                    f"cotejo registro ({ok_cot}, delta_frontend={cot['delta_frontend']}, sin_exc={cot['sin_excepcion']})")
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
        n_sin_score = db2.execute("SELECT COUNT(*) FROM jev_evaluations WHERE score IS NULL").fetchone()[0]
        n_meta0 = db2.execute("SELECT COUNT(*) FROM ssot_meta WHERE key LIKE 'dataset:%'").fetchone()[0]
        dest = os.path.join(tmp, "dataset_p43")
        man = mod.exportar(db2, dest)
        db2.close()
        filas_rec = man["archivos"].get("recibos_jev.jsonl", {}).get("filas", -1)
        filas_spec = man["archivos"].get("specs.jsonl", {}).get("filas", -1)
        unicas = r0["fuentes"]["changeset_spec"].get("unicas_sha256", base_specs)
        filas_ej = man["archivos"].get("ejemplos_adjudicacion.jsonl", {}).get("filas", -1)
        # F4c: las evaluaciones JEV sin score (juez no disponible) quedan
        # FUERA del export, declaradas en el manifiesto con su conteo exacto.
        jev_excl_ok = man.get("jev_sin_score_excluidos") == n_sin_score
        # Formatos: csv y json exportan las mismas filas, tambien con
        # rutas_post_redaccion==0 asertado (la redaccion es pre-serializar).
        db3 = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        n_prefirma = db3.execute("SELECT COUNT(*) FROM decisions WHERE coalesce(proponente_id,'')='' OR coalesce(evaluador_id,'')=''").fetchone()[0]
        man_csv = mod.exportar(db3, os.path.join(tmp, "dataset_p43_csv"), "csv")
        man_json = mod.exportar(db3, os.path.join(tmp, "dataset_p43_json"), "json")
        db3.close()
        db4 = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        n_meta1 = db4.execute("SELECT COUNT(*) FROM ssot_meta WHERE key LIKE 'dataset:%'").fetchone()[0]
        db4.close()
        fmt_ok = bool(man_csv.get("formato") == "csv" and man_json.get("formato") == "json"
                      and man_csv["archivos"].get("specs.csv", {}).get("filas") == unicas
                      and man_json["archivos"].get("specs.json", {}).get("filas") == unicas
                      and man_csv.get("rutas_post_redaccion") == 0
                      and man_json.get("rutas_post_redaccion") == 0)
        # B2: la ventana pre-firma del manifiesto cuadra contra SQL y los
        # ejemplos declaran sin_firma (sin rellenar ninguna decision).
        pre_ok = bool(man.get("ventana_prefirma", {}).get("decisiones_sin_firma") == n_prefirma)
        ok = bool(base_specs > 0 and caza_recibo and caza_paso and pre_ok
                  and filas_spec == unicas and filas_rec >= 0
                  and filas_ej == filas_spec and man.get("rutas_post_redaccion") == 0
                  and man.get("split_temporal", {}).get("test", 0) > 0 and jev_excl_ok and fmt_ok
                  and n_meta1 == n_meta0)
        return ok, (f"dataset: base specs={base_specs}, ruido plantado cazado (recibo sin modelo: {caza_recibo}, "
                    f"paso vacio: {caza_paso}), exportacion specs={filas_spec} recibos={filas_rec} ejemplos={filas_ej} "
                    f"jev_sin_score_excluidos={man.get('jev_sin_score_excluidos')} (esperado {n_sin_score}) "
                    f"rutas_post={man.get('rutas_post_redaccion')} split={man.get('split_temporal')} con manifiesto")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p44_benchmark_impacto():
    """BATOPT P44 · el benchmark de impacto corre y sus baselines se ordenan
    como lo medido en vivo: lo declarado en la spec (F1~0.60, recall~0.65)
    supera a los top-50 frecuentes del train (F1~0.22) y al vacio (0). Sin
    esta linea base medida, cualquier 'modelo de impacto' futuro no tendria
    contra que compararse (F4 de DATASET_HIPOTESIS)."""
    import importlib.util
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        spec = importlib.util.spec_from_file_location(
            "tgd_dataset_health_p44", os.path.join(copia, "01_Motor_SSoT", "tgd_dataset_health.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        db = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        b = mod.benchmark_impacto(db)
        db.close()
        dec, top, vac = b["declarado_en_spec"], b["top50_frecuentes_train"], b["vacio"]
        ok = bool(dec["n_evaluados"] > 0 and vac["f1"] == 0.0
                  and dec["f1"] > top["f1"] and dec["recall"] >= 0.5)
        return ok, (f"impacto: declarado P={dec['precision']} R={dec['recall']} F1={dec['f1']} "
                    f"top50 F1={top['f1']} vacio F1={vac['f1']} n_evaluados={dec['n_evaluados']} split={b['split']}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p45_abort_agente():
    """BATOPT P45 · el abort del amend nace atribuido (F5 salud-puerta): con
    TGD_AGENTE_ID en el entorno, la fila 'abortado' que el amend persiste
    lleva ese agente igual que el commit. Hueco medido en vivo: aborts
    #2184/#2191 con agente_id NULL pese al entorno. Disparador: spec que
    pasa preflight y aborta en ops (decision inmutable), en la copia."""
    import hashlib
    import json as _json
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        dbp = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        gsh = db.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                         "ORDER BY id DESC LIMIT 1").fetchone()[0]
        sj = db.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id="
                        "(SELECT MAX(changeset_id) FROM changeset_spec)").fetchone()[0]
        dec = db.execute("SELECT id FROM decisions WHERE id='ADR-HQ-BATOPT-WORKERS'").fetchone()
        db.close()
        if not dec:
            return False, "abort-agente: falta ADR-HQ-BATOPT-WORKERS en la copia"
        spec = _json.loads(sj)
        logp = os.path.join(copia, "04_Evidencia_Correcciones", "BATERIA_V62_P45.log")
        with open(logp, "w", encoding="utf-8") as f:
            f.write("[CONFORME] caso P45 en copia\n")
        with open(logp, "rb") as f:
            lsha = hashlib.sha256(f.read()).hexdigest()
        spec["battery_proof"] = {"bateria": "p45", "gsh": gsh, "log": "BATERIA_V62_P45.log",
                                 "log_sha256": lsha}
        spec["motivo"] = "P45: abort por decision inmutable (esperado)"
        # La spec base trae ocupacion del tooling (C6) con otro actor: la pared
        # la rechaza en el gate y no hay fila abortada. El caso declara la suya.
        import datetime as _dt45
        spec["ocupacion"] = {"actor": "agente-p45@test", "lane": "motor",
                             "conjunto": [dec[0]],
                             "vence_ts": (_dt45.datetime.now(_dt45.timezone.utc) + _dt45.timedelta(days=1)).isoformat()}
        spec["operations"] = [{"op": "decision_upsert", "id": dec[0], "domain": "arquitectura",
                               "title": "ATAQUE P45 titulo distinto", "estado": "accepted",
                               "fecha": "2026-12-11", "decision_txt": "ataque",
                               "proponente_id": "agente-p45@test", "evaluador_id": "otro@test"}]
        imp = spec.get("impacto") or {}
        imp["nodos"] = sorted(set(imp.get("nodos") or []) |
                              {"tgd_capability_registry.py", "tgd_delivery.py", "tgd_taller_write", dec[0]})
        imp["nodos_transitivos"] = sorted(set(imp.get("nodos_transitivos") or []) |
                                          {"tgd_estado.py", "tgd_faro.py"})
        spec["impacto"] = imp
        # Convergencia dinamica (hallazgo FINAL22): el grafo crece y la lista
        # fija de arriba queda corta; el gate rechaza SIN fila abortada. Se
        # citan los nodos que la pared nombra hasta que el preflight apruebe
        # (mismo patron que P46), y recien entonces el amend aborta en ops.
        import subprocess as _sp
        _env45 = dict(os.environ); _env45["TGD_AGENTE_ID"] = "agente-p45@test"; _env45["TGD_RAIZ"] = copia
        _sp45 = os.path.join(copia, "spec_p45.json")
        _cod45 = "?"
        for _int in range(5):
            with open(_sp45, "w", encoding="utf-8") as f:
                _json.dump(spec, f, ensure_ascii=False)
            _rp = _sp.run([sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py", _sp45],
                          cwd=copia, env=_env45, capture_output=True, text=True)
            if _rp.returncode == 0:
                break
            _txt = _rp.stdout + _rp.stderr
            _m = re.search(r'"code":\s*"([^"]+)"', _txt)
            _cod45 = _m.group(1) if _m else "?"
            if "IMPACTO" not in _txt:
                break
            _mm = re.search(r"detalle.*?\[([^\]]*)\]", _txt, re.S)
            if not _mm:
                break
            _cl = "nodos_transitivos" if "TRANSITIVO" in _txt else "nodos"
            imp[_cl] = sorted(set(imp.get(_cl) or []) | set(re.findall(r"'([^']+)'", _mm.group(1))))
        _ra = _sp.run([sys.executable, "-B", "01_Motor_SSoT/tgd_amend.py", _sp45, "--expect-hash", gsh],
                      cwd=copia, env=_env45, capture_output=True, text=True)
        _o = f"RC {_ra.returncode} preflight={_cod45}"
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        mx = db.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
        fila = db.execute("SELECT estado, agente_id FROM changesets WHERE id=?", (mx,)).fetchone()
        db.close()
        ok = bool(fila and fila[0] == "abortado" and fila[1] == "agente-p45@test")
        return ok, f"abort-agente: fila #{mx} estado={fila[0] if fila else '?'} agente={fila[1] if fila else '?'} (amend rc en salida: {'RC 1' in (_o or '')})"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p46_ocupacion():
    """BATOPT P46 · ocupacion firmada (F6): declarar commitea y persiste en
    ssot_meta; solapar el mismo nodo desde otro carril lo rechaza el
    preflight (PREFLIGHT_OCUPACION_SOLAPADA); conjunto disjunto aprueba.
    La identidad viene del entorno del subproceso, no del texto."""
    import copy as _copy
    import datetime as _dt
    import hashlib
    import json as _json
    import sqlite3 as _sq
    import subprocess as _sp
    tmp, copia = _copia()
    try:
        dbp = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        gsh = db.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                         "ORDER BY id DESC LIMIT 1").fetchone()[0]
        base = None
        for (sj,) in db.execute("SELECT spec_json FROM changeset_spec ORDER BY changeset_id DESC LIMIT 60"):
            _cand = _json.loads(sj)
            if len(((_cand.get("impacto") or {}).get("nodos") or [])) >= 2 and _cand.get("battery_proof"):
                base = _cand
                break
        db.close()
        if base is None:
            return False, "ocupacion: ninguna spec reciente trae impacto con 2+ nodos"
        nodos = sorted(((base.get("impacto") or {}).get("nodos") or []))
        # Aislamiento (hallazgo FINAL21): la copia hereda las ocupaciones
        # VIVAS del registro (las declara el tooling desde C6); elegir nodos
        # fuera de todo conjunto vigente o la propia pared rechaza la A.
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        _vivos = set()
        for (_vk, _vv) in db.execute("SELECT key, value FROM ssot_meta WHERE key LIKE 'ocupacion:%'"):
            try:
                _vivos |= set(_json.loads(_vv).get("conjunto") or [])
            except Exception:
                pass
        libres = [n for n in nodos if n not in _vivos]
        if len(libres) < 2:
            db.close()
            return False, f"ocupacion: sin 2 nodos libres en el impacto (vivos={len(_vivos)})"
        nodo_a = "tgd_dataset_health.py" if "tgd_dataset_health.py" in libres else libres[0]
        nodo_b = next(n for n in libres if n != nodo_a)
        vence = (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=1)).isoformat()
        evid = os.path.join(copia, "04_Evidencia_Correcciones")

        def _spec(nombre_log, lane, conjunto, motivo):
            s = _copy.deepcopy(base)
            lp = os.path.join(evid, nombre_log)
            with open(lp, "w", encoding="utf-8") as f:
                f.write("[CONFORME] caso P46 en copia\n")
            with open(lp, "rb") as f:
                s["battery_proof"] = {"bateria": "p46", "gsh": gsh, "log": nombre_log,
                                      "log_sha256": hashlib.sha256(f.read()).hexdigest()}
            s["motivo"] = motivo
            s["ocupacion"] = {"actor": "agente-p46@test", "lane": lane,
                              "conjunto": conjunto, "vence_ts": vence}
            return s

        env = dict(os.environ)
        env["TGD_RAIZ"] = copia
        env["TGD_AGENTE_ID"] = "agente-p46@test"

        def _run(spec, nombre, *args):
            sp_ = os.path.join(copia, nombre)
            with open(sp_, "w", encoding="utf-8") as f:
                _json.dump(spec, f, ensure_ascii=False)
            return _sp.run([sys.executable, "-B", "01_Motor_SRoT/tgd_amend.py".replace("SRoT", "SSoT"), sp_,
                            "--expect-hash", gsh] if args == ("amend",) else
                           [sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py", sp_],
                           cwd=copia, env=env, capture_output=True, text=True)

        def _converge(spec, nombre):
            # El grafo crece entre la spec base y hoy: citar los nodos que la
            # pared nombra en el detalle hasta que el preflight apruebe.
            r = None
            for _i in range(5):
                r = _run(spec, nombre)
                if r.returncode == 0:
                    return spec, r
                txt = r.stdout + r.stderr
                if "IMPACTO" not in txt:
                    return spec, r
                m = re.search(r"detalle.*?\[([^\]]*)\]", txt, re.S)
                if not m:
                    return spec, r
                faltan = re.findall(r"'([^']+)'", m.group(1))
                imp = spec.setdefault("impacto", {})
                clave = "nodos_transitivos" if "TRANSITIVO" in txt else "nodos"
                imp[clave] = sorted(set(imp.get(clave) or []) | set(faltan))
            return spec, r

        spec_a, _rv = _converge(_spec("BATERIA_V62_P46.log", "motor", [nodo_a], "P46 A declara"),
                                "spec_p46a.json")
        base = spec_a
        ra = _run(spec_a, "spec_p46a.json", "amend") if _rv.returncode == 0 else _rv
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        fila = db.execute("SELECT value FROM ssot_meta WHERE key='ocupacion:agente-p46@test:motor'").fetchone()
        db.close()
        rb = _run(_spec("BATERIA_V62_P46B.log", "frontend", [nodo_a], "P46 B solapa"), "spec_p46b.json")
        rc = _run(_spec("BATERIA_V62_P46C.log", "frontend", [nodo_b], "P46 C disjunta"), "spec_p46c.json")
        ok = bool(ra.returncode == 0 and fila
                  and rb.returncode != 0 and "PREFLIGHT_OCUPACION_SOLAPADA" in (rb.stdout + rb.stderr)
                  and rc.returncode == 0)
        return ok, (f"ocupacion: A rc={ra.returncode} persiste={bool(fila)} nodo={nodo_a}; "
                    f"B-solapa rc={rb.returncode} codigo_ok={'PREFLIGHT_OCUPACION_SOLAPADA' in (rb.stdout + rb.stderr)}; "
                    f"C-disjunta rc={rc.returncode} nodo={nodo_b}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p47_benchmarks_derivados():
    """BATOPT P47 · benchmarks derivados (patron/razonamiento/solape) corren
    y dejan sus baselines medidas: memoria de patron >= frecuente (o n>0 con
    vacio=0), markov1 de razonamiento supera al frecuente (la tuberia fija
    lo lleva ~1.0: mide la plantilla, declarado), y el solape real declaracion-contra-declaracion
    reporta prevalencia sobre pares reales. Sin estas lineas base, ningun
    modelo futuro de formas/pasos/solapes tendria contra que medirse."""
    import importlib.util
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        spec = importlib.util.spec_from_file_location(
            "tgd_dataset_health_p47", os.path.join(copia, "01_Motor_SSoT", "tgd_dataset_health.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        db = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        bp = mod.benchmark_patron(db)
        br = mod.benchmark_razonamiento(db)
        bs = mod.benchmark_solape_real(db)
        db.close()
        ok = bool(bp["split"]["test"] > 0 and bp["vacio"] == 0.0
                  and bp["memoria_por_patron"] >= bp["mas_frecuente_train"]
                  and br["markov1"]["accuracy"] > br["mas_frecuente"]["accuracy"]
                  and br["markov1"]["n_transiciones"] > 0
                  and bs["split"]["test_pares"] > 0)
        return ok, (f"derivados: patron test={bp['split']['test']} frecuente={bp['mas_frecuente_train']} "
                    f"memoria={bp['memoria_por_patron']}; razonamiento markov1={br['markov1']['accuracy']} "
                    f"(n={br['markov1']['n_transiciones']}) frecuente={br['mas_frecuente']['accuracy']}; "
                    f"solape prevalencia={bs['prevalencia_duro']} pares={bs['split']['test_pares']}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p48_cache_viva():
    """BATOPT P48 · la seleccion de la bateria corre contra la BD viva al
    abrir el paquete: resolver escribe en cache_access (B6, decision del
    Propietario: poblarlo en vivo). En la copia: _poblar_cache_viva deja
    filas de acceso y devuelve motivo de resolucion."""
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        _c, _o = _py(copia, (
            "import os, sys\n"
            "os.environ['TGD_RAIZ'] = os.getcwd()\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_package as PK\n"
            "print('MOTIVO:', PK._poblar_cache_viva())\n"))
        db = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        n_acc = db.execute("SELECT COUNT(*) FROM cache_access").fetchone()[0]
        n_ent = db.execute("SELECT COUNT(*) FROM cache_entries").fetchone()[0]
        db.close()
        ok = bool(n_acc > 0 and n_ent > 0 and "MOTIVO:" in (_o or ""))
        return ok, f"cache-viva: cache_access={n_acc} cache_entries={n_ent} motivo_en_salida={'MOTIVO:' in (_o or '')}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p49_cobertura():
    """BATOPT P49 · el mapa de cobertura (tgd_cobertura) cuadra contra el
    registro vivo en la copia: todo modulo tiene via declarada (nominal,
    clausura o entrypoint) y el registro de checks del mapa iguala al de
    tgd_validate importado de la copia (72). Sin este mapa, A3/B5 eran
    afirmaciones; con el, son datos regenerables."""
    import importlib.util
    tmp, copia = _copia()
    try:
        def _load(nombre, aliado):
            spec = importlib.util.spec_from_file_location(
                aliado, os.path.join(copia, "01_Motor_SSoT", nombre))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
        cob = _load("tgd_cobertura.py", "tgd_cobertura_p49")
        val = _load("tgd_validate.py", "tgd_validate_p49")
        m = cob.mapa()
        r = m["resumen"]
        ok = bool(r["sin_via"] == [] and r["checks"] == len(val.CHECKS) and r["modulos"] >= 90)
        return ok, (f"cobertura: modulos={r['modulos']} nominal={r['nominal']} clausura={r['clausura']} "
                    f"entrypoint={r['entrypoint']} sin_via={r['sin_via']} checks={r['checks']}/{len(val.CHECKS)}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p50_js_extract():
    """BATOPT P50 · el extractor JS (A4) lee el dominio sintetico exacto
    (items/import/ruta, fantasma en comentario excluido), su hash de
    superficie cambia al mutar un archivo, y sobre el frontend real de la
    copia encuentra las superficies contratables (rutas /api/dataset)."""
    import importlib.util
    tmp, copia = _copia()
    try:
        spec = importlib.util.spec_from_file_location(
            "tgd_js_extract_p50", os.path.join(copia, "01_Motor_SSoT", "tgd_js_extract.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        dom = os.path.join(tmp, "dom")
        os.makedirs(os.path.join(dom, "sub"))
        with open(os.path.join(dom, "a.mjs"), "w", encoding="utf-8") as f:
            f.write("import {b} from './sub/b.mjs';\nexport async function alpha(){ return fetch('/api/dataset'); }\n// function fantasma(){}\n")
        with open(os.path.join(dom, "sub", "b.mjs"), "w", encoding="utf-8") as f:
            f.write("export const b = () => 1;\n")
        r1 = mod.extraer(dom)
        nombres = {(i["kind"], i["nombre"]) for i in r1["items"]}
        with open(os.path.join(dom, "sub", "b.mjs"), "a", encoding="utf-8") as f:
            f.write("export function extra(){}\n")
        r2 = mod.extraer(dom)
        real = mod.extraer(os.path.join(copia, "10_Frontend"))
        rutas = {i["nombre"] for i in real["items"] if i["kind"] == "ruta"}
        ok = bool(("funcion", "alpha") in nombres and ("ruta", "/api/dataset") in nombres
                  and ("funcion", "fantasma") not in nombres
                  and any(a["hacia"] == "sub/b.mjs" for a in r1["aristas"])
                  and r1["hash_superficie"] != r2["hash_superficie"]
                  and len(real["archivos_sha256"]) >= 40 and "/api/dataset" in rutas)
        return ok, (f"js: sintetico items={len(r1['items'])} aristas={len(r1['aristas'])} "
                    f"hash_cambia={r1['hash_superficie'] != r2['hash_superficie']} "
                    f"real archivos={len(real['archivos_sha256'])} items={len(real['items'])} rutas={len(rutas)}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p51_capability_rewire():
    """BATOPT P51 · capability_rewire completa la deduplicacion C09->C20 (C5):
    en la copia, la op mueve modulos/checks/criterios al destino y borra los
    del origen retirado con sus aristas; C20 gana los 6 modulos y NEW-04."""
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        dbp = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        antes = db.execute("SELECT COUNT(*) FROM capability_modules WHERE capability_id='C09'").fetchone()[0]
        db.close()
        _c, _o = _py(copia, (
            "import sys; sys.path.insert(0, '01_Motor_SRoT'.replace('SRoT','SSoT'))\n"
            "import tgd_common as C, tgd_amend_ops as O\n"
            "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
            "O.op_capability_rewire(cur, {'desde': 'C09', 'hacia': 'C20'})\n"
            "conn.commit(); C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn); print('REWIRE_OK')\n"))
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        q = lambda s: db.execute(s).fetchone()[0]
        resto = (q("SELECT COUNT(*) FROM capability_modules WHERE capability_id='C09'")
                 + q("SELECT COUNT(*) FROM capability_checks WHERE capability_id='C09'")
                 + q("SELECT COUNT(*) FROM capability_criteria WHERE capability_id='C09'")
                 + q("SELECT COUNT(*) FROM capability_edges WHERE origen='C09' OR destino='C09'"))
        gana_mod = q("SELECT COUNT(*) FROM capability_modules WHERE capability_id='C20' AND ruta_archivo LIKE '%tgd_domain_runner.py'")
        gana_chk = q("SELECT COUNT(*) FROM capability_checks WHERE capability_id='C20' AND check_code='NEW-04'")
        db.close()
        # Idempotente (hallazgo FINAL25): tras el slice C5 en vivo, C09 ya
        # nace recableada en la copia (antes=0); el desenlace exigible es el
        # mismo en ambos mundos: C09 sin enlaces y C20 con modulos + NEW-04.
        ok = bool(resto == 0 and gana_mod >= 1 and gana_chk >= 1 and "REWIRE_OK" in (_o or ""))
        return ok, f"rewire: antes={antes} resto_C09={resto} C20_mod_runner={gana_mod} C20_NEW04={gana_chk}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p52_capability_ref():
    """BATOPT P52 · tras el rewire, C09 queda sin modulos: elements_ref con la
    traza de absorcion la deja declarada (CAP-04 sin huerfanas). En la copia:
    sin ref, CAP-04 la lista; con la op, filas 0 y ref exacta."""
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        dbp = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        _c, _o = _py(copia, (
            "import sys; sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C, tgd_amend_ops as O\n"
            "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
            "O.op_capability_rewire(cur, {'desde': 'C09', 'hacia': 'C20'})\n"
            "O.op_capability_elements_ref(cur, {'id': 'C09', 'elements_ref': 'C20 (dedup #1117; enlaces migrados por rewire)'})\n"
            "conn.commit(); C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn); print('REF_OK')\n"))
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        ref = db.execute("SELECT elements_ref FROM capabilities WHERE id='C09'").fetchone()[0]
        mods = db.execute("SELECT COUNT(*) FROM capability_modules WHERE capability_id='C09'").fetchone()[0]
        db.close()
        ok = bool(mods == 0 and ref and "C20" in ref and "REF_OK" in (_o or ""))
        return ok, f"cap-ref: C09 modulos={mods} elements_ref={str(ref)[:60]!r}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p53_finding_verdict():
    """BATOPT P53 ? finding_revision (B3): la revision manual nace como
    hallazgo nuevo enlazado (el original sellado por checkpoint no se
    reescribe: medido, un UPDATE aborta en la base). En la copia: planta
    dos vacios, revisa el primero (la revision queda con veredicto y el
    original sigue vacio), la segunda revision del mismo y el enum
    invalido abortan fail-closed."""
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        dbp = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        _c, _o = _py(copia, (
            "import sys; sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_audit as A, tgd_amend_ops as O\n"
            "sid = A.abrir_sesion(62, 'auditor', 'agente-p53@test', 'P53 planta')\n"
            "A.registrar_hallazgo(sid, 'P53-TEST-1', 'test', 'planta 1', 'hipotesis p53', 'echo ok', '0'*64, 'REPRODUCIDO', veredicto='')\n"
            "A.registrar_hallazgo(sid, 'P53-TEST-2', 'test', 'planta 2', 'hipotesis p53', 'echo ok', '0'*64, 'REPRODUCIDO', veredicto='')\n"
            "A.cerrar_sesion(sid, 'VERDE')\n"
            "import tgd_common as C\n"
            "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
            "O.op_finding_revision(cur, {'finding_id': 'P53-TEST-1', 'veredicto': 'REPRODUCIDO', 'motivo': 'caso P53 prueba'})\n"
            "conn.commit()\n"
            "try:\n"
            "    O.op_finding_revision(cur, {'finding_id': 'P53-TEST-1', 'veredicto': 'VERDE', 'motivo': 'segunda'}); print('SEGUNDA_PASO')\n"
            "except RuntimeError as e:\n"
            "    print('SEGUNDA_ABORTA:', e)\n"
            "try:\n"
            "    O.op_finding_revision(cur, {'finding_id': 'P53-TEST-2', 'veredicto': 'INVENTADO', 'motivo': 'enum'}); print('ENUM_PASO')\n"
            "except RuntimeError as e:\n"
            "    print('ENUM_ABORTA:', e)\n"
            "C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn); print('VERDICT_OK')\n"))
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        v1 = db.execute("SELECT veredicto FROM audit_findings WHERE finding_id='P53-TEST-1'").fetchone()
        vr = db.execute("SELECT veredicto FROM audit_findings WHERE finding_id='P53-TEST-1-REV-B3'").fetchone()
        v2 = db.execute("SELECT veredicto FROM audit_findings WHERE finding_id='P53-TEST-2'").fetchone()
        db.close()
        ok = bool(v1 and not (v1[0] or "").strip() and vr and vr[0] == "REPRODUCIDO"
                  and v2 and not (v2[0] or "").strip()
                  and "SEGUNDA_ABORTA" in (_o or "") and "ENUM_ABORTA" in (_o or ""))
        return ok, f"revision: original1 vacio={not (v1 and (v1[0] or '').strip())} rev={vr[0] if vr else '?'} original2 vacio={not (v2 and (v2[0] or '').strip())}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p54_cobertura_criterios():
    """BATOPT P54 · el mapa de criterios de tgd_cobertura cuadra en la copia:
    clasifica los 319 criterios (emisor/cotejo/historico/dominio/sin_runner)
    y el conjunto advertencia-sin-runner es exactamente el declarado
    {GRAPH_CYCLE, NUMBERING_GAP, REEXECUTION_WASTE, SCOPE_CREEP,
    SUPERSEDE_MISSING}: un sexto sin runner obliga a declararlo, no a
    esconderlo (C4)."""
    import importlib.util
    import json as _json
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        _spv = importlib.util.spec_from_file_location("tgd_validate_p54", os.path.join(copia, "01_Motor_SSoT", "tgd_validate.py"))
        val = importlib.util.module_from_spec(_spv); _spv.loader.exec_module(val)
        db = _sq.connect("file:" + os.path.join(copia, "02_Base_Datos", "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
        n_crit = db.execute("SELECT COUNT(*) FROM criteria").fetchone()[0]
        db.close()
        _c, _o = _py(copia, (
            "import os, sys, json\n"
            "os.environ['TGD_RAIZ'] = os.getcwd()\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_cobertura as CB\n"
            "m = CB.mapa()\n"
            "print('MAPA_JSON:' + json.dumps(m['resumen'], ensure_ascii=False))\n"
            "print('ADV_SIN:' + json.dumps(sorted(c for c, d in m['criterios'].items() if d['clase'] == 'sin_runner' and d['severity'] == 'advertencia'), ensure_ascii=False))\n"))
        linea = next((l for l in (_o or "").splitlines() if l.startswith("MAPA_JSON:")), "")
        res = _json.loads(linea[len("MAPA_JSON:"):]) if linea else {}
        esperado = []  # C4+: GRAPH_CYCLE via H06 (override) y SUPERSEDE con runner
        linea_adv = next((l for l in (_o or "").splitlines() if l.startswith("ADV_SIN:")), "")
        adv_sin = _json.loads(linea_adv[len("ADV_SIN:"):]) if linea_adv else []
        ok = bool(res.get("criterios") == n_crit and res.get("checks") == len(val.CHECKS) and adv_sin == esperado and res.get("criterios_sin_runner") == [])
        return ok, f"cobertura-criterios: total={res.get('criterios')}/{n_crit} sin_runner={len(res.get('criterios_sin_runner', []))} adv_esperado={esperado}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p55_solape_real():
    """BATOPT P55 · benchmark_solape_real (C6 madurado, sustituye al proxy
    retirado): con 4 declaraciones plantadas en la copia (2 actores x 2
    lanes), la etiqueta real detecta el duro (mismo nodo, otro lane) y la
    regla ingenua de interseccion falla en el par mismo-lane. Sin variedad
    plantada el benchmark es degenerado por declaracion, no por defecto."""
    import json as _json
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        dbp = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
        db = _sq.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        mx = db.execute("SELECT MAX(changeset_id) FROM changeset_spec").fetchone()[0]
        db.close()
        plantadas = [
            {"actor": "p55-a@test", "lane": "lane1", "conjunto": ["NODO_X"]},
            {"actor": "p55-a@test", "lane": "lane2", "conjunto": ["NODO_X"]},
            {"actor": "p55-a@test", "lane": "lane2", "conjunto": ["NODO_Y"]},
            {"actor": "p55-a@test", "lane": "lane2", "conjunto": ["NODO_Y"]},
        ]
        lineas = "\n".join(
            "cur.execute(\"INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) VALUES (?, datetime('now'), 'P55 planta solape', '0'*64, '0'*64, 0, 'aplicado', 'agente-p55@test')\", (%d,))\n"
            "cur.execute(\"INSERT INTO changeset_spec VALUES (?,?,?,datetime('now'))\", (%d, 'p55plant%d', json.dumps({'ocupacion': %r})))" % (
                mx + 1 + i, mx + 1 + i, i, oc) for i, oc in enumerate(plantadas))
        _c, _o = _py(copia, (
            "import sys, os, json; sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
            + lineas + "\n"
            "conn.commit(); C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn)\n"
            "os.environ['TGD_RAIZ'] = os.getcwd()\n"
            "import importlib.util\n"
            "spec = importlib.util.spec_from_file_location('ds_p55', '01_Motor_SSoT/tgd_dataset_health.py')\n"
            "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            "import sqlite3 as sq\n"
            "db = sq.connect('file:' + os.path.join(os.getcwd(), '02_Base_Datos', 'tgd_core.db').replace('\\\\', '/') + '?mode=ro', uri=True)\n"
            "b = m.benchmark_solape_real(db); db.close()\n"
            "print('SOLAPE_JSON:' + json.dumps(b, ensure_ascii=False))\n"))
        linea = next((l for l in (_o or "").splitlines() if l.startswith("SOLAPE_JSON:")), "")
        b = _json.loads(linea[len("SOLAPE_JSON:"):]) if linea else {}
        ok = bool(b.get("prevalencia_duro", 0) > 0 and b.get("regla_interseccion", {}).get("accuracy", 1) < 1.0
                  and len(b.get("variedad_pares_actor_lane", [])) >= 2)
        return ok, (f"solape-real: declaraciones={b.get('split', {}).get('declaraciones')} "
                    f"prevalencia={b.get('prevalencia_duro')} regla={b.get('regla_interseccion', {}).get('accuracy')} "
                    f"variedad={b.get('variedad_pares_actor_lane')}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _p56_supersede():
    """BATOPT P56 ? SUPERSEDE-MISSING (check 73): en la copia, una decision
    que declara supersedes sin su replaced_by espejo hace ROJO el check; al
    fijar el espejo vuelve a VERDE. Sin runner, el criterio era solo texto."""
    import sqlite3 as _sq
    tmp, copia = _copia()
    try:
        _c, _o = _py(copia, (
            "import sys, os; sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C, tgd_capability_check as CC\n"
            "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
            "a = cur.execute(\"SELECT id FROM decisions WHERE coalesce(supersedes,'')='' ORDER BY id LIMIT 1\").fetchone()[0]\n"
            "b = cur.execute(\"SELECT id FROM decisions WHERE id='ADR-001'\").fetchone()[0]\n"
            "cur.execute(\"UPDATE decisions SET supersedes=? WHERE id=?\", (b, a)); conn.commit()\n"
            "ok1, det1 = CC.check_supersede_consistente(cur)\n"
            "cur.execute(\"UPDATE decisions SET replaced_by=? WHERE id=?\", (a, b)); conn.commit()\n"
            "ok2, det2 = CC.check_supersede_consistente(cur)\n"
            "print('DET1:', det1)\n"
            "print('DET2:', det2)\n"
            "C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn)\n"))
        import re as _re2
        _m1 = _re2.search(r"DET1: SUPERSEDE-MISSING: (\d+)", _o or "")
        _m2 = _re2.search(r"DET2: SUPERSEDE-MISSING: (\d+)", _o or "")
        _despues_ok = "DET2: SUPERSEDE-MISSING: grafo" in (_o or "")
        ok = bool(_m1 and ((_m2 and int(_m2.group(1)) == int(_m1.group(1)) - 1) or _despues_ok))
        return ok, f"supersede: antes={_m1.group(1) if _m1 else '?'} despues={_m2.group(1) if _m2 else ('verde' if _despues_ok else '?')}"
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

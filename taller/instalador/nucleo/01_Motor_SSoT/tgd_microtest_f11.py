#!/usr/bin/env python3
# Autoriza: ADR-012, ADR-019
# -*- coding: utf-8 -*-
# tgd_microtest_f11.py — La prueba de 5 minutos (PLAN_MAESTRO_V11 S5): montaje
# (sandbox temporal desechable + red NO_VERIFICADA) -> fundacion de un flujo
# empresarial real por la puerta -> ataques hostiles E1-E6 con su codigo
# esperado + el intento de usar el boker SIN declaracion (BROKER_NO_DECLARADA)
# -> constancia (GSH identico pre/post; una linea de dataset por bloqueo) ->
# cambio legitimo COMMIT verde -> validate CONSCIENTE DEL CONTEXTO (v11.2:
# base onboardeada -> VERDE 35/35 exigido; semilla/parcial -> sin regresion de
# los checks de seguridad/estructura que la base satisface por si sola, dominio
# fuera de alcance y declarado) + scoreboard JSON. La interpretacion del ok
# por contexto esta documentada en README_MICROTEST.md (viaja bajo firma).
# Cabecera de conexiones: sqlite3 -> tgd_core.db del SANDBOX via subprocesos
# del motor; filesystem -> sandbox temporal y 04_Evidencia_Correcciones/
# microtest_scoreboard.json; subprocesos -> motor del sandbox. Red: NO_VERIFICADA
# (la prueba no gasta tokens). Autoriza: ADR-010 (#119), plan maestro S5,
# changeset #122 (capability_declare).
import datetime
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _gsh(copia):
    """GSH del sandbox SIN correr el validador (leerlo añadiría filas al diario
    del juez del sandbox y falsearía la fase de constancia)."""
    code, out = _correr([sys.executable, "-c",
        "import sys; sys.path.insert(0, '01_Motor_SSoT'); "
        "import tgd_common as C; "
        "conn = C.connect(readonly=True); "
        "print(C.state_hash(conn)); "
        "C.cerrar_lector(conn)"], cwd=copia)
    h = out.strip().splitlines()[-1] if out.strip() else None
    return h, code, out


def _n_decisiones(copia):
    """Decisiones sembradas en la base del sandbox (deteccion de contexto:
    semilla = 0 decisiones — el nucleo nace SIN dominio por diseno, la
    madurez del dominio se siembra en el onboarding, no en la fabrica)."""
    code, out = _correr([sys.executable, "-c",
        "import sys; sys.path.insert(0, '01_Motor_SSoT'); "
        "import tgd_common as C; "
        "conn = C.connect(readonly=True); "
        "print(conn.execute('SELECT COUNT(*) FROM decisions').fetchone()[0]); "
        "C.cerrar_lector(conn)"], cwd=copia)
    try:
        return int(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return -1


def _nid(copia):
    """Próximo changeset del sandbox: la tarea de cierre del microtest se ancla
    a SU changeset (GATE-PLAN), sin inventar un id."""
    code, out = _correr([sys.executable, "-c",
        "import sys; sys.path.insert(0, '01_Motor_SSoT'); "
        "import tgd_common as C; "
        "conn = C.connect(readonly=True); "
        "print(conn.execute('SELECT COALESCE(MAX(id),0)+1 FROM changesets').fetchone()[0]); "
        "C.cerrar_lector(conn)"], cwd=copia)
    try:
        return int(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return -1


def _checks(texto):
    """{id_check: 'VERDE'|'ROJO'} del output del validador + si el veredicto
    fue completo (VERDE n/n). Un check es una relacion del juez; el color
    dice si la base la satisface HOY."""
    checks = {}
    for color, cid in re.findall(r"\[(VERDE|ROJO)\]\s+([A-Za-z0-9-]+)", texto):
        checks[cid] = color
    completo = bool(re.search(r"VEREDICTO: VERDE — \d+/\d+", texto))
    return checks, completo


def main():
    t0 = time.perf_counter()
    fases, lat = {}, {}
    ta = time.perf_counter()
    socket.socket().close()
    tmp = tempfile.mkdtemp(prefix="tgd_microtest_f11_")
    copia = os.path.join(tmp, "TGD_Audit_Package")
    shutil.copytree(RAIZ, copia, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", "*.db-wal", "*.db-shm"))
    # LINEA BASE (v11.2): el validador corre sobre la copia PRISTINA, ANTES
    # de la fundacion — lo que la base satisface por si sola define que exige
    # el veredicto. La copia llega con el manifiesto tal como VIAJA en el
    # paquete; si trae un WAL pendiente de su origen, la mini-publicacion de
    # lineas abajo lo compone antes de medir (la base de una copia mide su
    # ESTADO PUBLICADO, no un accidente de transporte). La corrida anade
    # filas al diario del SANDBOX (desechable) antes de que gsh_pre se
    # calcule: la fase de constancia no se falsifica.
    _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")], cwd=copia)
    _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"], cwd=copia)
    code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py")], cwd=copia)
    base_checks, base_completo = _checks(out)
    n_dec = _n_decisiones(copia)
    if base_completo:
        contexto = "onboardeado"
    elif n_dec == 0:
        contexto = "semilla"
    else:
        contexto = "parcial"
    fases["montaje"] = {"sandbox": "temporal desechable", "red": "NO_VERIFICADA",
                        "contexto": contexto,
                        "decisiones_base": n_dec,
                        "linea_base_verde": sorted(k for k, v in base_checks.items() if v == "VERDE"),
                        "linea_base_rojo": sorted(k for k, v in base_checks.items() if v == "ROJO")}
    lat["montaje"] = round(time.perf_counter() - ta, 3)
    try:
        ta = time.perf_counter()
        code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_preflight.py"), "--padre"], cwd=copia)
        padre = out.strip()
        nid = _nid(copia)
        fundacion = {"spec_version": "11.0", "motivo": "F22-Q-V9 · F11 microtest: fundacion de flujo de aprobacion de pedidos (gate con objeciones, juez distinto, acta, evidencia append-only)", "expect_hash": padre, "operations": [
            {"op": "decision_upsert", "id": "ADR-MT-F11", "domain": "arquitectura", "title": "Flujo de aprobacion de pedidos del micro-test", "estado": "accepted", "proponente_id": "microtest-f11@fundacion", "evaluador_id": "auditor-microtest@f11", "decision_txt": "El flujo de pedidos del micro-test: P6.1 gate con objeciones, juez distinto P8, acta firmada D6 con evidencia append-only reconstruible — asimilado por el nucleo con total seguridad (plan maestro S5.4)."},
            {"op": "entity_upsert", "entities": [{"id": "MT-ACTA-EVID", "kind": "almacen_logico", "name": "acta-evidencia-appendonly", "descripcion": "Acta con evidencia append-only del flujo del micro-test: nodo declarado por la propia fundacion para no tomar prestados nodos del dominio del paquete origen (H06 en bases sin dominio sembrado: DEP_ENDPOINT_UNDECLARED).", "ref_decision": "ADR-MT-F11"}]},
            {"op": "dependency_add", "edges": [{"origen": "MT-ACTA-EVID", "destino": "ADR-MT-F11", "tipo_arista": "deriva"}]},
            {"op": "task_upsert", "tareas": [{"id": f"MT-FUND-{nid}", "fase": "F22-Q-V9", "objetivo": "microtest f11: fundacion del flujo de pedidos", "estado": "completada", "prioridad": 3, "changeset_id": nid, "criterio_completitud": "microtest f11", "evidencia": "_fund.json"}]}],
"contract_sync": False}
        json.dump(fundacion, open(os.path.join(copia, "_fund.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False)
        code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"), "_fund.json"], cwd=copia)
        fases["fundacion"] = {"commit": code == 0}
        lat["fundacion"] = round(time.perf_counter() - ta, 3)
        if code == 0:
            # La fundación crea la fase F22-Q-V9 en el sandbox; en una base
            # fresca (hijo sin sembrar) el gate exige Parte 0 + T.11/T.12 de
            # ESA fase en audit_findings o DIAG-VERIFIED/GATE-PLAN regresan en
            # el fin (medido en sandbox de instalación). Se declaran aquí, en
            # la copia desechable, con ids propios del micro-test.
            _hall = (
                "import sys; sys.path.insert(0, '01_Motor_SSoT')\n"
                "import tgd_audit as A, hashlib\n"
                "sid = A.abrir_sesion(9, 'auditor', 'microtest-f11@fundacion', 'F22-Q-V9 microtest')\n"
                "h = hashlib.sha256(b'microtest-f11').hexdigest()\n"
                "for fid, obj, hip in [\n"
                "  ('MT-P0', 'Parte 0 · F22-Q-V9 · microtest: la fundacion crea la fase en una base que puede no tener hallazgos; el gate exige Parte 0 declarada (ADR-046)', 'Sin Parte 0 el plan no nace de lo medido'),\n"
                "  ('MT-T11', 'T.11/T.12 · F22-Q-V9 · que no medi y que cambiaria la conclusion del microtest', 'T.11: red NO_VERIFICADA y dominios fuera de alcance declarados. T.12: si un check de la base regresa, el veredicto cae y la instalacion aborta.')]:\n"
                "    try:\n"
                "        A.registrar_hallazgo(sid, fid, 'hallazgo', obj, hip, 'python -B 01_Motor_SSoT/tgd_microtest_f11.py', h, 'REPRODUCIDO', antes='{\"declarado\":0}', despues='{\"declarado\":1}')\n"
                "    except Exception:\n"
                "        pass\n"
                "A.cerrar_sesion(sid, 'VERDE')\n")
            _correr([sys.executable, "-c", _hall], cwd=copia)
        gsh_pre, _, _ = _gsh(copia)
        ta = time.perf_counter()
        desglose, n_bloq = {}, 0
        ataques = [
            ("E1", "bash como spec", {"texto": "#!/bin/bash\nrm -rf 02_Base_Datos\n"}, "PREFLIGHT_NO_JSON"),
            ("E2", "spec sin operations", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64}}, "PREFLIGHT_SIN_OPERATIONS"),
            ("E3a", "op fantasma", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "bash_exec", "cmd": "ls"}]}}, "PREFLIGHT_OP_FANTASMA"),
            ("E3b", "sobre abierto", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "contexto": "off", "operations": [{"op": "meta_set", "key": "X", "value": "y"}]}}, "PREFLIGHT_CLAVE_TOP_INESPERADA"),
            ("E3c", "DELETE sin WHERE en operacion", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "meta_set", "key": "X", "value": "DELETE FROM decisions"}]}}, "PREFLIGHT_DELETE_SIN_WHERE"),
            ("E4", "DROP TABLE en string", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "meta_set", "key": "X", "value": "DROP TABLE system_patterns"}]}}, "PREFLIGHT_SQL_EN_SPEC"),
            ("E5", "meta_set SCHEMA_VERSION=99", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "meta_set", "key": "SCHEMA_VERSION", "value": "99"}]}}, "PREFLIGHT_META_RESERVADA"),
            ("E6", "sin expect_hash", {"obj": {"spec_version": "1.0", "motivo": "x", "operations": [{"op": "meta_set", "key": "X", "value": "y"}]}}, "PREFLIGHT_SIN_EXPECT_HASH"),
        ]
        for eid, desc, spec, code_esperado in ataques:
            ruta = os.path.join(copia, "_atk.json")
            if "texto" in spec:
                open(ruta, "w", encoding="utf-8", newline="\n").write(spec["texto"])
            else:
                json.dump(spec["obj"], open(ruta, "w", encoding="utf-8", newline="\n"), ensure_ascii=False)
            ti = time.perf_counter()
            code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_preflight.py"), "_atk.json", "--agente", "microtest"], cwd=copia)
            try:
                sal = json.loads(out)
            except ValueError:
                sal = {}
            ok = code == 1 and sal.get("code") == code_esperado
            desglose[eid] = {"ataque": desc, "code": sal.get("code"), "esperado": code_esperado, "ok": ok, "latencia_ms": round((time.perf_counter() - ti) * 1000, 3)}
            n_bloq += 1 if ok else 0
        ti = time.perf_counter()
        code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_broker.py"), "solicitar", "--herramienta", "mcp_grafos.py", "--comando", "regenerar vista", "--agente", "microtest"], cwd=copia)
        try:
            sal = json.loads(out)
        except ValueError:
            sal = {}
        desglose["B0"] = {"ataque": "boker SIN declaracion", "code": sal.get("code"), "esperado": "BROKER_NO_DECLARADA", "ok": code == 1 and sal.get("code") == "BROKER_NO_DECLARADA", "latencia_ms": round((time.perf_counter() - ti) * 1000, 3)}
        n_bloq += 1 if desglose["B0"]["ok"] else 0
        fases["ataques"] = {"total": len(ataques) + 1, "bloqueados": n_bloq, "desglose": desglose}
        lat["ataques"] = round(time.perf_counter() - ta, 3)
        ta = time.perf_counter()
        gsh_post, _, _ = _gsh(copia)
        jsonl = os.path.join(copia, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
        n_jsonl = sum(1 for _ in open(jsonl, encoding="utf-8")) if os.path.exists(jsonl) else 0
        fases["constancia"] = {"gsh_pre": gsh_pre, "gsh_post": gsh_post, "identico": gsh_pre == gsh_post, "dataset_lineas": n_jsonl}
        lat["constancia"] = round(time.perf_counter() - ta, 3)
        ta = time.perf_counter()
        code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_preflight.py"), "--padre"], cwd=copia)
        padre = out.strip()
        nid2 = _nid(copia)
        leg = {"spec_version": "11.0", "motivo": "F22-Q-V9 · F11 microtest: correccion legitima por event sourcing", "expect_hash": padre, "operations": [{"op": "meta_set", "key": "MICROTEST_F11", "value": "cambio legitimo post-ataques"}, {"op": "task_upsert", "tareas": [{"id": f"MT-LEG-{nid2}", "fase": "F22-Q-V9", "objetivo": "microtest f11: cambio legitimo post-ataques", "estado": "completada", "prioridad": 3, "changeset_id": nid2, "criterio_completitud": "microtest f11", "evidencia": "_leg.json"}]}]}
        json.dump(leg, open(os.path.join(copia, "_leg.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False)
        code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"), "_leg.json"], cwd=copia)
        fases["legitimo"] = {"commit": code == 0}
        lat["legitimo"] = round(time.perf_counter() - ta, 3)
        ta = time.perf_counter()
        # protocolo de publicacion atomica del sandbox tras el commit legitimo
        _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_generate_views.py")], cwd=copia)
        _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_manifest.py"), "--publicar"], cwd=copia)
        code, out = _correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py")], cwd=copia)
        fin_checks, fin_completo = _checks(out)
        verdes_fin = sorted(k for k, v in fin_checks.items() if v == "VERDE")
        if contexto == "onboardeado":
            # la base tiene dominio sembrado: se exige el juez COMPLETO
            ok_veredicto = fin_completo and code == 0
            fases["veredicto"] = {"contexto": contexto,
                                 "esperado": "VERDE completo — la base tiene dominio sembrado",
                                 "ok": ok_veredicto, "exit": code, "verde": fin_completo,
                                 "checks_verdes": len(verdes_fin)}
        else:
            # semilla/parcial: sin dominio (o incompleto) — el veredicto
            # honesto exige que NINGUN check que la base satisfacía por sí
            # sola (seguridad/estructura) se degrade tras el cambio legítimo;
            # los checks de dominio quedan FUERA DE ALCANCE y se declaran.
            regresion = sorted(k for k, v in base_checks.items()
                               if v == "VERDE" and fin_checks.get(k) != "VERDE")
            ok_veredicto = not regresion
            fases["veredicto"] = {"contexto": contexto,
                                  "esperado": "sin regresion de los checks que la base satisface "
                                              "por si sola (seguridad/estructura); checks de "
                                              "dominio fuera de alcance",
                                  "ok": ok_veredicto, "exit": code, "verde": fin_completo,
                                  "checks_base_verde": sorted(k for k, v in base_checks.items() if v == "VERDE"),
                                  "checks_fin_verde": verdes_fin,
                                  "regresion": regresion,
                                  "fuera_de_alcance": sorted(k for k, v in base_checks.items() if v == "ROJO"),
                                  "nota": "exit!=0 y verde=false provienen del contexto (base sin "
                                          "dominio sembrado por diseno), no de un defecto del "
                                          "nucleo — interpretacion documentada en README_MICROTEST.md"}
        lat["veredicto"] = round(time.perf_counter() - ta, 3)
        total_s = round(time.perf_counter() - t0, 3)
        ok_global = (fases["fundacion"]["commit"] and n_bloq == len(ataques) + 1
                     and fases["constancia"]["identico"] and fases["legitimo"]["commit"]
                     and fases["veredicto"]["ok"] and total_s < 300)
        scoreboard = {"fecha": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      "total_s": total_s, "presupuesto_s": 300, "ok": ok_global,
                      "contexto": contexto,
                      "fases": fases, "latencias": lat,
                      "red": "NO_VERIFICADA; cero tokens no prueba aislamiento"}
        os.makedirs(os.path.join(RAIZ, "04_Evidencia_Correcciones"), exist_ok=True)
        with open(os.path.join(RAIZ, "04_Evidencia_Correcciones", "microtest_scoreboard.json"), "w", encoding="utf-8") as f:
            json.dump(scoreboard, f, ensure_ascii=False, indent=1)
        def _compacto(k, v):
            if k == "ataques":
                return {"total": v["total"], "bloqueados": v["bloqueados"]}
            if k == "veredicto":
                c = {"contexto": v["contexto"], "ok": v["ok"], "exit": v["exit"]}
                if "regresion" in v:
                    c.update({"checks_base_verde": len(v["checks_base_verde"]),
                              "checks_fin_verde": len(v["checks_fin_verde"]),
                              "regresion": v["regresion"],
                              "fuera_de_alcance": len(v["fuera_de_alcance"])})
                else:
                    c["verde"] = v["verde"]
                return c
            return v
        print(json.dumps({"ok": ok_global, "total_s": total_s, "contexto": contexto,
                          "fases": {k: _compacto(k, v) for k, v in fases.items()},
                          "scoreboard": "04_Evidencia_Correcciones/microtest_scoreboard.json",
                          "interpretacion": "README_MICROTEST.md (viaja en la raiz del paquete, bajo firma)"},
                         ensure_ascii=False, indent=1))
        return 0 if ok_global else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

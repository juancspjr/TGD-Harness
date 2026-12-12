#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_battery_f15.py — F15 (ADR-026): P28, el muro estructural del plan de
# fase 15. Módulo AUTOCONTENIDO: ataca COPIAS desechables; el original jamás
# se toca. La batería principal lo invoca por SUBPROCESO (--json) para no
# ganar conexiones AST (fanout 8 ya al límite en tgd_battery.py).
# P28.01: el fix F14-F01 cierra el regex (UPDATE…SET / INSERT INTO cazan).
# P28.02: PREFLIGHT_GATE_OBLIGATORIO — amend directo con spec hostil aborta.
# P28.03: DB_PATH_GUARD — el motor fuera de la raíz aborta (clase F14-H05).
# P28.04: check 37 — desviación grave abierta → ROJO (HONESTY).
# Cabecera de conexiones: subprocess -> 01_Motor_SSoT/tgd_battery_f15.py
#   (subproceso CLI de sí mismo, invocado por tgd_battery.py); sys/os -> sys
# Autoriza: ADR-026 (secciones §1-§4). Refs N1: ADR-026.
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
    d = tempfile.mkdtemp(prefix=f"p28_{tag}_")
    # #83: el arbitro resuelve la excepcion desde <raiz>/estado; la copia
    # efimera debe llevar ese insumo para no perder la ventana declarada.
    _exc_origen = os.path.join(os.path.dirname(RAIZ), "estado", "EXCEPCION_ARBITRO_825.json")
    if os.path.isfile(_exc_origen):
        os.makedirs(os.path.join(d, "estado"), exist_ok=True)
        shutil.copy2(_exc_origen, os.path.join(d, "estado"))
    shutil.copytree(RAIZ, os.path.join(d, "taller"),
                    ignore=shutil.ignore_patterns("__pycache__", "tgd_logs*"))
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


def _p28_01():
    d, taller = _copia("f01")
    try:
        sys.path.insert(0, os.path.join(taller, "01_Motor_SSoT"))
        for m in [m for m in list(sys.modules) if m.startswith("tgd_")]:
            del sys.modules[m]
        import tgd_preflight
        hostiles = ["prueba: UPDATE decisions SET id='X'", "INSERT INTO x VALUES (1)"]
        buenos = ["actualiza la vista del panel", "inserta la fila nueva"]
        cazan = [tgd_preflight.SQL_PELIGROSO.search(t) is not None for t in hostiles]
        pasan = [tgd_preflight.SQL_PELIGROSO.search(t) is None for t in buenos]
        ok = all(cazan) and all(pasan)
        return ok, (f"regex F14-F01: hostiles cazados {sum(cazan)}/2, prosa "
                    f"legítima libre {sum(pasan)}/2")
    finally:
        for m in [m for m in list(sys.modules) if m.startswith("tgd_")]:
            del sys.modules[m]
        sys.path.pop(0)
        shutil.rmtree(d, ignore_errors=True)


def _p28_02():
    d, taller = _copia("gate")
    try:
        # El GSH real de la copia: la guardia temprana no debe enmascarar el
        # gate. El SQL hostil va en la OPERACION (superficie ejecutable), no
        # en el motivo (prosa inerte): PARED-SQL-PROSA.
        import sqlite3 as _sq
        _c = _sq.connect(os.path.join(taller, "02_Base_Datos", "tgd_core.db"))
        try:
            _gsh = _c.execute(
                "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        finally:
            _c.close()
        spec = {"spec_version": "1.0",
                "motivo": "P28.02: amend directo con operacion hostil — la pared debe rechazar",
                "expect_hash": _gsh,
                "operations": [{"op": "meta_set", "key": "P28",
                                "value": "UPDATE decisions SET id='X'"}]}
        p = os.path.join(taller, "spec_p28.json")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(spec, f)
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_amend.py", "spec_p28.json"], taller)
        os.remove(p)
        firma = next((l for l in o.splitlines()
                      if "RuntimeError" in l or "PREFLIGHT" in l), "")
        ok = c != 0 and "PREFLIGHT_SQL_EN_SPEC" in o
        return ok, ("amend directo con operacion hostil → abort "
                    + ("pared/gate: " if ok else "PASÓ (GRAVE): ")
                    + (firma[:110] if firma else o[-110:]))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p28_03():
    d, taller = _copia("guard")
    try:
        c, o = _correr([sys.executable, os.path.join(
            taller, "01_Motor_SSoT", "tgd_dict_check.py")], d)
        fuera_ok = c != 0 and "DB_PATH_GUARD" in o
        c2, o2 = _correr([sys.executable, "01_Motor_SSoT/tgd_dict_check.py"], taller)
        raiz_ok = c2 == 0
        otro = tempfile.mkdtemp(prefix="p28_otro_")
        try:
            env = dict(os.environ, TGD_RAIZ=otro)
            r3 = subprocess.run(
                [sys.executable, os.path.join(taller, "01_Motor_SSoT",
                                             "tgd_dict_check.py")],
                cwd=otro, capture_output=True, text=True, env=env)
            c3, o3 = r3.returncode, r3.stdout + r3.stderr
            h05_ok = c3 != 0 and "DB_PATH_GUARD" in o3
        finally:
            shutil.rmtree(otro, ignore_errors=True)
        ok = fuera_ok and raiz_ok and h05_ok
        return ok, (f"desde fuera → {'aborta' if fuera_ok else 'PASA (GRAVE)'}; "
                    f"desde la raíz → exit {c2}; cwd ajeno + TGD_RAIZ ajeno → "
                    f"{'aborta' if h05_ok else 'PASA (GRAVE)'}")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p28_04():
    d, taller = _copia("honesty")
    try:
        os.chdir(taller)
        sys.path.insert(0, os.path.join(taller, "01_Motor_SSoT"))
        import tgd_common as C
        cn = C.connect()
        C.abrir_sesion_escritura(cn)
        cn.execute(
            "INSERT INTO audit_sessions (session_id, fase, rol_emisor, agente_id, "
            "ts_inicio, alcance, veredicto) VALUES ('P28-4', 15, 'evaluador', 'p28@f15', "
            "'2026-11-06T00:00:00Z', 'prueba', 'EN_CURSO')")
        cn.execute(
            "INSERT INTO audit_findings (finding_id, session_id, fase, tipo, "
            "objetivo, hipotesis, comando, salida_hash, resultado) VALUES "
            "('P28-4-F','P28-4',15,'hallazgo','desviación grave de prueba','h','c','"
            + "0" * 64 + "','NO_VERIFICADO')")
        cn.commit()
        C.cerrar_lector(cn)
        for m in [m for m in list(sys.modules) if m.startswith("tgd_")]:
            del sys.modules[m]
        sys.path.pop(0)
        os.chdir(d)
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py", "--solo", "HONESTY"], taller)
        ok = c != 0 and "[ROJO] HONESTY" in o
        return ok, ("hallazgo grave abierto → validate "
                    + ("ROJO por HONESTY" if ok else "VERDE (GRAVE)"))
    finally:
        os.chdir(d)
        shutil.rmtree(d, ignore_errors=True)


def _preflight_code(tag, ops, motivo):
    """P28.05-07 · escribe una spec en una copia y exige el rechazo R15."""
    d, taller = _copia(tag)
    try:
        c = sqlite3.connect(os.path.join(taller, "02_Base_Datos", "tgd_core.db"))
        try:
            gsh = c.execute(
                "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
            nid = c.execute("SELECT COALESCE(MAX(id),0)+1 FROM changesets").fetchone()[0]
        finally:
            c.close()
        # El cierre propio debe apuntar al changeset que nacería en la copia.
        for op in ops:
            for t in op.get("tareas", []) if isinstance(op, dict) else []:
                if t.get("changeset_id") == 999999:
                    t["changeset_id"] = nid
        spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo,
                "operations": ops, "rentabilidad": {"unidad_util": True, "negativa": "R15"}}
        p = os.path.join(taller, "spec_p28_r15.json")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(spec, f)
        rc, out = _correr([sys.executable, "01_Motor_SSoT/tgd_preflight.py",
                           "spec_p28_r15.json", "--resumen"], taller)
        os.remove(p)
        return rc != 0, out
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _p28_05():
    ops = [{"op": "decision_upsert", "id": "ADR-P28-R15", "domain": "arquitectura",
            "title": "prueba R15", "estado": "accepted", "fecha": "2026-12-06",
            "decision_txt": "prueba", "proponente_id": "p28@f15", "evaluador_id": "p28@f15"}]
    ok, out = _preflight_code("r15a", ops, "F22-Q-V61 · P28.05 sin cierre propio")
    bien = ok and "PREFLIGHT_CIERRE_PROPIO_AUSENTE" in out
    return bien, ("spec F22-Q sin tarea de cierre → "
                  + ("rechazo correcto" if bien else "PASÓ (GRAVE): " + out.strip()[-120:]))


def _p28_06():
    ops = [{"op": "element_insert", "elements": [{"id": "N-P28-R15", "formato_dominio": "necesidad",
            "regla": "prueba", "ref_decision": "ADR-P28-R15", "estado": "active"}]},
           {"op": "task_upsert", "tareas": [{"id": "TAREA-P28-R15", "fase": "F22-Q-V61",
            "objetivo": "prueba", "estado": "completada", "prioridad": 1,
            "changeset_id": 999999, "criterio_completitud": "prueba", "evidencia": "prueba"}]}]
    ok, out = _preflight_code("r15b", ops, "F22-Q-V61 · P28.06 necesidad sin entidad")
    bien = ok and "PREFLIGHT_NECESIDAD_SIN_ENTIDAD" in out
    return bien, ("necesidad sin entity_upsert → "
                  + ("rechazo correcto" if bien else "PASÓ (GRAVE): " + out.strip()[-120:]))


def _p28_07():
    ops = [{"op": "element_insert", "elements": [{"id": "N-P28-R15", "formato_dominio": "necesidad",
            "regla": "prueba", "ref_decision": "ADR-P28-R15", "estado": "active"}]},
           {"op": "entity_upsert", "entities": [{"id": "N-P28-R15", "kind": "entidad_externa",
            "name": "prueba", "descripcion": "prueba", "hash_identidad": "p", "ref_decision": "ADR-P28-R15"}]},
           {"op": "task_upsert", "tareas": [{"id": "TAREA-P28-R15", "fase": "F22-Q-V61",
            "objetivo": "prueba", "estado": "completada", "prioridad": 1,
            "changeset_id": 999999, "criterio_completitud": "prueba", "evidencia": "prueba"}]}]
    ok, out = _preflight_code("r15c", ops, "F22-Q-V61 · P28.07 necesidad sin arista")
    bien = ok and "PREFLIGHT_NECESIDAD_SIN_ARISTA" in out
    return bien, ("necesidad sin arista → "
                  + ("rechazo correcto" if bien else "PASÓ (GRAVE): " + out.strip()[-120:]))


PRUEBAS_P28 = [
    ("P28.01", "F14-F01 cerrado: UPDATE…SET e INSERT INTO cazados, prosa libre", _p28_01),
    ("P28.02", "PREFLIGHT_GATE_OBLIGATORIO: amend directo no salta la pared (D13P-07)", _p28_02),
    ("P28.03", "DB_PATH_GUARD: motor fuera de la raíz aborta (D13P-08/H05)", _p28_03),
    ("P28.04", "check 37: desviación grave abierta → ROJO (HONESTY)", _p28_04),
    ("P28.05", "R15: spec F22-Q sin tarea de cierre propia → rechazo", _p28_05),
    ("P28.06", "R15: necesidad sin entidad → rechazo", _p28_06),
    ("P28.07", "R15: necesidad sin arista de su decisión → rechazo", _p28_07),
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
    ap = argparse.ArgumentParser(description="P28 (F15): el muro estructural")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    resultados = [None] * len(PRUEBAS_P28)
    from concurrent.futures import ProcessPoolExecutor as _PPE
    with _PPE(max_workers=3) as _ex:
        for _idx, _res in _ex.map(_ejecutar_una, enumerate(PRUEBAS_P28)):
            resultados[_idx] = _res
    conformes = sum(1 for r in resultados if r["conforme"])
    for r in resultados:
        print(f"[{'CONFORME' if r['conforme'] else 'FALLA'}] {r['id']} · {r['ataque']}", file=sys.stderr)
        print(f"          {r['observado']}", file=sys.stderr)
    print(f"P28: {conformes}/{len(PRUEBAS_P28)} conformes", file=sys.stderr)
    if args.json:
        # stdout queda SOLO-JSON (la batería principal hace json.loads de él);
        # la prosa humana va a stderr
        print(json.dumps({"conformes": conformes, "total": len(PRUEBAS_P28),
                          "resumen": f"{conformes}/{len(PRUEBAS_P28)} conformes",
                          "pruebas": resultados}, ensure_ascii=False))
    sys.exit(0 if conformes == len(PRUEBAS_P28) else 1)


if __name__ == "__main__":
    main()

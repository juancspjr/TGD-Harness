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
        spec = {"spec_version": "1.0",
                "motivo": "P28.02: UPDATE decisions SET id='X' — la pared debe rechazar",
                "expect_hash": "x" * 64,
                "operations": [{"op": "meta_set", "key": "P28", "value": "x"}]}
        p = os.path.join(taller, "spec_p28.json")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(spec, f)
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_amend.py", "spec_p28.json"], taller)
        os.remove(p)
        firma = next((l for l in o.splitlines()
                      if "RuntimeError" in l or "PREFLIGHT" in l), "")
        ok = c != 0 and ("PREFLIGHT_SQL_EN_SPEC" in o or "PREFLIGHT_GATE" in o
                         or "STATE_OUTDATED" in o)
        return ok, ("amend directo con SQL hostil → abort "
                    + ("pared/gate/estado: " if ok else "PASÓ (GRAVE): ")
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
            "ts_inicio, alcance) VALUES ('P28-4', 15, 'evaluador', 'p28@f15', "
            "'2026-11-06T00:00:00Z', 'prueba')")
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
        c, o = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], taller)
        ok = c != 0 and "[ROJO] HONESTY" in o
        return ok, ("hallazgo grave abierto → validate "
                    + ("ROJO por HONESTY" if ok else "VERDE (GRAVE)"))
    finally:
        os.chdir(d)
        shutil.rmtree(d, ignore_errors=True)


PRUEBAS_P28 = [
    ("P28.01", "F14-F01 cerrado: UPDATE…SET e INSERT INTO cazados, prosa libre", _p28_01),
    ("P28.02", "PREFLIGHT_GATE_OBLIGATORIO: amend directo no salta la pared (D13P-07)", _p28_02),
    ("P28.03", "DB_PATH_GUARD: motor fuera de la raíz aborta (D13P-08/H05)", _p28_03),
    ("P28.04", "check 37: desviación grave abierta → ROJO (HONESTY)", _p28_04),
]


def main():
    ap = argparse.ArgumentParser(description="P28 (F15): el muro estructural")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    resultados, conformes = [], 0
    for pid, desc, fn in PRUEBAS_P28:
        try:
            ok, detalle = fn()
        except Exception as exc:
            ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
        conformes += 1 if ok else 0
        resultados.append({"id": pid, "ataque": desc, "observado": detalle,
                           "conforme": bool(ok)})
        print(f"[{'CONFORME' if ok else 'FALLA'}] {pid} · {desc}", file=sys.stderr)
        print(f"          {detalle}", file=sys.stderr)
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

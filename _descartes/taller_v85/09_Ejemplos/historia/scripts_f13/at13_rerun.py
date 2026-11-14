#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# AT-13 re-run sobre COPIA del taller v13 (Diseñador 13, fase 13, P6/A12-N01).
# Hipótesis del Auditor 13 (reconstruida): fijar SCHEMA_VERSION a un valor
# MENOR y correr una sesión legítima deja la versión en el MÁXIMO (migración
# monótona, criterio F12-SCHEMA-MONOTONA); y el check 36 nuevo delata el
# downgrade pisoteado si la base queda declarando menos que lo que el motor
# soporta.
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOTOR = "01_Motor_SSoT"  # relativo: corre con el motor de la COPIA (D13P-08)
LOGDIR = os.path.join(RAIZ, "04_Evidencia_Correcciones", "fase13")


def correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    os.makedirs(LOGDIR, exist_ok=True)
    log = ["AT-13 re-run sobre COPIA del taller v13 (Diseñador 13, fase 13, P6)",
           "hipótesis: fijar SCHEMA_VERSION a 5 (downgrade) → el validate delata "
           "con el check 36 MONO en ROJO; una sesión legítima del motor sobre esa "
           "base deja la versión en el MÁXIMO (7) y el validate vuelve a VERDE"]
    copia = tempfile.mkdtemp(prefix="at13_v13_")
    taller = os.path.join(copia, "taller")
    shutil.copytree(RAIZ, taller,
                    ignore=shutil.ignore_patterns("__pycache__", "*.db-wal",
                                                  "*.db-shm", "scripts_f13", ".git"))
    db = os.path.join(taller, "02_Base_Datos", "tgd_core.db")
    ok = False
    try:
        # 1) auto-publicar la copia (para que el validate mida el downgrade,
        #    no un ancla heredada)
        c0, _ = correr([sys.executable, os.path.join(MOTOR, "tgd_generate_views.py")], cwd=taller)
        c1, _ = correr([sys.executable, os.path.join(MOTOR, "tgd_manifest.py")], cwd=taller)
        if c0 != 0 or c1 != 0:
            log.append("la copia no se pudo auto-publicar")
            sys.exit(2)
        # 2) pisar la versión hacia abajo con la clave del paquete (techo ⑤:
        #    SQL crudo EJECUTA — es exactamente el vector del AT-13 original)
        # sesión FORJADA con la clave del paquete (techo ⑤, vía D13-A05 del
        # Auditor 13): el guard permite la transición ''→token; con el token
        # válido instalado, el UPDATE pasa — exactamente el vector del AT-13
        sys.path.insert(0, os.path.join(RAIZ, "01_Motor_SSoT"))
        import tgd_common as C
        con = sqlite3.connect(db)
        con.create_function("tgd_tx_valid", 1,
                            lambda v: C.token_valido(v), deterministic=True)
        con.execute("BEGIN IMMEDIATE")
        token = C.nuevo_token_tx()
        con.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'", (token,))
        con.execute("UPDATE ssot_meta SET value='5' WHERE key='SCHEMA_VERSION'")
        con.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
        con.commit()
        con.close()

        log.append("downgrade pisoteado: SCHEMA_VERSION 7→5 (SQL crudo, techo ⑤)")
        # 3) el validate debe dar ROJO por el check 36 MONO
        c2, out2 = correr([sys.executable, os.path.join(MOTOR, "tgd_validate.py")], cwd=taller)
        v2 = [l for l in out2.splitlines() if l.startswith("VEREDICTO")][0]
        mono_rojo = "[ROJO] MONO" in out2
        log.append(f"validate tras el downgrade: exit {c2} · {v2}")
        log.append(f"check 36 MONO: {'ROJO (detecta el downgrade)' if mono_rojo else 'VERDE (NO detecta)'}")
        # 4) sesión legítima del motor (amend benigno) sobre la base degradada:
        #    la migración v7 solo ancla si es mayor → la versión vuelve a 7
        spec = os.path.join(copia, "s_legitima.json")
        import json
        gsh = sqlite3.connect(db).execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        json.dump({"spec_version": "1.0",
                   "motivo": "sesión legítima de prueba AT-13: verificar que la "
                             "migración solo sube la versión (5→7 esperado)",
                   "expect_hash": gsh,
                   "operations": [{"op": "meta_set", "key": "AT13_PRUEBA",
                                   "value": "sesión legítima sobre base degradada"}]},
                  open(spec, "w"), ensure_ascii=False)
        c3, out3 = correr([sys.executable, os.path.join(MOTOR, "tgd_amend.py"), spec],
                          cwd=taller)
        v_final = sqlite3.connect(db).execute(
            "SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()[0]
        log.append(f"sesión legítima (amend COMMIT: {'sí' if c3 == 0 else 'no'}) → "
                   f"SCHEMA_VERSION queda en {v_final} "
                   f"{'(el MÁXIMO: monótona)' if v_final == '7' else '(¡NO monótona!)'}")
        # 5) re-publicar y validar: VERDE 36/36 de vuelta
        correr([sys.executable, os.path.join(MOTOR, "tgd_generate_views.py")], cwd=taller)
        correr([sys.executable, os.path.join(MOTOR, "tgd_manifest.py")], cwd=taller)
        c5, out5 = correr([sys.executable, os.path.join(MOTOR, "tgd_validate.py")], cwd=taller)
        v5 = [l for l in out5.splitlines() if l.startswith("VEREDICTO")][0]
        log.append(f"validate final tras re-publicar: exit {c5} · {v5}")
        ok = mono_rojo and v_final == "7" and c5 == 0 and "36/36" in v5
        log.append("VEREDICTO AT-13: " + ("REPRODUCIDO — A12-N01 cerrada: el check 36 "
                   "delata el downgrade y la migración legítima solo sube" if ok else
                   "REFUTADO"))
    finally:
        shutil.rmtree(copia, ignore_errors=True)
    with open(os.path.join(LOGDIR, "AT-13_rerun_v13.log"), "w") as f:
        f.write("\n".join(log) + "\n")
    print("\n".join(log))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

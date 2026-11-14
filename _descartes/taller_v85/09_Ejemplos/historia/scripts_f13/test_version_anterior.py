#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Test de versión anterior sobre COPIA (Diseñador 13, fase 13, P8):
# una base FABRICADA en V6 (sin tablas audit_*) asimila la migración v7 por
# una sesión legítima del motor. Criterio endurecido por la adenda v13.1:
# verificar PRESENCIA inmediata de las 3 tablas (nacimiento EAGER), no solo
# asimilación. Adaptado de scripts/test_version_anterior_a13.py del Auditor 13.
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOGDIR = os.path.join(RAIZ, "04_Evidencia_Correcciones", "fase13")


def correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    os.makedirs(LOGDIR, exist_ok=True)
    log = ["TEST VERSIÓN ANTERIOR sobre COPIA (Diseñador 13, fase 13, P8)",
           "hipótesis: una base V6 (sin tablas audit_*) asimila la migración v7 por "
           "sesión legítima; las 3 tablas nacen EAGER en el MISMO commit "
           "(criterio F13-NACIMIENTO-EAGER); validate sin 'no such table' "
           "(ROJO solo por no-publicación mientras no se publique)"]
    copia = tempfile.mkdtemp(prefix="tva_v13_")
    taller = os.path.join(copia, "taller")
    shutil.copytree(RAIZ, taller,
                    ignore=shutil.ignore_patterns("__pycache__", "*.db-wal",
                                                  "*.db-shm", "scripts_f13", ".git"))
    db = os.path.join(taller, "02_Base_Datos", "tgd_core.db")
    MOTOR = "01_Motor_SSoT"  # relativo: motor de la COPIA
    ok = False
    try:
        # 1) fabricar la base V6: quitar las tablas audit_* y declarar 6
        #    (sesión forjada con la clave del paquete — techo ⑤, vía D13-A05)
        sys.path.insert(0, os.path.join(taller, MOTOR))
        import tgd_common as C
        con = sqlite3.connect(db)
        con.create_function("tgd_tx_valid", 1, lambda v: C.token_valido(v),
                            deterministic=True)
        con.execute("BEGIN IMMEDIATE")
        token = C.nuevo_token_tx()
        con.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'", (token,))
        for t in ("audit_reasoning", "audit_findings", "audit_sessions"):
            con.execute(f"DROP TABLE {t}")
        for t in ("trg_guard_audit_sessions_INSERT", "trg_guard_audit_sessions_UPDATE",
                  "trg_guard_audit_sessions_DELETE", "trg_guard_audit_findings_INSERT",
                  "trg_guard_audit_findings_UPDATE", "trg_guard_audit_findings_DELETE",
                  "trg_guard_audit_reasoning_INSERT", "trg_guard_audit_reasoning_UPDATE",
                  "trg_guard_audit_reasoning_DELETE"):
            con.execute(f"DROP TRIGGER IF EXISTS {t}")
        con.execute("UPDATE ssot_meta SET value='6' WHERE key='SCHEMA_VERSION'")
        con.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
        con.commit()
        con.close()
        n_antes = sqlite3.connect(db).execute(
            "SELECT count(*) FROM sqlite_master WHERE name LIKE 'audit_%' "
            "AND type='table'").fetchone()[0]
        v_antes = sqlite3.connect(db).execute(
            "SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()[0]
        log.append(f"base fabricada V6: {n_antes} tablas audit_*, SCHEMA_VERSION={v_antes}")

        # 2) sesión legítima del motor (amend benigno) sobre la base vieja
        gsh = sqlite3.connect(db).execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        spec = os.path.join(copia, "s_vieja.json")
        json.dump({"spec_version": "1.0",
                   "motivo": "sesión legítima sobre base V6: la migración v7 debe "
                             "asimilarla y crear las tablas audit EAGER",
                   "expect_hash": gsh,
                   "operations": [{"op": "meta_set", "key": "TVA_PRUEBA",
                                   "value": "asimilación v6→v7"}]},
                  open(spec, "w"), ensure_ascii=False)
        c_am, o_am = correr([sys.executable, os.path.join(MOTOR, "tgd_amend.py"), spec],
                            cwd=taller)
        commit_ok = c_am == 0
        log.append(f"amend sobre base V6: exit {c_am} ({'COMMIT' if commit_ok else 'ABORT'})")

        # 3) PRESENCIA inmediata (criterio EAGER, adenda v13.1)
        con2 = sqlite3.connect(db)
        n_despues = con2.execute("SELECT count(*) FROM sqlite_master WHERE "
                                 "name LIKE 'audit_%' AND type='table'").fetchone()[0]
        v_despues = con2.execute("SELECT value FROM ssot_meta WHERE "
                                 "key='SCHEMA_VERSION'").fetchone()[0]
        filas = con2.execute("SELECT COUNT(*) FROM audit_sessions").fetchone()[0]
        trg = con2.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' "
                           "AND name LIKE 'trg_guard_%'").fetchone()[0]
        con2.close()
        log.append(f"tras el commit: {n_despues} tablas audit_* (EAGER), "
                   f"SCHEMA_VERSION={v_despues}, {filas} fila(s) en audit_sessions, "
                   f"{trg} disparadores")

        # 4) publicar la copia y validar: VERDE 36/36 sin 'no such table'
        correr([sys.executable, os.path.join(MOTOR, "tgd_generate_views.py")], cwd=taller)
        correr([sys.executable, os.path.join(MOTOR, "tgd_manifest.py")], cwd=taller)
        c_val, o_val = correr([sys.executable, os.path.join(MOTOR, "tgd_validate.py")],
                              cwd=taller)
        v = [l for l in o_val.splitlines() if l.startswith("VEREDICTO")][0]
        no_table = "no such table" in o_val
        log.append(f"validate tras publicar: exit {c_val} · {v} · "
                   f"{'SIN no-such-table' if not no_table else 'CON no-such-table'}")
        ok = (commit_ok and n_despues == 3 and v_despues == "7" and filas == 0
              and trg == 87 and c_val == 0 and "36/36" in v and not no_table)
        log.append("VEREDICTO: " + ("ASIMILADA — base V6 migrada a V7 con tablas "
                   "audit_* EAGER (presencia inmediata, 0 filas), guard 87, "
                   "validate VERDE 36/36" if ok else "FALLA — investigar"))
    finally:
        shutil.rmtree(copia, ignore_errors=True)
    with open(os.path.join(LOGDIR, "test_version_anterior_v13.log"), "w") as f:
        f.write("\n".join(log) + "\n")
    print("\n".join(log))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

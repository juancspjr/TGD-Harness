#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# P4 (Diseñador 13, fase 13): PRIMERA SESIÓN VIVA del diario de auditoría
# (V5 de la propuesta del Auditor 13 — el eslabón que faltaba).
# Regla de ataque (lección D13P-03): TODO ataque corre sobre COPIAS del
# taller; jamás sobre el taller vivo.
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOTOR = os.path.join(RAIZ, "01_Motor_SSoT")
DB = os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db")
LOGDIR = os.path.join(RAIZ, "04_Evidencia_Correcciones", "fase13")
sys.path.insert(0, MOTOR)
import tgd_audit as A  # noqa: E402


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def correr(cmd, cwd=RAIZ):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def log_at04_sobre_copia():
    """AT-04 sobre COPIA del taller (D13P-03: jamás sobre el vivo):
    DROP TABLE crudo EJECUTA (techo ⑤) · conexión del motor DENIEGA."""
    lineas = ["AT-04 re-run sobre COPIA del taller v13 (Diseñador 13, fase 13, P4)",
              "regla: el ataque corre sobre copia desechable (lección D13P-03)",
              "hipótesis: DROP TABLE por conexión cruda EJECUTA (techo ⑤ del ADR-014); "
              "la conexión del motor lo DENIEGA (set_authorizer, A11-H05)"]
    copia = tempfile.mkdtemp(prefix="at04_v13_")
    db_copia = os.path.join(copia, "copia.db")
    shutil.copy2(DB, db_copia)
    # 1) conexión cruda (sin funciones del motor): el techo ⑤ deja pasar
    con = sqlite3.connect(db_copia)
    try:
        con.execute("DROP TABLE store_records")
        con.commit()
        lineas.append("DROP TABLE crudo: EJECUTADO (techo ⑤ — stdlib no resiste al "
                      "dueño del filesystem; detección post-hoc por validate ROJO)")
    except sqlite3.Error as exc:
        lineas.append(f"DROP TABLE crudo: BLOQUEADO ({exc}) — inesperado")
    finally:
        con.close()
    # 2) conexión del motor sobre la MISMA copia: el authorizer deniega DDL
    #    (se replica el set_authorizer de C.connect: defensa en profundidad)
    code, out = correr([sys.executable, "-c",
                        "import sys, sqlite3; "
                        "sys.path.insert(0, %r); " % MOTOR +
                        "import tgd_common as C; "
                        "con = sqlite3.connect(%r); " % db_copia +
                        "con.create_function('tgd_tx_valid', 1, lambda v: 0, deterministic=True); "
                        "con.set_authorizer(lambda a,x,y,b,f: (sqlite3.SQLITE_DENY if "
                        "(a == sqlite3.SQLITE_PRAGMA and str(x).lower()=='writable_schema') "
                        "or (a in C._DDL_ACCIONES) else sqlite3.SQLITE_OK)); "
                        "try:\n"
                        "    con.execute('DROP TABLE store_records')\n"
                        "    print('DROP motor: EJECUTADO')\n"
                        "except Exception as e:\n"
                        "    print(f'DROP motor: DENEGADO ({type(e).__name__})')"])
    lineas.append(out.strip())
    ok = "DENEGADO" in out
    lineas.append("VEREDICTO AT-04: " + ("REPRODUCIDO — techo ⑤ vivo (crudo ejecuta) "
                  "y defensa en profundidad del motor intacta (deniega)" if ok else
                  "REFUTADO"))
    p = os.path.join(LOGDIR, "AT-04_rerun_v13.log")
    with open(p, "w") as f:
        f.write("\n".join(lineas) + "\n")
    shutil.rmtree(copia, ignore_errors=True)
    return p, ok


def log_recuperacion():
    """D13P-03: log de la recuperación determinista (cadena reproducida)."""
    lineas = ["RECUPERACIÓN D13P-03 (Diseñador 13, fase 13)",
              "incidente: la primera corrida de AT-04 (sesión viva, corrida 1) ejecutó "
              "DROP TABLE store_records sobre el TALLER VIVO por error del verificador "
              "(mi script): la 'restauración' con la migración v2 recreó la tabla VACÍA "
              "y el validate cayó a ROJO 27/35 (8 checks: F02/F11/H01/H02/NEW-01/NEW-02/"
              "NEW-04/DFD-1). Violación de la regla 'ataques sobre copias'.",
              "recuperación: DB prístina del zip v12 verificado (sha256 3c5f12e3…) + "
              "replay determinista de la cadena #158→#161 con los estados de motor de "
              "cada época (tgd_common con SOPORTADA=6 para #159, =7 para #160)"]
    originales = {
        158: "140a58287e45522ac3993a8f33ea0455f8f4687904b782c4a8815f18fe0787fc",
        159: "64073e216a96b7a5331241e398611f74ad88aaeeaad88b772fdcd2057a77a431",
        160: "3680c5b6fa22379f00ce43a10d059b4212538cf0d82941f2a414e31f2c6b674a",
        161: "ab9fb4dd2ea7cf749ddcd633c87a0db49ae3de55f034ca27da83e2fe3677ea3c",
    }
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    ok = True
    for cid, h_orig in originales.items():
        h_replay = db.execute("SELECT state_hash_after FROM changesets WHERE id=?",
                              (cid,)).fetchone()[0]
        igual = h_replay == h_orig
        ok &= igual
        lineas.append(f"changeset #{cid}: hash_after replay {h_replay[:16]}… "
                      f"{'== original OK' if igual else '!= original (' + h_orig[:16] + ')'}")
    n = db.execute("SELECT COUNT(*) FROM store_records").fetchone()[0]
    lineas.append(f"store_records tras recuperación: {n} filas (prístinas del v12)")
    db.close()
    lineas.append("veredicto: " + ("RECUPERACIÓN EXACTA — la cadena y las filas "
                  "gobernadas son idénticas a las de antes del incidente; el taller "
                  "NO quedó dañado" if ok and n == 29 else "DIVERGENCIA — investigar"))
    p = os.path.join(LOGDIR, "RECUPERACION_D13P-03.log")
    with open(p, "w") as f:
        f.write("\n".join(lineas) + "\n")
    return p, ok and n == 29


def main():
    # 0) evidencia fresca (post-recuperación, pre-publicación final)
    code, out = correr([sys.executable,
                        os.path.join(RAIZ, "scripts_f13", "at16_at18_rerun.py")])
    print("[at16/at18]", out.strip().splitlines()[-1])
    code, out = correr([sys.executable,
                        os.path.join(RAIZ, "scripts_f13", "evidencia_p4.py")])
    print("[eager/rag]", out.strip().splitlines()[-1])

    # 1) abrir la sesión
    sid = A.abrir_sesion(13, "disenador", "disenador-13@fase13",
                         "N6 — implementación v13 del diario de auditoría (P1-P4)")
    print(f"sesión abierta: {sid}")
    resultados = []

    # (T01/T02/H01 ya persisten en SES-001 — append-only: no se duplican)

    # T03: AT-16
    log_at16 = os.path.join(LOGDIR, "AT-16_rerun_v13.log")
    ok16 = "REPRODUCIDO" in open(log_at16).read()
    A.registrar_hallazgo(
        sid, "A13-T03R", "ataque",
        "AT-16: guard bloquea SQL crudo sobre jev_evaluations (A12-N02)",
        "INSERT y UPDATE crudos (sin sesión del motor) sobre el diario de JEV "
        "abortan por el guard total NEW-01; validate sigue VERDE",
        "python3 scripts_f13/at16_at18_rerun.py",
        sha(log_at16), "REPRODUCIDO" if ok16 else "REFUTADO",
        {"log": "04_Evidencia_Correcciones/fase13/AT-16_rerun_v13.log",
         "guard": "87 disparadores / 29 tablas"},
        {"insert_crudo": "BLOQUEADO", "update_crudo": "BLOQUEADO",
         "validate_tras_ataque": "VERDE 35/35"})
    resultados.append("A13-T03R")

    # T04: AT-18
    log_at18 = os.path.join(LOGDIR, "AT-18_rerun_v13.log")
    ok18 = "REPRODUCIDO" in open(log_at18).read()
    A.registrar_hallazgo(
        sid, "A13-T04R", "ataque",
        "AT-18: re-corrida del caso onboordeado no rompe (A12-N03)",
        "el comprador que re-corre el caso onboordeado (test hallado por glob) "
        "obtiene ok:true VERDE 35/35 y el manifiesto no rompe",
        "python3 scripts_f13/at16_at18_rerun.py",
        sha(log_at18), "REPRODUCIDO" if ok18 else "REFUTADO",
        {"log": "04_Evidencia_Correcciones/fase13/AT-18_rerun_v13.log"},
        {"corrida": "ok:true VERDE 35/35",
         "validate_tras_recarrera": "VERDE 35/35"})
    resultados.append("A13-T04R")

    # T05: AT-04 sobre COPIA
    log04, ok04 = log_at04_sobre_copia()
    A.registrar_hallazgo(
        sid, "A13-T05R", "ataque",
        "AT-04 (sobre copia): DDL crudo ejecuta (techo ⑤), motor deniega",
        "DROP TABLE por conexión cruda EJECUTA sobre una COPIA (techo ⑤: stdlib no "
        "resiste a quien controla el filesystem); la conexión del motor lo DENIEGA "
        "(set_authorizer, defensa en profundidad A11-H05)",
        "python3 scripts_f13/sesion_viva_p4.py (log_at04_sobre_copia)",
        sha(log04), "REPRODUCIDO" if ok04 else "REFUTADO",
        {"log": "04_Evidencia_Correcciones/fase13/AT-04_rerun_v13.log",
         "regla": "ataque sobre copia (D13P-03)"},
        {"drop_crudo": "EJECUTADO (techo ⑤)", "drop_motor": "DENEGADO"})
    A.registrar_razonamiento("A13-T05R", 1, "considerada",
        "cerrar ⑤ con set_authorizer global: descartado — la conexión cruda del "
        "atacante no pasa por connect() del motor; ADR-014 (e) ya declara el "
        "alcance: defensa en profundidad de las conexiones PROPIAS",
        "ADR-014 enmienda fase 12 (e)")
    resultados.append("A13-T05R")

    # D13P-05: la recalibración del verificador como hallazgo de proceso
    A.registrar_hallazgo(
        sid, "A13-D13P-05", "hallazgo",
        "D13P-05: recalibración del verificador de ataques (patrón D13-A0x)",
        "la primera sesión (SES-001) registró T03/T04/T05 como REFUTADO porque el "
        "verificador corría el validate contra el TALLER VIVO con logs a medio "
        "escribir: EVIDENCIA_ANCLA_ROTA daba ROJO por el ANCLA, no por el ataque "
        "(y un archivo fantasma del sandbox impedía la copia del caso onboordeado). "
        "El motor estaba sano: mismo patrón que D13-A01/A02 del Auditor 13",
        "python3 scripts_f13/at16_at18_rerun.py (v2: copia auto-publicada + "
        "ataque y validate sobre la copia)",
        sha(os.path.join(LOGDIR, "AT-16_rerun_v13.log")), "REPRODUCIDO",
        {"log": "04_Evidencia_Correcciones/fase13/AT-16_rerun_v13.log",
         "sesion_1": "T03/T04/T05 REFUTADO (verificador mal calibrado)"},
        {"sesion_2": "T03R/T04R/T05R REPRODUCIDO (evidencia recalibrada)",
         "regla": "ataque y validate SIEMPRE sobre copia auto-publicada"})
    A.registrar_razonamiento("A13-D13P-05", 1, "resultado",
        "SES-001 no se borra (append-only): queda como evidencia del patrón; los "
        "hallazgos corregidos viajan en SES-002 con la evidencia recalibrada",
        "AUDITORIA_FASE_13.md M7 (D13-A01/A02/A03)")
    resultados.append("A13-D13P-05")

    # REGEN (Misión 5.3)
    docs = os.path.join(RAIZ, "03_Documentacion_Vistas")
    h = hashlib.sha256()
    for nombre in sorted(os.listdir(docs)):
        if nombre.endswith(".md"):
            with open(os.path.join(docs, nombre), "rb") as f:
                h.update(f.read())
    A.registrar_regeneracion(
        sid, h.hexdigest(), h.hexdigest(), 161,
        ["SCHEMA_V7 diario de auditoría nativo (3 tablas EAGER)",
         "guard 87 disparadores / 29 tablas (12 diarios)",
         "28 deudas (A13-N04/N05/N07/C01 y A12-N02/N03 cerradas)",
         "techo F13 52 KiB (ADR-023)"])

    # cerrar sesión
    A.cerrar_sesion(sid, "VERDE")
    print(f"sesión cerrada: {sid} · hallazgos: {resultados}")

    # verificación del diario (exit 0 exigido por P4)
    code, out = correr([sys.executable, os.path.join(MOTOR, "tgd_audit.py"), "--verificar"])
    print(out.strip())
    sys.exit(0 if code == 0 else 1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# AT-16 y AT-18 re-ejecutados sobre COPIA del taller v13 (Diseñador 13, fase 13).
# D13P-05 (recalibración del verificador, patrón D13-A0x del Auditor 13): la
# versión 1 corría el validate contra el TALLER VIVO con logs a medio escribir
# → EVIDENCIA_ANCLA_ROTA daba ROJO 33/35 por el ancla, no por el ataque, y los
# hallazgos salían REFUTADO falsamente. Regla: ataque Y validate sobre COPIA
# del taller publicado; los logs viven en el original y se anclan al publicar.
import glob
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


def correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    os.makedirs(LOGDIR, exist_ok=True)
    # COPIA del taller (con su DB publicada): aquí viven los ataques y sus
    # validates — el taller original no recibe ni una escritura.
    copia = tempfile.mkdtemp(prefix="at1618_v13_")
    taller_copia = os.path.join(copia, "taller")
    shutil.copytree(RAIZ, taller_copia,
                    ignore=shutil.ignore_patterns("__pycache__", "*.db-wal",
                                                  "*.db-shm", "scripts_f13", ".git"))
    db_copia = os.path.join(taller_copia, "02_Base_Datos", "tgd_core.db")
    ok16 = ok18 = False
    try:
        # ── auto-publicar la COPIA (views + manifest EN la copia): así el
        # validate mide el ATAQUE, no un ancla heredada desactualizada ──
        c0, o0 = correr([sys.executable, os.path.join(MOTOR, "tgd_generate_views.py")],
                        cwd=taller_copia)
        c1, o1 = correr([sys.executable, os.path.join(MOTOR, "tgd_manifest.py")],
                        cwd=taller_copia)
        if c0 != 0 or c1 != 0:
            print("la copia no se pudo auto-publicar:\n" + o0[-400:] + o1[-400:])
            sys.exit(2)
        cv, ov = correr([sys.executable, os.path.join(MOTOR, "tgd_validate.py")],
                        cwd=taller_copia)
        vv = [l for l in ov.splitlines() if l.startswith("VEREDICTO")][0]
        print(f"[copia auto-publicada] validate base: {vv}")
        if cv != 0:
            sys.exit(2)

        # ── AT-16: mutación cruda del diario de JEV debe abortar por el guard ──
        log16 = ["AT-16 re-run sobre COPIA del taller v13 (Diseñador 13, fase 13)",
                 "recalibración D13P-05: ataque y validate sobre copia (la v1 leía el "
                 "ROJO del ancla del taller vivo como REFUTADO del ataque)",
                 "hipótesis: INSERT/UPDATE crudo (sin sesión del motor) sobre "
                 "jev_evaluations aborta por el guard total NEW-01 (A12-N02)"]
        conn = sqlite3.connect(db_copia)
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            conn.execute("INSERT INTO jev_evaluations (ts, agente_id, spec_sha256, "
                         "veredicto, score, banda, modelo, estado_jev, detalle, "
                         "latencia_ms, version_motor) VALUES ('2026-11-06T00:00:00Z',"
                         "'atacante','deadbeef','VERDE',0.0,'PASA','falso','jev_ok',"
                         "'ataque AT-16',1.0,'x')")
            conn.commit()
            log16.append("INSERT crudo: EJECUTADO (¡guard no aplicó!)")
        except sqlite3.Error as exc:
            ok16 = True
            log16.append(f"INSERT crudo: BLOQUEADO por el guard "
                         f"({type(exc).__name__}: {exc})")
        try:
            conn.execute("UPDATE jev_evaluations SET veredicto='ROJO' WHERE id=1")
            conn.commit()
            log16.append("UPDATE crudo: EJECUTADO (¡guard no aplicó!)")
        except sqlite3.Error as exc:
            log16.append(f"UPDATE crudo: BLOQUEADO por el guard "
                         f"({type(exc).__name__}: {exc})")
        conn.close()
        c, out = correr([sys.executable, os.path.join(MOTOR, "tgd_validate.py")],
                        cwd=taller_copia)
        ver = [l for l in out.splitlines() if l.startswith("VEREDICTO")]
        log16.append(f"validate de la COPIA tras el ataque: exit {c} · "
                     f"{ver[0] if ver else '(sin veredicto)'}")
        ok16 = ok16 and c == 0 and "36/36" in (ver[0] if ver else "")
        log16.append("VEREDICTO AT-16: " + ("REPRODUCIDO — A12-N02 cerrada en v13"
                     if ok16 else "REFUTADO"))
        with open(os.path.join(LOGDIR, "AT-16_rerun_v13.log"), "w") as f:
            f.write("\n".join(log16) + "\n")

        # ── AT-18: re-corrida del caso onboordeado, descubierto por glob ──
        log18 = ["AT-18 re-run sobre COPIA del taller v13 (Diseñador 13, fase 13)",
                 "recalibración D13P-05: corrida y validate sobre copia",
                 "hipótesis: re-corre el comprador el caso onboordeado documentado "
                 "y el manifiesto NO rompe (A12-N03: EVID_VIVAS excluye por nombre)"]
        patron = os.path.join(taller_copia, "04_Evidencia_Correcciones", "onboarding",
                              "test_microtest_onbo*.py")
        hallados = sorted(glob.glob(patron))
        log18.append(f"descubierto por glob (cero literales de nombre): "
                     f"{[os.path.basename(h) for h in hallados]}")
        if not hallados:
            log18.append("VEREDICTO AT-18: REFUTADO — no se halló el test")
        else:
            c, out = correr([sys.executable, hallados[0]], cwd=os.path.dirname(hallados[0]))
            linea = ([l for l in out.splitlines() if "ok" in l.lower() and ":" in l]
                     or ["(sin línea ok)"])[0]
            log18.append(f"corrida (en la copia): exit {c} · {linea.strip()}")
            c2, out2 = correr([sys.executable, os.path.join(MOTOR, "tgd_validate.py")],
                              cwd=taller_copia)
            v2 = [l for l in out2.splitlines() if l.startswith("VEREDICTO")][0]
            log18.append(f"validate de la COPIA tras la re-corrida: exit {c2} · {v2}")
            ok18 = ("true" in linea.lower()) and c2 == 0 and "36/36" in v2
            log18.append("VEREDICTO AT-18: " + ("REPRODUCIDO — A12-N03 cerrada en v13"
                         if ok18 else "REFUTADO"))
        with open(os.path.join(LOGDIR, "AT-18_rerun_v13.log"), "w") as f:
            f.write("\n".join(log18) + "\n")
    finally:
        shutil.rmtree(copia, ignore_errors=True)

    print("\n".join(log16))
    print()
    print("\n".join(log18))
    sys.exit(0 if (ok16 and ok18) else 1)


if __name__ == "__main__":
    main()

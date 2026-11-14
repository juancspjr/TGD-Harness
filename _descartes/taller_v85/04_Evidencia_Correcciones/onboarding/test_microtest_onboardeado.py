#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# test_microtest_onboardeado.py — Caso de prueba del supuesto documentado en
# README_MICROTEST.md (v11.2, ADR-MICROTEST-CTX): sobre un proyecto YA
# ONBOARDEADO (dominio sembrado, línea base VERDE completa) el micro-test
# DEBE reportar ok:true con contexto "onboardeado" y veredicto VERDE 35/35 —
# la contracara del contexto semilla (núcleo sin dominio), donde ok:true
# certifica la no-regresión de seguridad/estructura. Método: copia íntegra
# del taller a un staging desechable (checkpoint WAL previo: la copia sale
# completa), micro-test sobre el staging (el taller no se toca), cotejo del
# scoreboard, log estable a onboarding/, y constancia de que la base real
# no mutó (GSH antes == después). Red: DENEGADA (cero tokens).

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", ".."))
DB = os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db")
ONBOARDING = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ONBOARDING, "log_microtest_onboardeado.txt")


def _gsh_local():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
                         ).fetchone()[0]
    finally:
        c.close()


def main():
    t0 = time.perf_counter()
    gsh_antes = _gsh_local()
    # checkpoint: el WAL se compacta a la base principal ANTES de copiar,
    # la copia del staging sale completa (sin depender de -wal/-shm, que la
    # copia ignora igual que el propio micro-test).
    con = sqlite3.connect(DB)
    con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.close()

    staging_padre = tempfile.mkdtemp(prefix="tgd_mt_onboard_")
    staging = os.path.join(staging_padre, "TGD_Audit_Package")
    shutil.copytree(RAIZ, staging, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", "*.db-wal", "*.db-shm", "*.zip",
        "microtest_scoreboard.json"))
    lineas = []
    try:
        r = subprocess.run([sys.executable, os.path.join("01_Motor_SSoT",
                                                         "tgd_microtest_f11.py")],
                           cwd=staging, capture_output=True, text=True, timeout=600)
        lineas.append("== micro-test sobre staging del TALLER (onboardeado) ==")
        lineas.append(r.stdout.rstrip())
        try:
            res = json.loads(r.stdout)
        except ValueError:
            res = {}
        ok = (r.returncode == 0 and res.get("ok") is True
              and res.get("contexto") == "onboardeado"
              and res.get("fases", {}).get("veredicto", {}).get("verde") is True)
        lineas.append("")
        lineas.append(f"returncode={r.returncode} · ok={res.get('ok')} · "
                      f"contexto={res.get('contexto')} · "
                      f"veredicto.verde={res.get('fases', {}).get('veredicto', {}).get('verde')}")
    finally:
        shutil.rmtree(staging_padre, ignore_errors=True)

    gsh_despues = _gsh_local()
    base_intacta = gsh_antes == gsh_despues
    veredicto = ("CASO ONBOARDEADO: ok:true · contexto onboardeado · veredicto "
                 "VERDE 35/35" if ok else "CASO ONBOARDEADO: FALLO")
    lineas.append("")
    lineas.append(f"== constancia de la base real ==")
    lineas.append(f"GSH antes  : {gsh_antes}")
    lineas.append(f"GSH después : {gsh_despues}")
    lineas.append(f"base intacta: {'SÍ' if base_intacta else 'NO'}")
    lineas.append(f"== {veredicto} ==")
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(veredicto)
    print(f"log estable : {os.path.relpath(LOG, RAIZ)} "
          f"({round(time.perf_counter() - t0, 1)} s)")
    if not (ok and base_intacta):
        print("FALLO: revisar " + LOG)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_restore.py — Resume-from-ZIP (F22-I, ADR-038 §resume): recupera el
# taller desde un ZIP entregado, VERIFICÁNDOLO antes de tocar nada.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura del staging y del
# GSH; la base del taller solo se reemplaza tras validar el staging).
# Autoriza: ADR-010 (SSoT), ADR-015 (raíz de confianza), ADR-038
# (observabilidad: delivered == running).
# Protocolo: unzip en staging desechable → validate sobre el staging (el
# motor del PROPIO ZIP) → GSH del staging == GSH registrado en deliverables
# (o el GSH declarado por canal externo con --gsh) → solo entonces se
# reemplaza el taller, con backup pre-restore. Si algo no converge: ABORTA
# y declara (no toca el taller). Sin esto, cada turno es un acto de fe.
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _gsh_de(taller):
    import sqlite3
    c = sqlite3.connect(f"file:{taller}/02_Base_Datos/tgd_core.db?mode=ro", uri=True)
    try:
        fila = c.execute("SELECT value FROM ssot_meta WHERE "
                         "key='GLOBAL_STATE_HASH'").fetchone()
        return fila[0] if fila else None
    finally:
        c.close()


def _buscar_proyecto(staging):
    """Localiza 05_PROYECTO/taller_v13 (o el taller directo) en el staging."""
    for r, dirs, _ in os.walk(staging):
        if os.path.basename(r) == "taller_v13" and                 os.path.isdir(os.path.join(r, "01_Motor_SSoT")) and                 os.path.isdir(os.path.join(r, "02_Base_Datos")):
            return r
    return None


def restaurar(zip_path, taller_destino, gsh_declarado=None, log=print):
    """Devuelve (ok, gsh) — aborta sin tocar el taller si algo no converge."""
    if not os.path.isfile(zip_path):
        log(f"[RESTORE] ABORTA: no existe {zip_path}")
        return False, None
    log(f"[RESTORE] zip: {zip_path} · sha256 {_sha(zip_path)[:16]}…")
    staging = tempfile.mkdtemp(prefix="tgd_restore_")
    try:
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(staging)
        proyecto = _buscar_proyecto(staging)
        if proyecto is None:
            log("[RESTORE] ABORTA: el ZIP no contiene 05_PROYECTO/taller_v13 "
                "(estructura de entregable TGD) — declarar el hallazgo, no "
                "reconstruir a ciegas")
            return False, None
        env = {**os.environ}
        r = subprocess.run([sys.executable, "01_Motor_SSoT/tgd_validate.py"],
                           cwd=proyecto, capture_output=True, text=True, env=env,
                           timeout=300)
        ver = next((l for l in (r.stdout or "").splitlines()
                    if l.startswith("VEREDICTO:")), "SIN VEREDICTO")
        log(f"[RESTORE] validate del staging: {ver}")
        if "VERDE" not in ver:
            log("[RESTORE] ABORTA: el proyecto del ZIP no valida VERDE — "
                "el entregable no es confiable")
            return False, None
        gsh = _gsh_de(proyecto)
        log(f"[RESTORE] GSH del staging: {gsh}")
        # fuente del GSH esperado: (1) --gsh del canal externo; (2) el diario
        # deliverables del propio taller en ejecución (último registrado)
        esperado = gsh_declarado
        if esperado is None and os.path.isdir(os.path.join(taller_destino,
                                                           "02_Base_Datos")):
            import sqlite3
            try:
                c = sqlite3.connect(f"file:{taller_destino}/02_Base_Datos/"
                                    "tgd_core.db?mode=ro", uri=True)
                fila = c.execute("SELECT gsh FROM deliverables ORDER BY id DESC "
                                 "LIMIT 1").fetchone()
                c.close()
                if fila:
                    esperado = fila[0]
            except sqlite3.OperationalError:
                pass  # sin tabla deliverables (taller pre-V9)
        if esperado is None:
            log("[RESTORE] ABORTA: sin GSH esperado (ni --gsh ni deliverables) "
                "— la restauración es un acto de fe sin él; declárelo por canal "
                "separado (VALORES_EXTERNOS)")
            return False, None
        if gsh != esperado:
            log(f"[RESTORE] ABORTA: GSH del ZIP {gsh[:12]}… != esperado "
                f"{esperado[:12]}… — el ZIP no es el estado registrado; "
                "declarar la discrepancia")
            return False, None
        # converge: backup pre-restore y reemplazo
        bak = taller_destino + "_backup_pre_restore.zip"
        if os.path.exists(bak):
            os.remove(bak)
        with zipfile.ZipFile(bak, "w", zipfile.ZIP_DEFLATED) as z:
            for r_, _, files in os.walk(taller_destino):
                for fn in sorted(files):
                    p = os.path.join(r_, fn)
                    z.write(p, os.path.relpath(p, os.path.dirname(taller_destino)))
        log(f"[RESTORE] backup pre-restore: {bak} · sha256 {_sha(bak)[:16]}…")
        shutil.rmtree(taller_destino)
        shutil.copytree(proyecto, taller_destino,
                        ignore=shutil.ignore_patterns("__pycache__"))
        log(f"[RESTORE] OK: taller restaurado en {taller_destino} · GSH {gsh}")
        return True, gsh
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(
        description="Resume-from-ZIP: restaura el taller desde un entregable "
                    "VERIFICADO (ADR-038 §resume, F22-I)")
    ap.add_argument("zip", help="ruta del ZIP entregado")
    ap.add_argument("--destino",
                    default=os.path.abspath(os.path.join(
                        os.path.dirname(os.path.dirname(
                            os.path.abspath(__file__))), )),
                    help="raíz del taller a restaurar (default: la del motor)")
    ap.add_argument("--gsh", default=None,
                    help="GSH declarado por canal separado (VALORES_EXTERNOS); "
                         "si se omite se lee del diario deliverables del taller")
    args = ap.parse_args()
    # el destino por defecto es el PADRE del motor (raíz del taller)
    destino = args.destino
    if os.path.basename(destino) == "01_Motor_SSoT":
        destino = os.path.dirname(destino)
    if not os.path.isdir(os.path.join(destino, "01_Motor_SSoT")) and \
            os.path.isdir(os.path.join(os.path.dirname(destino), "01_Motor_SSoT")):
        destino = os.path.dirname(destino)
    ok, gsh = restaurar(args.zip, destino, args.gsh)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

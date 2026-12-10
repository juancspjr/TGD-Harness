#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: ninguna propia; delega en tgd_battery (copias).
"""Batería adversarial en procesos paralelos (H1, F1).

Cada prueba sigue atacando SU propia copia desechable. El padre crea UNA
instantánea del taller y la comparte en solo-lectura; cada worker copia de
ella a su temp. No hay estado compartido entre pruebas: son procesos
separados, no hilos. El default del paquete sigue siendo serial hasta que
la igualdad por-test esté demostrada.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
import datetime
import json
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_battery as B


def _worker(payload):
    idx, snap, evid, fam = payload
    import tgd_battery as W
    W._SNAP = [snap]
    W.EVID = evid
    W._FAMILIA_CACHE.update(fam)
    pid, desc, fn = W.PRUEBAS[idx]
    t0 = time.time()
    try:
        ok, detalle = fn()
    except Exception as exc:
        ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
    return {"idx": idx, "id": pid, "ataque": desc, "conforme": bool(ok),
            "observado": detalle, "segundos": round(time.time() - t0, 3)}


def pruebas_paralelas(workers=8, log=print):
    """97 pruebas en procesos; mismo formato de log/JSON que el serial."""
    os.makedirs(B.EVID, exist_ok=True)
    snap = B._snapshot_raiz()
    # H11: una sola corrida por familia (f15/f16) para TODOS los workers.
    # Antes, con 8 workers, P29-P34 lanzaban 6 familias f16 en paralelo y
    # agotaban el timeout de 600 s (91/97). El resultado es el mismo para el
    # mismo taller; la cache es por corrida, no persiste entre ciclos.
    fam = {}
    for mod in ("tgd_battery_f15.py", "tgd_battery_f16.py"):
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), mod)
        if os.path.isfile(ruta):
            r = subprocess.run(
                [sys.executable, "-B", os.path.join("01_Motor_SSoT", mod), "--json"],
                cwd=B.RAIZ, capture_output=True, text=True, timeout=900)
            fam[mod] = (r.returncode, r.stdout, r.stderr)
    workers = max(1, min(int(workers), len(B.PRUEBAS)))
    payloads = []
    for i, (_pid, _desc, _fn) in enumerate(B.PRUEBAS):
        edir = tempfile.mkdtemp(prefix=f"tgd_evid_{i:02d}_")
        payloads.append((i, snap, os.path.join(edir, "evid"), fam))
    resultados = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        fut = [ex.submit(_worker, p) for p in payloads]
        for f in as_completed(fut):
            resultados.append(f.result())
    resultados.sort(key=lambda r: r["idx"])
    conformes = sum(1 for r in resultados if r["conforme"])
    lineas = ["=" * 78,
              "TGD · tgd_package.py — batería adversarial de la raíz de confianza (ADR-015)",
              "Cada prueba ataca una COPIA desechable del paquete; el original no se toca.",
              f"[PARALELO] workers={workers} · snapshot compartido solo-lectura",
              "=" * 78]
    for r in resultados:
        lineas.append(f"[{'CONFORME' if r['conforme'] else 'FALLA'}] {r['id']} · {r['ataque']}")
        lineas.append(f"          {r['observado']}")
    lineas.append("=" * 78)
    lineas.append(f"BATERÍA: {conformes}/{len(resultados)} conformes")
    with open(os.path.join(B.EVID, "11_pruebas_activas_v7_5.log"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    with open(os.path.join(B.EVID, "11_pruebas_activas_v7_5.json"), "w",
              encoding="utf-8") as f:
        json.dump({"fecha": datetime.datetime.now().isoformat(timespec="seconds"),
                   "conformes": conformes, "total": len(resultados),
                   "workers": workers, "pruebas": resultados}, f,
                  ensure_ascii=False, indent=1)
    for l in lineas:
        log(l)
    return conformes, len(resultados), resultados


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="batería paralela H1")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    c, t, _ = pruebas_paralelas(a.workers)
    raise SystemExit(0 if c == t else 1)

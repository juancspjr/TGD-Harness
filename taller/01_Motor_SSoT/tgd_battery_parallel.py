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


# BATOPT S2 (2026-12-10): telemetría por prueba — cuántas copias y cuántos
# subprocesos lanza cada caso y cuánto tiempo se va en ello. La pared de la
# batería se gobierna midiendo su mecanismo (copias/subprocesos), no solo
# su veredicto. Los contadores envuelven correr/_copia/_validar SOLO en
# tgd_battery: es el embudo único — cada familia (f8/f9/f10/f11*) define sus
# helpers delegando en tgd_battery en tiempo de ejecución, así que contar
# aquí cuenta cada copia/subproceso exactamente una vez (parchear también
# las familias contaba dos veces vía sus delegaciones, medido en sandbox).
# Se restauran en finally: el comportamiento del caso no cambia, solo se cuenta.
_TELEM_KIND = {"_copia": "copias", "correr": "subprocesos",
               "_correr": "subprocesos", "_validar": "validar"}


def _instalar_telemetria(cnt):
    import sys as _sys
    parches = []
    for mod in list(_sys.modules.values()):
        if mod is None or getattr(mod, "__name__", "") != "tgd_battery":
            continue
        for attr, kind in _TELEM_KIND.items():
            orig = getattr(mod, attr, None)
            if not callable(orig) or getattr(orig, "_batopt_wrap", False):
                continue

            def _w(*a, _orig=orig, _kind=kind, **kw):
                cnt[_kind + "_n"] += 1
                _t = time.time()
                try:
                    return _orig(*a, **kw)
                finally:
                    cnt[_kind + "_t"] += time.time() - _t

            _w._batopt_wrap = True
            try:
                setattr(mod, attr, _w)
                parches.append((mod, attr, orig))
            except Exception:
                pass
    return parches


def _restaurar_telemetria(parches):
    for mod, attr, orig in reversed(parches):
        try:
            setattr(mod, attr, orig)
        except Exception:
            pass


def _worker(payload):
    idx, pid, snap, evid, fam = payload
    import tgd_battery as W
    W._SNAP = [snap]
    W.EVID = evid
    W._FAMILIA_CACHE.update(fam)
    # F22-Q-V62: el worker resuelve por PID (no por índice): el índice del
    # padre sigue sirviendo para ordenar, pero el fn se busca por id — un
    # subconjunto de PRUEBAS en el padre ya no desalineaba los workers.
    pid, desc, fn = next(t for t in W.PRUEBAS if t[0] == pid)
    cnt = {"copias_n": 0, "copias_t": 0.0, "subprocesos_n": 0,
           "subprocesos_t": 0.0, "validar_n": 0, "validar_t": 0.0}
    parches = _instalar_telemetria(cnt)
    # BATOPT S3: guardian del snapshot por stat — si la prueba escribio
    # in-place sobre un archivo enlazado, el snapshot compartido cambio y el
    # resultado es INVALIDO (fail-closed), nunca un CONFORME contaminado.
    _stat_antes = W._stat_links(snap)
    t0 = time.time()
    try:
        ok, detalle = fn()
    except Exception as exc:
        ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
    finally:
        _restaurar_telemetria(parches)
    if W._stat_links(snap) != _stat_antes:
        ok = False
        detalle = (f"{detalle} | GUARDIAN_HARDLINK: el snapshot compartido cambio "
                   "durante la prueba (escritura in-place sobre enlace) — INVALIDO")
    # D6 (2026-12-12): en ruta de cache de familia, la pared del worker es
    # ~0 (acierto instantaneo); el tiempo REAL del caso viene en el JSON del
    # subproceso de la familia (pruebas[].segundos). Sin este override, la
    # telemetria de familias f15/f16 rendia ~0 en cada FINAL.
    _seg = round(time.time() - t0, 3)
    if fam:
        try:
            import json as _json
            for _rc, _out, _err in fam.values():
                for _q in _json.loads(_out).get("pruebas", []):
                    if _q.get("id") == pid and isinstance(_q.get("segundos"), (int, float)):
                        _seg = round(float(_q["segundos"]), 3)
        except Exception:
            pass
    return {"idx": idx, "id": pid, "ataque": desc, "conforme": bool(ok),
            "observado": detalle, "segundos": _seg,
            "copias": cnt["copias_n"], "seg_copias": round(cnt["copias_t"], 3),
            "subprocesos": cnt["subprocesos_n"],
            "seg_subprocesos": round(cnt["subprocesos_t"], 3),
            "validar": cnt["validar_n"], "seg_validar": round(cnt["validar_t"], 3)}


def pruebas_paralelas(workers=None, log=print):
    """Las pruebas de PRUEBAS en procesos; mismo formato de log/JSON que el serial."""
    os.makedirs(B.EVID, exist_ok=True)
    # F22-Q-V62 (H2): cache AST firmada compartida entre subprocesos de la
    # bateria (opt-in por env en ast_sha256; sin clave en el entorno de los
    # workers simplemente no se usa). Los workers heredan el entorno.
    os.environ.setdefault("TGD_AST_CACHE_DIR",
                          os.path.join(tempfile.gettempdir(), "tgd_ast_cache"))
    snap = B._snapshot_raiz()
    # H11: una sola corrida por familia (f15/f16) para TODOS los workers.
    # Antes, con 8 workers, P29-P34 lanzaban 6 familias f16 en paralelo y
    # agotaban el timeout de 600 s (91/97). El resultado es el mismo para el
    # mismo taller; la cache es por corrida, no persiste entre ciclos.
    # F22-Q-V62: las familias corren en hilos concurrentes ENTRE SÍ, antes
    # del pool (antes en serie: 28s + 184s). El solape con el pool se probó
    # y se descartó medido: bajo contención (8 workers sobre 4 núcleos) la
    # familia f16 superó su timeout de 900 s (crash de la corrida final);
    # en serie dedicada completa en ~184 s. Cada prueba sigue atacando SU
    # copia; la cache por corrida es la misma de H11.
    from concurrent.futures import ThreadPoolExecutor as _TPE

    def _corre_familia(mod):
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), mod)
        if not os.path.isfile(ruta):
            return mod, None
        r = subprocess.run(
            [sys.executable, "-B", os.path.join("01_Motor_SSoT", mod), "--json"],
            cwd=B.RAIZ, capture_output=True, text=True, timeout=900)
        return mod, (r.returncode, r.stdout, r.stderr)

    _mods_fam = [m for m in ("tgd_battery_f15.py", "tgd_battery_f16.py")
                 if os.path.isfile(os.path.join(
                     os.path.dirname(os.path.abspath(__file__)), m))]
    _ids_fam = {pid for pid, _desc, _fn in B.PRUEBAS
                if pid.startswith("P28.") or pid in
                ("P29", "P30", "P31", "P32", "P33", "P34")}
    # F22-Q-V62: default por núcleos (tope 8): 8 workers sobre 4 núcleos no
    # midió mejor que 4 (A/B en subconjunto pesado: 238s vs 225s, varianza
    # declarada) y multiplica memoria por copia. Explícito siempre manda.
    # BATOPT S1 (2026-12-10, medido en copia): con trabajo dominado por
    # copytree + subprocesos, la contención manda sobre el paralelismo —
    # subconjunto fijo de 6: W1=49,3s W2=35,2s W4=44,7s W8=42,5s (CPU total
    # x4,7 a W8) y sandbox before/after 59,2s (W8) vs 47,6s (default 4).
    # Default = cpu//2 (tope 4): en 4 núcleos son 2 workers; un --workers
    # explícito siempre manda.
    if workers is None:
        workers = max(1, min(4, (os.cpu_count() or 4) // 2))
    workers = max(1, min(int(workers), len(B.PRUEBAS)))
    payloads = []
    for i, (_pid, _desc, _fn) in enumerate(B.PRUEBAS):
        edir = tempfile.mkdtemp(prefix=f"tgd_evid_{i:02d}_")
        payloads.append((i, _pid, snap, os.path.join(edir, "evid"), {}))
    fam_payloads = [p for p in payloads if p[1] in _ids_fam]
    otros_payloads = [p for p in payloads if p[1] not in _ids_fam]
    resultados = []
    with _TPE(max_workers=2) as tex:
        fam = {}
        for f in [tex.submit(_corre_familia, m) for m in _mods_fam]:
            mod, res = f.result()
            if res is not None:
                fam[mod] = res
    with ProcessPoolExecutor(max_workers=workers) as ex:
        # F22-Q-V62 (B3): scheduling LPT — primero las caras segun el artefacto
        # previo (heuristica de orden, no asercion); el resultado se ordena por
        # idx al final igual que siempre.
        try:
            _prev = {q["id"]: q.get("segundos", 0) for q in json.load(open(
                os.path.join(B.RAIZ, "04_Evidencia_Correcciones", "tgd_logs_v7_5",
                             "11_pruebas_activas_v7_5.json"), encoding="utf-8-sig")).get("pruebas", [])}
        except Exception:
            _prev = {}
        otros_ordenados = sorted(otros_payloads, key=lambda p: -_prev.get(p[1], 0))
        futs = [ex.submit(_worker, p) for p in otros_ordenados]
        futs += [ex.submit(_worker, (i, pid, snap, evid, fam))
                 for (i, pid, snap, evid, _x) in fam_payloads]
        for f in as_completed(futs):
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
    ap.add_argument("--workers", type=int, default=None,
                    help="default: cpu//2 (tope 4); ver BATOPT S1")
    a = ap.parse_args()
    c, t, _ = pruebas_paralelas(a.workers)
    raise SystemExit(0 if c == t else 1)

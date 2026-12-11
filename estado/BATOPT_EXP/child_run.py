"""Hijo sandbox: corre un SUBCONJUNTO de la bateria del arbol dado (copia),
con EVID temporal propio. Uso:
  child_run.py --raiz <copia> --ids P01,P06 --workers 8|default --out <json> [--no-families]
"""
import argparse, json, os, sys, time
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--workers", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-families", action="store_true")
    a = ap.parse_args()

    raiz = a.raiz
    sys.path.insert(0, os.path.join(raiz, "01_Motor_SSoT"))
    os.chdir(raiz)
    os.environ["TGD_RAIZ"] = raiz
    ids = set(a.ids.split(","))
    if a.no_families:
        for m in ("tgd_battery_f15.py", "tgd_battery_f16.py"):
            p = Path(raiz) / "01_Motor_SSoT" / m
            if p.exists():
                p.unlink()
    import tgd_battery as B
    import tgd_battery_parallel as P

    B.PRUEBAS = [t for t in B.PRUEBAS if t[0] in ids]
    evid = str(Path(a.out).parent / ("evid_" + Path(a.out).stem))
    os.makedirs(evid, exist_ok=True)
    B.EVID = evid
    w = None if a.workers == "default" else int(a.workers)
    t0 = time.time()
    conf, tot, res = P.pruebas_paralelas(w)
    wall = round(time.time() - t0, 1)
    meta = {}
    try:
        meta = json.loads(Path(B.EVID, "11_pruebas_activas_v7_5.json").read_text(encoding="utf-8-sig"))
    except Exception:
        pass
    out = {"wall": wall, "workers_pedidos": a.workers, "workers_usados": meta.get("workers"),
           "conformes": conf, "total": tot,
           "pruebas": [{"id": r["id"], "conforme": r["conforme"], "segundos": r.get("segundos"),
                        "copias": r.get("copias"), "seg_copias": r.get("seg_copias"),
                        "subprocesos": r.get("subprocesos"), "seg_subprocesos": r.get("seg_subprocesos"),
                        "validar": r.get("validar"), "seg_validar": r.get("seg_validar")} for r in res]}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"CHILD wall={wall}s workers_usados={meta.get('workers')} conformes={conf}/{tot}")


if __name__ == "__main__":
    main()

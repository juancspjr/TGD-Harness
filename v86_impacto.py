# -*- coding: utf-8 -*-
"""V86 · calcula el analisis de impacto EXACTO de una spec (misma funcion del preflight).
Uso: python -B v86_impacto.py <target_dir> <spec.json>
"""
import sys, json, os
from pathlib import Path

target = Path(sys.argv[1]).resolve()
spec_path = Path(sys.argv[2]).resolve()
os.chdir(target)
sys.path.insert(0, str(target / "01_Motor_SSoT"))
import tgd_preflight as P
import tgd_common as C

conn = C.connect(readonly=True)
try:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    a = P._analisis_de_impacto(conn, spec)
    nodos_grafo = set(a.get("nodos_del_grafo", []))
    req = sorted(set(a.get("requeridos", [])))
    nv = sorted(set(a.get("no_visibles_requeridos", [])))
    tr = sorted(set(a.get("nodos_transitivos", [])))
    drift = sorted(set(a.get("drift_no_entidad", [])))
    print(json.dumps({
        "requeridos": req, "no_visibles_requeridos": nv,
        "nodos_transitivos": tr, "drift_no_entidad": drift,
        "tocados": sorted(a.get("tocados", [])),
        "requeridos_fuera_del_grafo": [n for n in req if n not in nodos_grafo],
        "transitivos_fuera_del_grafo": [n for n in tr if n not in nodos_grafo],
        "n_nodos_del_grafo": len(nodos_grafo),
    }, ensure_ascii=False, indent=1))
finally:
    conn.close()

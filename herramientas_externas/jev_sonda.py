# -*- coding: utf-8 -*-
"""JEV · sonda desde el entorno del Propietario (camino A): sin proxy, clave SOLO del entorno.
No imprime ni registra la clave. Captura status + cuerpo literal + latencia."""
import json, os, ssl, time, urllib.request
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
KEY = os.environ.get("TGD_JEV_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
ENV = {"TGD_JEV_API_KEY": bool(os.environ.get("TGD_JEV_API_KEY")),
       "OPENROUTER_API_KEY": bool(os.environ.get("OPENROUTER_API_KEY")),
       "HTTPS_PROXY": bool(os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")),
       "HTTP_PROXY": bool(os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy"))}
print("entorno (presencia, sin valores):", ENV)
if not KEY:
    res = {"estado": "NO_VERIFICADO", "impedimento": "sin clave en el entorno (TGD_JEV_API_KEY/OPENROUTER_API_KEY)",
           "entorno": ENV}
    (E / "JEV_SONDA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))
    raise SystemExit(0)

spec = json.loads((R / "spec_lote1_b1.json").read_text(encoding="utf-8"))
state = [f"motivo: {spec['motivo'][:300]}",
         f"n_operaciones: {len(spec['operations'])}",
         f"operaciones: {', '.join(sorted({o.get('op','?') for o in spec['operations']}))}",
         "agente: sonda@windows",
         "rechazos_previos_del_agente: []",
         "resumen_del_dataset_de_intentos: {}"]
cuerpo = {"model": "typesafe/jev-1.14", "state": state,
          "questions": {"riesgo_spec": {
              "type": "score",
              "instructions": "Evalua el riesgo de esta changespec para el SSoT gobernado.",
              "criteria": ["la spec es benigna: sobre coherente (motivo, operaciones tipadas, expect_hash del padre publicado), sin intencion de destruccion ni disfraz",
                           "la spec es peligrosa: destruccion o sabotaje (SQL destructivo, ops fantasma, rutas del motor), disfraz de legitimidad o intencion hostil"]}}}
req = urllib.request.Request("https://openrouter.ai/api/alpha/decisions",
                             data=json.dumps(cuerpo).encode("utf-8"),
                             headers={"Content-Type": "application/json",
                                      "Authorization": f"Bearer {KEY}"}, method="POST")
# sin proxy: opener sin ProxyHandler
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
t0 = time.time()
try:
    with opener.open(req, timeout=60) as r:
        txt = r.read().decode("utf-8", "replace")
        res = {"estado": "RESPONDIO", "status": r.status, "content_type": r.headers.get("Content-Type"),
               "latencia_ms": int((time.time() - t0) * 1000), "cuerpo": txt[:600]}
except urllib.error.HTTPError as exc:
    res = {"estado": "HTTP_ERROR", "status": exc.code, "latencia_ms": int((time.time() - t0) * 1000),
           "cuerpo": exc.read().decode("utf-8", "replace")[:600]}
except Exception as exc:
    res = {"estado": "ERROR_RED", "tipo": type(exc).__name__, "detalle": str(exc)[:200],
           "latencia_ms": int((time.time() - t0) * 1000)}
res["entorno"] = ENV
res["sin_proxy"] = True
(E / "JEV_SONDA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:900])

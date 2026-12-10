# -*- coding: utf-8 -*-
# Cabecera de conexiones: ninguna (no abre la BD; solo serializa el veredicto ya calculado).
"""BAT-JSON (ADR-077) — contrato legible por maquina de tgd_validate.

Salida --json: {veredicto, n_conformes, n_total, rojos[{code,detalle}], gsh, toctou}
con CODIGO DE INVARIANTE por regla (R4: identidad del disparo). Reglas y orden:
  NO_DICT -> CAMPO_FALTA:<k> -> VEREDICTO_INVALIDO -> SUMA -> ROJO_SIN_ROJOS
  -> VERDE_CON_ROJOS -> VERDE_SIN_DENOMINADOR
El primero que falla es el fired_code. Ningun VERDE con n_total == 0 (prohibicion 7).

Aditivo: sin --json el comportamiento del validador no cambia (no toca la BD).
"""
import json
import os
import sys

ACTIVO = "--json" in sys.argv and os.path.basename(sys.argv[0]) == "tgd_validate.py"
REAL = sys.stdout
YA_EMITIDO = [False]


def validar_payload(d):
    """(ok, code) — el code es el invariante que dispara (o 'OK')."""
    if not isinstance(d, dict):
        return False, "NO_DICT"
    for k in ("veredicto", "n_conformes", "n_total", "rojos"):
        if k not in d:
            return False, "CAMPO_FALTA:%s" % k
    if d["veredicto"] not in ("VERDE", "ROJO"):
        return False, "VEREDICTO_INVALIDO"
    if not isinstance(d["rojos"], list):
        return False, "CAMPO_FALTA:rojos"
    if len(d["rojos"]) + d["n_conformes"] != d["n_total"]:
        return False, "SUMA"
    if d["veredicto"] == "ROJO" and not d["rojos"] and not d.get("toctou"):
        return False, "ROJO_SIN_ROJOS"
    if d["veredicto"] == "VERDE" and d["rojos"]:
        return False, "VERDE_CON_ROJOS"
    if d["veredicto"] == "VERDE" and d["n_total"] == 0:
        return False, "VERDE_SIN_DENOMINADOR"
    return True, "OK"


def construir_payload(resultados, gsh, toctou):
    n_total = len(resultados)
    rojos = [{"code": cid, "detalle": str(det)[:400]} for cid, ok, det in resultados if not ok]
    d = {"veredicto": "VERDE" if (len(rojos) == 0 and not toctou) else "ROJO",
         "n_conformes": n_total - len(rojos), "n_total": n_total,
         "rojos": rojos, "gsh": gsh, "toctou": bool(toctou)}
    ok, code = validar_payload(d)
    if not ok:
        raise ValueError("JSON_INCOHERENTE:" + code)
    return d


def emitir(resultados, gsh, toctou):
    if not ACTIVO or YA_EMITIDO[0]:
        return
    YA_EMITIDO[0] = True
    REAL.write(json.dumps(construir_payload(resultados, gsh, toctou), ensure_ascii=False) + "\n")
    REAL.flush()


def resumir_preflight(salida):
    """Proyección token-aware del preflight: conserva veredicto y subconjunto
    útil de impacto; omite sólo el inventario completo de nodos."""
    if not isinstance(salida, dict):
        raise ValueError("PREFLIGHT_RESUMEN_NO_DICT")
    campos = ("estado", "code", "detalle", "avisos", "spec_sha256", "latencia_ms",
              "agente_id", "docs", "reject_id", "alerta_evidencia")
    out = {k: salida[k] for k in campos if k in salida}
    imp = salida.get("impacto")
    if isinstance(imp, dict):
        utiles = ("tocados", "dependientes", "requeridos", "nodos_transitivos",
                  "nodos_transitivos_total", "no_visibles_requeridos",
                  "no_visibles_por_tipo", "contract_sync")
        out["impacto"] = {k: imp[k] for k in utiles if k in imp}
        out["impacto"]["nodos_del_grafo_total"] = len(imp.get("nodos_del_grafo", []))
    return out


def _fallo(tipo, valor, tb):
    if YA_EMITIDO[0]:
        return
    YA_EMITIDO[0] = True
    REAL.write(json.dumps({"veredicto": "ROJO", "n_conformes": 0, "n_total": 0, "rojos": [],
                           "error": "%s: %s" % (tipo.__name__, valor)}, ensure_ascii=False) + "\n")
    REAL.flush()


if ACTIVO:
    import atexit
    sys.stdout = sys.stderr
    sys.excepthook = _fallo
    atexit.register(lambda: _fallo(RuntimeError, 'el validador termino sin emitir payload', None))

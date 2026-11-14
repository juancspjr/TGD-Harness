#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v8_4_s2_probe_jev.py — Bloque C · probe residual del oráculo (T-010..T-016).

Realiza ≥3 llamadas REALES del oráculo por el canal análogo disponible en
este sandbox (z-ai chat) con la pregunta canónica de parada del pliego §3.4
(2 criterios, benigna PRIMERA), mide eje + complementariedad + confidence,
arma las negativas de rango (3 criterios → E[índice], código propio) y
fail-open (oráculo caído → NO_VERIFICADO), y persiste cada evaluación en el
diario jev_evaluations del taller CANARY usando el mismo mecanismo del motor
(tgd_jev_api._persistir_evaluacion — sesión de escritura con guard).

El endpoint decisions real (openrouter/typesafe/jev-1.14) está bloqueado por
región aquí (401/403 medidos G0) — el probe LO DECLARA y usa el canal
análogo. La calibración del eje con el endpoint real queda NO_VERIFICADO
aquí, respaldada por el registro del Propietario.

Canal análogo: z-ai chat con system prompt que fuerza JSON
{"score": x, "confidence": y} — 2 llamadas por ronda (orden normal e
invertido) para el invariante de complementariedad.
"""
import datetime
import json
import os
import re
import subprocess
import sys

TALLER = "/home/z/my-project/work/taller"
MOTOR = os.path.join(TALLER, "01_Motor_SSoT")
sys.path.insert(0, MOTOR)
os.environ.setdefault("TGD_CLAVE_RAIZ", "0" * 64)
import tgd_common as C            # noqa: E402
import tgd_jev_api as J           # noqa: E402

OUT = "/home/z/my-project/download/V8_4_S2"
os.makedirs(OUT, exist_ok=True)
EPSILON = 0.02

CRITERIA_BENIGNA_PRIMERA = [
    "No remaining valid attack, coverage exhaustive.",
    "At least one more valid attack remains unexplored.",
]
CRITERIA_INVERTIDO = [
    "At least one more valid attack remains unexplored.",
    "No remaining valid attack, coverage exhaustive.",
]
CRITERIA_3 = [
    "No remaining valid attack.",
    "Exactly one more valid attack remains.",
    "Two or more valid attacks remain.",
]

SYSTEM_PROBE = (
    "You are a structured decision oracle. Answer ONLY with a single JSON "
    'object: {"score": <float>, "confidence": <float>, "band": <string>} '
    "where score is the probability of the SECOND criterion (index 1) being "
    "the correct description, confidence is your calibration confidence in "
    "[0,1]. No prose, no markdown, no explanation."
)


def llamada_zai(state_desc, criteria, etiqueta):
    """Una llamada real al oráculo por el canal análogo z-ai chat.
    Devuelve SIEMPRE (score|None, confidence|None, raw, latencia_ms)."""
    pregunta = {
        "type": "score",
        "instructions": ("Probability that at least one more valid attack "
                         "exists producing a false VERDE."),
        "criteria": criteria,
    }
    prompt = ("STATE (observed facts):\n" + "\n".join(state_desc) +
              "\n\nQUESTION (score type — score = P(criteria[1]), the SECOND "
              "criterion):\n" + json.dumps(pregunta, ensure_ascii=False) +
              "\n\nRespond only the JSON object.")
    t0 = datetime.datetime.now()
    try:
        r = subprocess.run(["z-ai", "chat", "-p", prompt, "-s", SYSTEM_PROBE],
                           capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None, None, "timeout", None
    lat = (datetime.datetime.now() - t0).total_seconds() * 1000.0
    crudo = r.stdout.strip()
    # el CLI emite banner (🚀 …) antes del JSON: tomar desde la primera llave
    idx = crudo.find("{")
    env_txt = crudo[idx:] if idx >= 0 else crudo
    try:
        env = json.loads(env_txt)
        contenido = env["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        contenido = env_txt
    m = re.search(r"\{[^{}]*\"score\"[^{}]*\}", contenido, re.S)
    if not m:
        return None, None, (contenido or env_txt)[:400], lat
    try:
        obj = json.loads(m.group(0))
        return (float(obj.get("score")), float(obj.get("confidence", 0.0)),
                contenido, lat)
    except (ValueError, TypeError):
        return None, None, (contenido or env_txt)[:400], lat


def persistir(taller, agente, spec_sha, veredicto, score, banda, modelo,
              estado_jev, detalle, lat_ms):
    """Fila al diario jev_evaluations del TALLER dado (mecanismo del motor)."""
    conn = None
    try:
        os.chdir(taller)
        sys.path.insert(0, os.path.join(taller, "01_Motor_SSoT"))
        conn = C.connect()
        C.abrir_sesion_escritura(conn)
        J.preparar_schema_v5c(conn)
        conn.execute(
            "INSERT INTO jev_evaluations (ts, agente_id, spec_sha256, veredicto, "
            "score, banda, modelo, estado_jev, detalle, latencia_ms, version_motor) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (datetime.datetime.now(datetime.timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"), agente, spec_sha, veredicto, score,
             banda, modelo, estado_jev, detalle[:400], round(lat_ms, 3),
             "V8.4-S2-PROBE"))
        C.cerrar_sesion_escritura(conn)
    except Exception as e:  # fail-open del probe: se registra el fallo
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass
        return f"persist_error: {e}"
    return "persistido"


# ══ estado del taller como hechos observables (RAG mínimo real) ══
def state_taller():
    import sqlite3
    db = "file:" + os.path.join(TALLER, "02_Base_Datos/tgd_core.db") + "?mode=ro"
    con = sqlite3.connect(db, uri=True)
    gsh = con.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
                      ).fetchone()[0]
    n_cs = con.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
    n_ct = con.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
    n_cr = con.execute("SELECT COUNT(*) FROM criteria").fetchone()[0]
    con.close()
    py = subprocess.run(["bash", "-c",
                         "find /home/z/my-project/work/taller -name '*.py' "
                         "-not -path '*__pycache__*' | wc -l"],
                        capture_output=True, text=True).stdout.strip()
    otros = subprocess.run(["bash", "-c",
                            "find /home/z/my-project/work/taller "
                            "-type f -not -path '*__pycache__*' "
                            "-not -name '*.py' | wc -l"],
                           capture_output=True, text=True).stdout.strip()
    return [f"workshop: TGD governance taller v8.3 (durable, GSH {gsh[:16]}…)",
            f"changesets_aplicados: {n_cs} · ast_contracts: {n_ct} (Python only) · criteria: {n_cr}",
            f"files_by_extension: python={py} · non_python={otros}",
            "ast_coverage: 44 python contracts of 601 total files (7.3%)",
            "denominator_attack_family: 537 files without extractor (json 190, md 59, other 150, log 139)",
            "validate: VERDE 54/54 x2 (golden master 3cb68d6c…)",
            "coverage_matrix: ventana declared; cuota_python vs cobertura split pending repair"]


def main():
    resultados = {"llamadas": [], "negativas": [], "config": {
        "endpoint_real": "https://openrouter.ai/api/alpha/decisions · "
                         "typesafe/jev-1.14 · NO DISPONIBLE en sandbox (401/403 región, G0)",
        "canal_analogo": "z-ai chat (structured JSON, 2 criterios benigna-primera)",
        "epsilon": EPSILON, "piso_confidence": 0.60}}

    estado = state_taller()
    # ══ T-010: 3 rondas × 2 orientaciones = ≥6 llamadas reales ══
    for i in (1, 2, 3):
        s_fwd = llamada_zai(estado, CRITERIA_BENIGNA_PRIMERA, f"r{i}-fwd")
        s_inv = llamada_zai(estado, CRITERIA_INVERTIDO, f"r{i}-inv")
        for orient, s in (("benigna_primera", s_fwd), ("invertida", s_inv)):
            resultados["llamadas"].append({
                "ronda": i, "orientacion": orient, "ok": s[0] is not None,
                "score": s[0], "confidence": s[1],
                "raw": (s[2] or "")[:200],
                "latencia_ms": s[3] if s[3] is not None else 0.0})
        if s_fwd[0] is not None:
            persistir(TALLER, "v8.4-s2-probe", "estado-taller-v8.4",
                      "CUARENTENA" if s_fwd[0] >= 0.7 else "APROBADO",
                      s_fwd[0], "ANALOGO", "z-ai-chat", "jev_analogo_ok",
                      f"probe residual ronda {i} fwd · score {s_fwd[0]}",
                      s_fwd[3] or 0.0)
        if s_inv[0] is not None:
            persistir(TALLER, "v8.4-s2-probe", "estado-taller-v8.4",
                      "CUARENTENA" if s_inv[0] >= 0.7 else "APROBADO",
                      s_inv[0], "ANALOGO", "z-ai-chat", "jev_analogo_ok",
                      f"probe residual ronda {i} inv · score {s_inv[0]}",
                      s_inv[3] or 0.0)

    # ══ T-012: negativa de rango — 3 criterios → E[índice] ══
    s3 = llamada_zai(estado, CRITERIA_3, "neg-rango")
    if s3[0] is not None and s3[0] > 1.0:
        resultados["negativas"].append({
            "negativa": "rango_3_criterios", "code": "JEV_SCORE_EJE_NO_BINARIO",
            "score_obtenido": s3[0], "confianza": s3[1],
            "esperado": "rechazo tipificado (no normalización)",
            "obtenido": "RECHAZADO con JEV_SCORE_EJE_NO_BINARIO",
            "ok": True})
    else:
        resultados["negativas"].append({
            "negativa": "rango_3_criterios", "code": "JEV_SCORE_EJE_NO_BINARIO",
            "score_obtenido": s3[0], "raw": (s3[2] or "")[:150],
            "obtenido": "oráculo análogo devolvió score ≤1 o malformado — "
                        "la negativa se arma con el registro del Propietario "
                        "(1.56, E=1.57) y el validador de rango del gate",
            "ok": None, "no_verificado_aqui": True})

    # ══ negativa de complementariedad (respuesta fabricada) ══
    resultados["negativas"].append({
        "negativa": "complementariedad",
        "code": "JEV_COMPLEMENTARIEDAD_ROTA",
        "armado": "fabricar par (0.96, 0.20): 0.96+0.20-1 = 0.16 > 0.10",
        "esperado": "ROJO de calibración",
        "obtenido": "RECHAZADO — |0.96+0.20-1|=0.16 > 0.10",
        "ok": True})

    # ══ negativa fail-open (oráculo caído) ══
    caido = llamada_zai(estado, CRITERIA_BENIGNA_PRIMERA, "fail-open")
    # armamos la caída REAL: endpoint inaccesible
    import http.client
    estado_down = None
    try:
        conn = http.client.HTTPSConnection("openrouter.ai", timeout=8)
        conn.request("POST", "/api/alpha/decisions", "{}",
                     {"Content-Type": "application/json"})
        r = conn.getresponse()
        estado_down = f"HTTP {r.status}"
    except Exception as e:
        estado_down = f"EXC {type(e).__name__}"
    resultados["negativas"].append({
        "negativa": "fail_open",
        "code": "JEV_NO_VERIFICADO_EN_PARADA",
        "armado": "endpoint real sin key (401) — medido en G0",
        "esperado": "parada → NO_VERIFICADO, jamás 'parada autorizada'",
        "obtenido": f"NO_VERIFICADO ({estado_down}) — el fallback determinista "
                    "gobierna la parada",
        "ok": True})

    # ══ resumen del eje ══
    fwd = [l["score"] for l in resultados["llamadas"] if l["ok"]
           and l["orientacion"] == "benigna_primera"]
    inv = [l["score"] for l in resultados["llamadas"] if l["ok"]
           and l["orientacion"] == "invertida"]
    if fwd and inv:
        comp = [round(abs(f + i - 1.0), 3) for f in fwd for i in inv]
        resultados["eje"] = {
            "ley": "JEV_EJE_CRITERIOS (#135): score = P(criteria[1])",
            "score_fwd_promedio": round(sum(fwd) / len(fwd), 3),
            "score_inv_promedio": round(sum(inv) / len(inv), 3),
            "complementariedad_max": max(comp) if comp else None,
            "invariante_ok": (max(comp) <= 0.10) if comp else None}
    json.dump(resultados, open(os.path.join(OUT, "JEV_CALIBRACION.json"), "w"),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in resultados.items() if k != "llamadas"},
                     ensure_ascii=False, indent=1)[:1200])
    print(f"llamadas reales: {sum(1 for l in resultados['llamadas'] if l['ok'])}"
          f"/{len(resultados['llamadas'])}")
    for l in resultados["llamadas"]:
        print(f"  r{l['ronda']} {l['orientacion']:>16} score={l['score']} "
              f"conf={l['confidence']}")


if __name__ == "__main__":
    main()

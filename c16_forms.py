# -*- coding: utf-8 -*-
"""C1.6 · formas sustantivas propuestas para los 212 criterios (propuesta, no re-derivacion)."""
import json, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
d = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
crits = []
for a in d["adrs_pdrs"]:
    for x in a["criterios"]:
        crits.append({"code": x["code"], "decision_id": a["id"], "criterion": None, "cotejo": x["cotejo"]})
# recuperar criterion de la BD
import sqlite3
c = sqlite3.connect(f"file:{(R/'taller'/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
cri = {r[0]: r[1] for r in c.execute("SELECT code, criterion FROM criteria")}
c.close()
for x in crits:
    x["criterion"] = cri.get(x["code"], "")

def forma(x):
    t = ((x["cotejo"] or "") + " " + (x["criterion"] or "")).upper()
    cot = (x["cotejo"] or "").upper()
    if any(k in t for k in ("SHA256", "HASH", "GLOB", "FIRMA", "HMAC", "AST_SHA")):
        return "igualdad_hash", "mutar 1 byte del artefacto anclado → sha256(disco) != ancla → ROJO"
    if "BIYEC" in t or ("VISTA" in t and ("16" in t or "REGENER" in t)) or "CONJUNTO" in t:
        return "biyeccion", "corromper/borrar 1 vista → H01 ROJO (CE2/CE3)"
    if any(k in t for k in ("CONTRATO", "CONEXION", "ARISTA", "DEPENDENC", "DECLARAD", "ANTI-JOIN", "README")):
        return "contencion", "quitar 1 arista/conexion declarada → anti-join > 0 → ROJO"
    if any(k in t for k in ("SCHEMA", "PRAGMA", "DDL", "JSON", "TIPO", "CAMPO", "CHECK(", "VALIDAR_JSON")):
        return "validez_estructural", "insertar fila/JSON con campo fuera de contrato → ROJO"
    if any(k in t for k in ("EXIST", "ARCHIVO", "MANUAL", "DELIVER", "FICHERO", "GLOB", "VISTA")):
        return "existencia_de_lo_declarado", "borrar el artefacto declarado → glob 0 → ROJO"
    if any(k in t for k in ("CORRER", "COMANDO", "EXIT", "VALIDADOR", "RUNNER", "--", "TGD_")):
        return "ejecutabilidad", "correr el comando sobre el estado violado → exit != 0 → ROJO"
    if "SELECT" in cot:
        return "existencia_de_lo_declarado", "vaciar/duplicar la tabla del conteo → el umbral deja de cumplirse → ROJO"
    return "ninguna", "prosa irreducible: no hay estado medible que la haga fallar sin reformular el criterio"

filas = []
for x in crits:
    f, ce = forma(x)
    filas.append({**x, "forma_propuesta": f, "contraejemplo_propuesto": ce,
                  "confianza": "alta" if f != "ninguna" and x["cotejo"] else ("baja" if f == "ninguna" else "media")})

from collections import Counter
print("total:", len(filas))
print("por forma:", Counter(f["forma_propuesta"] for f in filas))
print("por confianza:", Counter(f["confianza"] for f in filas))
# muestra de los V2
for f in filas:
    if f["code"].endswith("-V2"):
        print("V2:", f["code"], "->", f["forma_propuesta"], "|", f["contraejemplo_propuesto"])
(E / "C1_6_FORMAS.json").write_text(json.dumps({"total": len(filas), "por_forma": dict(Counter(f["forma_propuesta"] for f in filas)), "criterios": filas}, ensure_ascii=False, indent=1), encoding="utf-8")
print("C1_6_FORMAS.json:", (E / "C1_6_FORMAS.json").stat().st_size)

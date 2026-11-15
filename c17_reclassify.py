# -*- coding: utf-8 -*-
"""C1.7 · reclasificación por grupos A-E con contraejemplos específicos (read-only)."""
import json, re, hashlib
from collections import Counter
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
d = json.loads((E / "C1_6_FORMAS.json").read_text(encoding="utf-8"))
crits = d["criterios"]

CE = {
 "CRIT-064-1-V2": ("CE2_CRIT-064-1-V2.txt", "vista corrupta en disco: el cotejo actual PASA (0) y H01 falla (VIEW_EDITED_BY_HAND); la forma sustantiva es biyeccion 16=16=16"),
 "CRIT-064-2-V2": ("CE3_CRIT-064-2-V2.txt", "MMD borrado en disco: el cotejo actual PASA (0) y H01 falla; la forma sustantiva es existencia de los 6 MMD"),
 "CRIT-065-1-V2": ("CE1_CRIT-065-1-V2.txt", "JEV roto (6 analogo_ok + 3 http_error + 4 sin_configurar, 0 real; endpoint 401/403): el cotejo actual PASA (0); la forma sustantiva es ejecutabilidad del endpoint"),
 "CRIT-066-1-V2": ("CE4_CRIT-066-1-V2.txt", "hash 'x' (no ast_sha256): el cotejo actual PASA (0); la forma sustantiva es igualdad_hash ast_sha256"),
 "CRIT-067-1-V2": ("CE5_CRIT-067-1-V2.txt", "3 zips historicos y 0 de los 5 manuales: el cotejo actual PASA (0); la forma sustantiva es existencia de los 5 manuales"),
}
B = {
 "SIGNATURE_INVALID": "Ed25519 NO implementado — DEUDA-H15; ADR-014 §5f / ADR-022",
 "ROOT_MISMATCH": "Merkle RFC 6962 NO implementado — DEUDA-H15; ADR-002",
 "ANCHOR_STALE": "RFC 3161 NO implementado — DEUDA-H15; ADR-002/ADR-022",
 "CACHE_KEY_AMBIGUOUS": "cache C1-C3 del modelo, no implementada — ADR-014 §5f",
 "CACHE_STALE": "cache C1-C3 del modelo, no implementada — ADR-014 §5f",
 "GATE_DOUBLE_MISMATCH": "doble del gate es diseno (PDR-009), no implementado en vivo",
}
C = {
 "GRAPH_CYCLE": ("REFUERZA", "AGREGAR la arista que cierra el ciclo → GRAPH_CYCLE ROJO (quitar aristas elimina ciclos, no los crea)"),
 "CRIT-066-1": ("REFUERZA", "cambiar SOLO un comentario → ast_sha256 INVARIANTE (VERDE); cambiar codigo → drift (ROJO). Mutar un byte cambia el AST y no prueba la invariancia"),
}
MARK = re.compile(r"ROJO|ABORTA|ABORT|NEGATIVA|CAZADA|P2\d\.\d|AT-\d|BATER[IÍ]A|DETECTA|FALLA|RECHAZA", re.I)
BAT = re.compile(r"P2\d\.\d|AT-\d|BATER[IÍ]A", re.I)

def segmento(txt, m):
    ini = max(0, m.start() - 90); fin = min(len(txt), m.start() + 130)
    s = txt[ini:fin].replace("\n", " ").strip()
    return ("…" if ini > 0 else "") + s + ("…" if fin < len(txt) else "")

filas = []
for x in crits:
    code = x["code"]
    base = {"code": code, "decision_id": x["decision_id"], "cotejo": x["cotejo"], "criterion": x["criterion"],
            "forma_propuesta": x["forma_propuesta"]}
    if code in CE:
        f, txt = CE[code]
        p = E / "C1_5_CONTRAEJEMPLOS" / f
        base.update({"grupo": "D", "contraejemplo_texto": txt,
                     "contraejemplo_estado": "EJECUTADO", "contraejemplo_fuente": "derivado",
                     "confianza": "alta", "evidencia": hashlib.sha256(p.read_bytes()).hexdigest(),
                     "medicion_actual": "el cotejo vigente PASA con la violacion (CE)"})
    elif code in B:
        base.update({"grupo": "B", "contraejemplo_texto": B[code],
                     "contraejemplo_estado": "INVERIFICABLE_HOY", "contraejemplo_fuente": "derivado",
                     "confianza": "baja", "evidencia": None, "deuda": B[code]})
    elif code in C:
        direccion, txt = C[code]
        base.update({"grupo": "C", "contraejemplo_texto": txt,
                     "contraejemplo_estado": "PROPUESTO_ESPECIFICO", "contraejemplo_fuente": "derivado",
                     "confianza": "media", "evidencia": None, "direccion_ataque": direccion})
    else:
        m = MARK.search(x["cotejo"] or "")
        if m:
            base.update({"grupo": "A", "contraejemplo_texto": segmento(x["cotejo"] or "", m),
                         "contraejemplo_estado": "PROPUESTO_ESPECIFICO",
                         "contraejemplo_fuente": "bateria_citada" if BAT.search(x["cotejo"] or "") else "cotejo_literal",
                         "confianza": "media", "evidencia": None})
        else:
            base.update({"grupo": "E", "contraejemplo_texto": "PLANTILLA_NO_EJECUTADA",
                         "contraejemplo_estado": "PLANTILLA_NO_EJECUTADA",
                         "contraejemplo_fuente": "plantilla", "confianza": "baja", "evidencia": None})
    filas.append(base)

resumen = {
 "total": len(filas),
 "por_grupo": dict(Counter(f["grupo"] for f in filas)),
 "por_estado": dict(Counter(f["contraejemplo_estado"] for f in filas)),
 "por_fuente": dict(Counter(f["contraejemplo_fuente"] for f in filas)),
 "por_confianza": dict(Counter(f["confianza"] for f in filas)),
 "ejecutados": [f["code"] for f in filas if f["contraejemplo_estado"] == "EJECUTADO"],
 "grupo_A": [f["code"] for f in filas if f["grupo"] == "A"],
 "grupo_B": [f["code"] for f in filas if f["grupo"] == "B"],
 "grupo_C": [f["code"] for f in filas if f["grupo"] == "C"],
 "grupo_D": [f["code"] for f in filas if f["grupo"] == "D"],
 "grupo_E_n": sum(1 for f in filas if f["grupo"] == "E"),
 "reconciliacion_24_14": "PLAN_VIGENTE decia existencia 24 / ejecutabilidad 14; C1_6_FORMAS (tras fix 065-1-V2) dice 23/15. Canonico: 23/15 (el criterio 065 paso de existencia a ejecutabilidad). Se corrige el plan.",
}
(E / "C1_7_FORMAS.json").write_text(json.dumps({"resumen": resumen, "criterios": filas}, ensure_ascii=False, indent=1), encoding="utf-8")
(E / "C1_7_RESUMEN.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
print("por_grupo:", resumen["por_grupo"])
print("por_estado:", resumen["por_estado"])
print("por_fuente:", resumen["por_fuente"])
print("por_confianza:", resumen["por_confianza"])
print("ejecutados:", len(resumen["ejecutados"]))

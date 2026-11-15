# -*- coding: utf-8 -*-
"""C0.5 · completa los listados bloqueantes de C0 (read-only)."""
import json, hashlib, re, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
DB = T / "02_Base_Datos" / "tgd_core.db"
d = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))

c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row

# 1 · los 6 criterios fallables
fallables = []
for a in d["adrs_pdrs"]:
    for x in a["criterios"]:
        if x.get("puede_fallar"):
            cot = x["cotejo"]
            umbral = re.search(r"(>=|<=|<>|!=|BETWEEN|IS NULL|TRIM\([^)]*\)\s*=\s*'')", cot, re.I)
            val = None; err = None
            try:
                val = c.execute(cot).fetchone()[0]
            except Exception as e:
                err = f"{type(e).__name__}: {e}"
            fallables.append({"code": x["code"], "decision_id": a["id"],
                              "cotejo": cot, "umbral": umbral.group(0) if umbral else None,
                              "valor_actual": val, "error": err,
                              "hash_salida": hashlib.sha256(f"{x['code']}|{val}|{err}".encode()).hexdigest()})
print("crit fallables:", len(fallables))
for f in fallables: print(" ", f["code"], f["decision_id"], "|", f["umbral"], "| val:", f["valor_actual"], f["error"] or "")

# 2 · los 20 checks con denominador
con_den = []
for ch in d["checks_gate"]:
    if ch["denominador_declarado"]:
        con_den.append({"cid": ch["cid"], "modulo": ch["modulo"], "funcion": ch["funcion"],
                        "denominador_texto": ch["denominador_texto"], "detalle": ch["detalle"],
                        "veredicto_sandbox": ch["veredicto_sandbox"],
                        "hash_salida": hashlib.sha256((ch["detalle"] or "").encode()).hexdigest()})
print("checks con denominador:", len(con_den))
for x in con_den: print(" ", x["cid"], "|", x["denominador_texto"], "|", x["detalle"][:90])

# 3 · patrones por pattern_type
pat = [dict(r) for r in c.execute(
    "SELECT pattern_type, COUNT(*) n, SUM(CASE WHEN operation_type IS NULL THEN 1 ELSE 0 END) nulls "
    "FROM system_patterns GROUP BY pattern_type ORDER BY pattern_type")]
print("patterns:", pat)

# 4 · add_argument: sistema vs arbol
sys_flags = [e["ruta"] for e in d["elementos"] if e["en_sistema"] and e.get("flags")]
all_flags = [e["ruta"] for e in d["elementos"] if e.get("flags")]
print("flags sistema:", len(sys_flags), "| flags arbol:", len(all_flags))

# 5 · metodo de citacion: ya declarado en el inventario; lo hacemos explicito
metodo = ("checks_que_lo_citan = para cada uno de los 54 checks, se busca el stem del modulo "
          "(nombre sin .py) DENTRO del segmento de codigo de la funcion implementadora del check "
          "(ast.get_source_segment), incluyendo docstring/comentarios. NO es una dependencia semantica "
          "ni una fila de criteria: es una cita textual en el codigo del check. La medida alternativa "
          "(refs_bd) cuenta el stem en criteria.cotejo + audit_findings.comando + tasks.evidencia + debts.motivo.")
sin_check = sum(1 for e in d["elementos"] if e["en_sistema"] and not e["checks_que_lo_citan"])

# 6 · ventana temporal
diag = E / "DIAG_CIERRE.json"
out = {
  "fase": "C0.5 · complemento de listados bloqueantes",
  "gsh": d["meta"]["gsh"],
  "criterios_fallables": fallables,
  "checks_con_denominador": con_den,
  "patrones_por_pattern_type": pat,
  "add_argument": {
    "sistema_73": len(sys_flags), "arbol_133": len(all_flags),
    "reconciliacion": f"F0 midio 68 sobre el arbol (133): {len(all_flags)} hoy; el inventario C0 conto {len(sys_flags)} sobre los 73 del sistema. Ambos correctos con su denominador.",
    "diferencia": sorted(set(all_flags) - set(sys_flags)),
  },
  "citacion": {"metodo": metodo, "sin_check_que_lo_cite": f"{sin_check}/73"},
  "ventana_denominador": {
    "c0": {"archivos": d["alcance"]["denominador"]["archivos_totales"], "generado_utc": d["meta"]["generado_utc"]},
    "f0": {"archivos": 609, "cuando": "F0, 2026-11-14 (~10:48)"},
    "diag_cierre": {"archivos": 605, "archivo_mtime": diag.stat().st_mtime if diag.is_file() else None,
                    "nota": "snapshot anterior a F0"},
    "delta_explicado": "+16 .pyc (4->20, artefactos de ejecucion) + 1 log anclado (BATTERY_V86_LOTE.log) = +17; resto de extensiones sin cambio",
  },
  "hash_inventario_c0": hashlib.sha256((E / "C0_ELEMENTOS.json").read_bytes()).hexdigest(),
}
p = E / "C0_5_COMPLEMENTO.json"
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("C0_5_COMPLEMENTO.json:", p.stat().st_size, "bytes | sha:", hashlib.sha256(p.read_bytes()).hexdigest()[:16])
c.close()

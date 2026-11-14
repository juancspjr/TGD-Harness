# -*- coding: utf-8 -*-
"""F0 — medición read-only del core (mode=ro) + lectura de manifest/archivos.
Reescribe (idempotente) F0_01, F0_04, F0_05, F0_06 en estado\\. NO escribe taller. NO lee llaves.
"""
import sqlite3, json, re, hashlib
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
DB = TALLER / "02_Base_Datos" / "tgd_core.db"
ESTADO = ROOT / "estado"; ESTADO.mkdir(exist_ok=True)

c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
def q(sql, args=()): return [dict(r) for r in c.execute(sql, args)]

meta = {r["key"]: r["value"] for r in q("SELECT key,value FROM ssot_meta")}
gsh = meta.get("GLOBAL_STATE_HASH")
triggers = [r["name"] for r in q("SELECT name FROM sqlite_master WHERE type='trigger'")]

# ── F0-01 ───────────────────────────────────────────────────────
f0_01 = {
  "corrida": "primera",
  "gsh": gsh,
  "db_sha256_baseline": "fa4fee357bfdc13d98e1d910d47fa482f9bc871d0a36fff39033d229a70d9d7b",
  "db_bytes_baseline": 15351808,
  "defect_log_baseline": q("SELECT COUNT(*) n FROM defect_log")[0]["n"],
  "eslabones": {"total": q("SELECT COUNT(*) n FROM changesets")[0]["n"],
      "aplicados": q("SELECT COUNT(*) n FROM changesets WHERE estado='aplicado'")[0]["n"],
      "abortados": q("SELECT COUNT(*) n FROM changesets WHERE estado='abortado'")[0]["n"]},
  "contratos": q("SELECT COUNT(*) n FROM contracts")[0]["n"],
  "criterios": q("SELECT COUNT(*) n FROM criteria")[0]["n"],
  "decisiones": q("SELECT estado, COUNT(*) n FROM decisions GROUP BY estado"),
  "patrones_activos": q("SELECT COUNT(*) n FROM system_patterns WHERE estado='active'")[0]["n"],
  "tareas": q("SELECT estado, COUNT(*) n FROM tasks GROUP BY estado"),
  "deudas": q("SELECT estado, COUNT(*) n FROM debts GROUP BY estado"),
  "disparadores": {"total_sqlite": len(triggers), "guard": sum(1 for t in triggers if t.startswith("trg_guard_")),
      "broker": sum(1 for t in triggers if t.startswith("trg_broker_")),
      "jev": sum(1 for t in triggers if t.startswith("trg_jev_")),
      "otros": [t for t in triggers if not t.startswith(("trg_guard_","trg_broker_","trg_jev_"))]},
  "ultimos_12_changesets": q("SELECT id, estado, motivo FROM changesets ORDER BY id DESC LIMIT 12"),
  "validate": {
      "ejecutado_en": "sandbox/f0_probe (copia byte-a-byte; DB identica fa4fee35)",
      "no_ejecutado_sobre_taller_porque": "validate ESCRIBE 54 filas a defect_log (registrar_defecto por check) + UPDATE TX_OWNER; escritura inferida, no ejecutada sobre taller",
      "veredicto": "ROJO 53/54 · 1 defecto bloqueante",
      "exit_code": 1,
      "rojo": "NEW-02 EVIDENCIA_ANCLA_ROTA: la evidencia estable (FIX_REPORTs, changespecs, logs historicos) != firmada — la historia de remediacion se reescribio tras la publicacion (vector NEW-A) sin re-firmar"},
}
(ESTADO/"F0_01_ESTADO.json").write_text(json.dumps(f0_01, ensure_ascii=False, indent=1), encoding="utf-8")

# ── F0-04 ───────────────────────────────────────────────────────
crit = q("SELECT code, decision_id, cotejo FROM criteria")
def flags(s):
    u = (s or "").upper()
    return {"select": "SELECT" in u, "count": "COUNT" in u,
            "comp_char": bool(re.search(r"[<>=]", u)),
            "like_pct": "LIKE '%'" in u or "LIKE \"%\"" in u}
clas = [{"code": x["code"], "decision_id": x["decision_id"], "cotejo": x["cotejo"], **flags(x["cotejo"])} for x in crit]

ejecutables, no_ejecutables = [], []
for x in clas:
    s = (x["cotejo"] or "").strip()
    if "SELECT" not in s.upper():
        continue
    try:
        c.execute(s); ejecutables.append(x["code"])
    except Exception as e:
        no_ejecutables.append({"code": x["code"], "error": f"{type(e).__name__}: {e}"[:160]})

# clasificación curada de vacuos (leída del cotejo real, no inferida a ciegas)
vacuos = {
  "LIKE_pct_sin_sentido": [{"code":"CRIT-066-1","cotejo":"SELECT COUNT(*) FROM contracts WHERE hash_codigo LIKE '%'"}],
  "COUNT_sin_umbral_ejecutable": [
     {"code":"CRIT-064-1","cotejo":"SELECT COUNT(*) FROM views WHERE ruta LIKE 'vistas/%' OR ruta LIKE '../03_%'"},
     {"code":"CRIT-064-2","cotejo":"SELECT COUNT(*) FROM graph_derivations"},
     {"code":"CRIT-065-1","cotejo":"SELECT COUNT(*) FROM jev_evaluations"},
     {"code":"CRIT-066-2","cotejo":"SELECT COUNT(*) FROM criteria WHERE decision_id='ADR-066'"},
     {"code":"CRIT-067-1","cotejo":"SELECT COUNT(*) FROM deliverables"}],
  "prosa_o_hibrido_no_ejecutable": [
     {"code":"USO_RETROACTIVO_CONVERGENTE","cotejo":"prosa: P24.6 compara outcome.n_usus contra COUNT(*)... NEW-06 coteja..."},
     {"code":"F16-NO-FARM","cotejo":"prosa: agrupar... contar incrementos... esperado 0"},
     {"code":"CRIT-068-1","cotejo":"prosa: SELECT de claves con LIKE '%\\%' ... + revision de upserts"},
     {"code":"CRIT-068-2","cotejo":"hibrido: prueba cruzada ... -> SELECT COUNT(*) contracts = 43 en ambos"},
     {"code":"CRIT-070-1","cotejo":"prosa: correr la vista y comparar cada numero contra SELECT directo"},
     {"code":"CRIT-083-1","cotejo":"hibrido: sql:SELECT COUNT(*) ... = 0 y glob ..."},
     {"code":"CRIT-083-2","cotejo":"hibrido: sql:SELECT COUNT(*) ... = 0 y la negativa demostrada..."},
     {"code":"CRIT-083-5","cotejo":"prosa: re-derivacion SELECT: fases por regex ... negativa: regex sin puntos"},
     {"code":"DIARY_FROM_READONLY_PASS","cotejo":"prosa: dos corridas de tgd_validate.py -> SELECT COUNT(*) ... = 0"},
     {"code":"F21-IMPACTO","cotejo":"prosa: en copia desechable (a) mutar ... (b) la misma spec con impacto"}],
  "referencia_tabla_inexistente": [
     {"code":"C-MULTIMEDIA_USB-MOD-10","cotejo":"SELECT COUNT(*) AS total FROM modulos WHERE modulo LIKE 'MM-%' HAVING COUNT(*) <> 10"},
     {"code":"C-MULTIMEDIA_USB-MOD-ACT","cotejo":"SELECT modulo, estado FROM modulos WHERE estado != 'activo'"},
     {"code":"C-MULTIMEDIA_USB-MOD-CICLO","cotejo":"SELECT modulo FROM modulos WHERE modulo LIKE 'MM-%' AND CAST(substr(modulo,4,2) AS INTEGER) NOT BETWEEN 1 AND 10"}],
}

ag = (TALLER/"AGENTS.md").read_text(encoding="utf-8")
m = re.search(re.escape("<!-- BLOQUE_INVARIANTE_BEGIN") + r"(.*?)" + re.escape("BLOQUE_INVARIANTE_END -->"), ag, re.S)
bloque = m.group(0) if m else None
sha_bloque = hashlib.sha256(bloque.encode("utf-8")).hexdigest() if bloque else None
ancla_bd = meta.get("AGENTS_NUCLEO_ANCLA")

leyes_recientes = q("SELECT id, domain, title, estado, fecha FROM decisions ORDER BY fecha DESC LIMIT 12")
leyes = []
for d in leyes_recientes:
    cs = q("SELECT code FROM criteria WHERE decision_id=?", (d["id"],))
    ley = dict(d); ley["n_criterios"] = len(cs); ley["criterios"] = [x["code"] for x in cs]
    leyes.append(ley)

f0_04 = {
  "criterios_total": len(clas),
  "contienen_select": sum(1 for x in clas if x["select"]),
  "contienen_count": sum(1 for x in clas if x["count"]),
  "con_caracter_comparador": sum(1 for x in clas if x["comp_char"]),
  "con_like_pct": sum(1 for x in clas if x["like_pct"]),
  "sql_ejecutable": {"contienen_select": len(ejecutables)+len(no_ejecutables),
                     "ejecutables_ok": ejecutables, "no_ejecutables": no_ejecutables},
  "nota": "contiene SELECT (17) != SQL ejecutable (6): los 6 ejecutables son COUNT(*) SIN umbral (vacuos); 11 contienen SELECT solo en prosa/hibrido; 3 referencian tabla inexistente 'modulos'.",
  "vacuos": vacuos,
  "ancla": {"sha_bloque_invariante_con_marcadores": sha_bloque,
            "AGENTS_NUCLEO_ANCLA_bd": ancla_bd, "coincide": sha_bloque == ancla_bd},
  "leyes_recientes": leyes,
}
(ESTADO/"F0_04_LEY.json").write_text(json.dumps(f0_04, ensure_ascii=False, indent=1), encoding="utf-8")

# ── F0-05 ───────────────────────────────────────────────────────
man = json.loads((TALLER/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
anclajes = man.get("anclajes", {})
tj = json.loads((TALLER/"06_Herramientas_Auditor"/"trigger_journal.json").read_text(encoding="utf-8"))
tj_ids = [e.get("changeset_id") for e in tj.get("entradas", [])]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
agents_copias = [p for p in TALLER.rglob("AGENTS.md")]
domain_copias = [p for p in TALLER.rglob("tgd_domain_runner.py")]

KEYCOLS = {"contracts": ["ruta_archivo","version","hash_codigo"],
           "views": ["id","ruta","sha256"], "dependencies": ["origen","destino","tipo_arista"]}
def sep_nativo(tabla):
    hits = {}
    for col in KEYCOLS[tabla]:
        n = q(f"SELECT COUNT(*) n FROM {tabla} WHERE {col} LIKE '%\\%' OR {col} LIKE '%~%' OR {col} LIKE '%|%' OR {col} LIKE '%;%' OR {col} LIKE '%·%' OR {col} LIKE '%€%' OR {col} LIKE '%¶%'")
        if n and n[0]["n"] > 0: hits[col] = n[0]["n"]
    return hits

f0_05 = {
  "manifest_top_keys": list(man.keys()),
  "manifest_anclajes_keys": list(anclajes.keys()),
  "manifest_generated_at": man.get("generated_at"),
  "manifest_ultimo_veredicto": man.get("ultimo_veredicto_por_hallazgo"),
  "disparadores_desglose": f0_01["disparadores"],
  "trigger_journal": {"dictamen": tj.get("dictamen"),
      "n_entradas": len(tj_ids), "changeset_ids": tj_ids,
      "max_evaluado": max(tj_ids) if tj_ids else None,
      "eslabon_actual": f0_01["eslabones"]["total"],
      "brecha": (f0_01["eslabones"]["total"] - max(tj_ids)) if tj_ids else None},
  "duplicados": {
      "AGENTS_md": [{"ruta": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in agents_copias],
      "tgd_domain_runner": [{"ruta": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in domain_copias]},
  "sep_nativo": {t: sep_nativo(t) for t in ("contracts","views","dependencies")},
  "evidencia_ancla_claves": list(anclajes.get("evidencia", {}).keys())[:60] if isinstance(anclajes.get("evidencia"), dict) else None,
}
(ESTADO/"F0_05_INTEGRIDAD.json").write_text(json.dumps(f0_05, ensure_ascii=False, indent=1), encoding="utf-8")

# ── F0-06 ───────────────────────────────────────────────────────
cv = json.loads((TALLER/"CANDIDATOS_V_NEXT.json").read_text(encoding="utf-8"))
candidatos = cv.get("candidatos", [])
pendientes = q("SELECT id, fase, objetivo, prioridad, estado, changeset_id, criterio_completitud FROM tasks WHERE estado='pendiente' ORDER BY prioridad, id")
der_m = re.search(re.escape("<!-- BLOQUE_DERIVADO_BEGIN") + r"(.*?)" + re.escape("BLOQUE_DERIVADO_END -->"), ag, re.S)
der_txt = der_m.group(0) if der_m else ""

f0_06 = {
  "deudas_por_estado": f0_01["deudas"],
  "n_tareas_pendientes": len(pendientes),
  "tareas_pendientes": pendientes,
  "CANDIDATOS_V_NEXT": {"fase_origen": cv.get("fase_origen"), "n_candidatos": len(candidatos),
      "candidatos": [{"hallazgo": x.get("hallazgo"), "prioridad": x.get("prioridad"),
                      "hipotesis": x.get("hipotesis")} for x in candidatos]},
  "contraste_tarjeta": {
      "tarjeta_dice_tareas_vivas_0": "Tareas vivas**: 0" in der_txt,
      "bd_tareas_pendientes": len(pendientes),
      "tarjeta_dice_disparadores_109": "Disparadores**: 109" in der_txt,
      "bd_disparadores_totales": len(triggers),
      "tarjeta_cobertura": [l.strip() for l in der_txt.splitlines() if "Cobertura" in l],
      "tarjeta_eslabones": [l.strip() for l in der_txt.splitlines() if "Eslabones" in l],
  },
}
(ESTADO/"F0_06_BRECHAS.json").write_text(json.dumps(f0_06, ensure_ascii=False, indent=1), encoding="utf-8")

print("F0_01/04/05/06 escritos OK")
print("GSH:", gsh, "| eslabones:", f0_01["eslabones"])
print("criterios: total", len(clas), "| SELECT", len(ejecutables)+len(no_ejecutables), "| ejecutables", len(ejecutables), "| no_ejecutables", len(no_ejecutables))
print("ejecutables:", ejecutables)
print("ancla coincide:", sha_bloque == ancla_bd)
print("journal brecha:", f0_05["trigger_journal"]["brecha"], "| max_evaluado:", f0_05["trigger_journal"]["max_evaluado"])
print("sep_nativo:", f0_05["sep_nativo"])
print("candidatos n:", len(candidatos))
print("tareas_pendientes:", len(pendientes))
c.close()

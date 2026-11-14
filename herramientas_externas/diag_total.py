import sqlite3, json, os, hashlib, platform, sys
from pathlib import Path

RAIZ = Path.cwd()
if not (RAIZ / "02_Base_Datos" / "tgd_core.db").exists():
    print("NO_VERIFICADO: ejecuta desde C:\\Users\\juancarlos\\TGD\\taller"); sys.exit(2)

SAL = RAIZ.parent / "estado"; SAL.mkdir(exist_ok=True)
R = {"so": platform.system(), "python": platform.python_version(), "raiz": str(RAIZ)}
c = sqlite3.connect(f"file:{RAIZ/'02_Base_Datos'/'tgd_core.db'}?mode=ro", uri=True)
q = lambda s, *a: c.execute(s, a).fetchall()
uno = lambda s, *a: (q(s, *a) or [(None,)])[0][0]

R["estado"] = {
    "gsh": uno("SELECT value FROM ssot_meta WHERE key=?", "GLOBAL_STATE_HASH"),
    "eslabones": uno("SELECT COUNT(*) FROM changesets"),
    "aplicados": uno("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"),
    "contratos": uno("SELECT COUNT(*) FROM contracts"),
    "criterios": uno("SELECT COUNT(*) FROM criteria"),
    "decisiones": uno("SELECT COUNT(*) FROM decisions"),
    "patrones": uno("SELECT COUNT(*) FROM system_patterns WHERE estado='active'"),
    "tareas": uno("SELECT COUNT(*) FROM tasks"),
    "disparadores": uno("SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"),
}
R["ultimos"] = [list(r) for r in q("SELECT id,estado,substr(motivo,1,75) FROM changesets ORDER BY id DESC LIMIT 12")]

# leyes nuevas que no conozco
R["leyes_recientes"] = [list(r) for r in q(
    "SELECT id,estado,substr(title,1,70) FROM decisions WHERE id>='ADR-064' ORDER BY id")]

# criterios: ejecutables vs prosa vs vacuos
crit = q("SELECT code,severity,cotejo FROM criteria")
sql, prosa, vac = [], [], []
for code, sev, cot in crit:
    t = (cot or "").strip(); low = t.lower()
    if not low: prosa.append(code); continue
    ejec = low.startswith("sql:") or low.startswith("select")
    if ejec: sql.append(code)
    else: prosa.append(code)
    if "like '%'" in low or ("count(*)" in low and "=" not in low and ">" not in low and "<" not in low):
        vac.append(code)
R["criterios_detalle"] = {"total": len(crit), "sql": len(sql), "prosa_hibrido": len(prosa),
                          "vacuos": vac, "muestra_prosa": prosa[:12]}

# patrones: cuántos son sugeribles
R["patrones_detalle"] = {
    "por_categoria": [list(r) for r in q("SELECT categoria,COUNT(*) FROM system_patterns WHERE estado='active' GROUP BY 1 ORDER BY 2 DESC")],
    "con_semantic_rules": uno("SELECT COUNT(*) FROM system_patterns WHERE estado='active' AND semantic_rules IS NOT NULL AND semantic_rules<>''"),
    "por_tipo": [list(r) for r in q("SELECT pattern_type,COUNT(*) FROM system_patterns WHERE estado='active' GROUP BY 1")],
}

# registro de herramientas: local vs foráneo
reg = RAIZ / "06_Herramientas_Auditor" / "registro_herramientas.json"
if reg.exists():
    j = json.loads(reg.read_text(encoding="utf-8"))
    ent = j.get("herramientas", j if isinstance(j, list) else [])
    ids = [e.get("id", str(e)) if isinstance(e, dict) else str(e) for e in ent] if isinstance(ent, list) else list(ent)
    R["registro"] = {"n": len(ids), "ids": ids,
                     "foraneos": [i for i in ids if i.startswith("cli:z-ai") or i.startswith("skill:")],
                     "sonda_so": j.get("so") or j.get("platform") or "NO_DECLARADO",
                     "ts": j.get("ts") or j.get("fecha") or "NO_DECLARADO"}
else:
    R["registro"] = "AUSENTE"

# journal de triggers: frescura
jr = RAIZ / "06_Herramientas_Auditor" / "trigger_journal.json"
if jr.exists():
    j = json.loads(jr.read_text(encoding="utf-8"))
    ent = j.get("entradas", j if isinstance(j, list) else [])
    cs = sorted({e.get("changeset") or e.get("changeset_id") for e in ent if isinstance(e, dict)} - {None})
    R["journal"] = {"n": len(ent), "changesets": cs, "max": max(cs) if cs else None,
                    "eslabon_actual": R["estado"]["eslabones"],
                    "brecha": (R["estado"]["eslabones"] - max(cs)) if cs else None}
else:
    R["journal"] = "AUSENTE"

# manifiesto: anclas y AGENTS
mf = RAIZ / "02_Base_Datos" / "STATE_MANIFEST.json"
if mf.exists():
    m = json.loads(mf.read_text(encoding="utf-8"))
    an = m.get("anclajes", {})
    R["manifiesto"] = {"claves": list(an.keys()), "gsh": m.get("global_state_hash") or m.get("gsh"),
                       "agents_en_ancla": any("AGENTS" in str(k) for k in json.dumps(an))}
else:
    R["manifiesto"] = "AUSENTE"

# AGENTS: dónde viven y su hash
R["agents"] = []
for p in [RAIZ / "AGENTS.md", RAIZ.parent / "AGENTS.md", RAIZ.parent / "AGENTS_V8_5.md"]:
    if p.exists():
        b = p.read_bytes()
        R["agents"].append({"ruta": str(p), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()[:16]})

# duplicación del kit
kit = {}
for p in RAIZ.rglob("tgd_domain_runner.py"):
    kit[str(p.relative_to(RAIZ))] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
R["kit_copias"] = kit

# deudas y pendientes
R["deudas"] = [list(r) for r in q("SELECT estado,COUNT(*) FROM debts GROUP BY 1")]
R["tareas_pendientes"] = [list(r) for r in q("SELECT id,fase,prioridad,substr(objetivo,1,60) FROM tasks WHERE estado='pendiente' ORDER BY prioridad LIMIT 20")]

# claves con separador nativo
bs = chr(92)
R["frontera"] = {t: uno(f"SELECT COUNT(*) FROM {t} WHERE instr({k},?)>0", bs)
                 for t, k in (("contracts","ruta_archivo"),("views","ruta"),("dependencies","origen"))}
c.close()

(SAL / "DIAG_TOTAL.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(R, ensure_ascii=False, indent=1))
print("\n>> escrito:", SAL / "DIAG_TOTAL.json")
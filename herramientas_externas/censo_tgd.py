import sqlite3, json, collections
from pathlib import Path
from datetime import datetime, timezone

T = Path(r"C:\Users\juancarlos\TGD\taller")
S = Path(r"C:\Users\juancarlos\TGD\custodia"); S.mkdir(exist_ok=True)
c = sqlite3.connect("file:" + str(T/"02_Base_Datos"/"tgd_core.db").replace("\\","/") + "?mode=ro", uri=True)
q = lambda s: c.execute(s).fetchall()
n = lambda s: c.execute(s).fetchone()[0]

inv = {"ts": datetime.now(timezone.utc).isoformat()}
inv["gsh"] = [v for k,v in q("SELECT key,value FROM ssot_meta") if k=="GLOBAL_STATE_HASH"][0]
inv["tablas"] = {t: n("SELECT COUNT(*) FROM "+t) for (t,) in q("SELECT name FROM sqlite_master WHERE type='table' ORDER BY 1")}
crit = q("SELECT code,severity,cotejo FROM criteria")
inv["criterios"] = {"total": len(crit),
 "con_sql": sum(1 for _,_,j in crit if j and "select" in j.lower()),
 "sin_juez": sum(1 for _,_,j in crit if not j or "select" not in j.lower()),
 "bloqueantes": sum(1 for _,s,_ in crit if s=="bloqueante")}
inv["patrones"] = {"total": n("SELECT COUNT(*) FROM system_patterns"),
 "por_tipo": dict(q("SELECT pattern_type,COUNT(*) FROM system_patterns GROUP BY 1")),
 "con_uso": n("SELECT COUNT(DISTINCT patron_id) FROM system_pattern_usage")}
inv["contratos"] = {"total": n("SELECT COUNT(*) FROM contracts"),
 "por_generador": dict(q("SELECT generador,COUNT(*) FROM contracts GROUP BY 1"))}
inv["deudas"] = dict(q("SELECT estado,COUNT(*) FROM debts GROUP BY 1"))
inv["grafo"] = {"activas": n("SELECT COUNT(*) FROM dependencies WHERE estado='active'"),
 "por_tipo": dict(q("SELECT tipo_arista,COUNT(*) FROM dependencies WHERE estado='active' GROUP BY 1")),
 "nodos": {t: n("SELECT COUNT(*) FROM "+t) for t in ("processes","stores","decisions","entities")}}
inv["automatizacion"] = {t: inv["tablas"].get(t,0) for t in
 ("graph_derivations","deliverables","audit_reasoning","audit_findings","pattern_absorptions","jev_evaluations","broker_events","impact_analyses","preflight_rejects")}
ext = collections.Counter()
for p in T.rglob("*"):
    if p.is_file() and "__pycache__" not in str(p): ext[p.suffix.lower() or "(sin ext)"] += 1
inv["archivos"] = {"total": sum(ext.values()), "por_extension": dict(ext.most_common())}
(S/"CENSO_TGD.json").write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k:v for k,v in inv.items() if k!="archivos"}, ensure_ascii=False, indent=1))
print("archivos:", inv["archivos"]["total"], "| escrito:", S/"CENSO_TGD.json")
c.close()
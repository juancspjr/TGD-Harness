import sqlite3, json
from pathlib import Path
R = Path.cwd()
c = sqlite3.connect(f"file:{R/'02_Base_Datos'/'tgd_core.db'}?mode=ro", uri=True)
q = lambda s,*a: c.execute(s,a).fetchall()

print("=== 1. LA LEY DEL PATRON: 071 y 072 completas ===")
for i,t,d in q("SELECT id,title,decision_txt FROM decisions WHERE id IN (?,?) ORDER BY id","ADR-071","ADR-072"):
    print(f"\n--- {i} · {t}\n{d}\n")

print("=== 2. SUS CRITERIOS (son fallables?) ===")
for r in q("SELECT code,severity,cotejo FROM criteria WHERE decision_id IN (?,?) ORDER BY code","ADR-071","ADR-072"):
    print("  ", r)

print("\n=== 3. CADENA DEL ANCLA DEL HARNESS ===")
for k,v in q("SELECT key,substr(value,1,90) FROM ssot_meta WHERE key LIKE ?","%AGENTS%"):
    print("  ", k, "=", v)
m = json.loads((R/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
an = m.get("anclajes", {})
print("  GSH del manifiesto:", an.get("global_state_hash"))
di = an.get("diarios", {})
print("  diarios:", list(di.keys()) if isinstance(di,dict) else str(type(di)))
print("  ssot_meta bajo firma:", "ssot_meta" in json.dumps(di))

print("\n=== 4. HAY PLAN HACIA ADELANTE? ===")
for r in q("SELECT estado,COUNT(*) FROM tasks GROUP BY 1"): print("  ", r)
for r in q("SELECT id,fase,prioridad,substr(objetivo,1,55) FROM tasks WHERE estado NOT IN (?,?) LIMIT 12","completada","saltada_con_declaracion"):
    print("  viva:", r)

print("\n=== 5. DENOMINADOR EXACTO ===")
ex = {".git","__pycache__"}
fs = [p for p in R.rglob("*") if p.is_file() and not (ex & set(p.parts))]
print("  archivos:", len(fs), "· .py:", sum(1 for p in fs if p.suffix==".py"))

print("\n=== 6. JEV CALIBRACION ===")
hit = list(R.rglob("JEV_CALIBRACION.json"))
print("  encontrado:", [str(p.relative_to(R)) for p in hit] or "AUSENTE")
for p in hit: print(p.read_text(encoding="utf-8")[:1200])
c.close()
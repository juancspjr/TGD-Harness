import sqlite3, json, os, hashlib, re
from pathlib import Path

def raiz():
    e = os.environ.get("TGD_RAIZ")
    if e and (Path(e)/"02_Base_Datos"/"tgd_core.db").exists(): return Path(e)
    p = Path(__file__).resolve()
    for c in [p.parent, *p.parents]:
        if (c/"02_Base_Datos"/"tgd_core.db").exists(): return c
        if (c/"taller"/"02_Base_Datos"/"tgd_core.db").exists(): return c/"taller"
    c = Path.cwd()
    if (c/"02_Base_Datos"/"tgd_core.db").exists(): return c
    return None

R = raiz()
if R is None:
    print("NO_VERIFICADO: no se halló 02_Base_Datos/tgd_core.db"); raise SystemExit(2)
print("RAIZ:", R)
SAL = R.parent/"estado"; SAL.mkdir(exist_ok=True)
D = {"raiz": str(R)}
db = (R/"02_Base_Datos"/"tgd_core.db").as_posix()
c = sqlite3.connect("file:"+db+"?mode=ro", uri=True)
q = lambda s,*a: c.execute(s,a).fetchall()

# 1 · la ley del patrón, completa
D["leyes"] = {}
for i,t,d in q("SELECT id,title,decision_txt FROM decisions WHERE id IN (?,?) ORDER BY id","ADR-071","ADR-072"):
    D["leyes"][i] = {"title": t, "texto": d}
D["criterios_ley"] = [list(r) for r in q(
    "SELECT code,severity,cotejo FROM criteria WHERE decision_id IN (?,?) ORDER BY code","ADR-071","ADR-072")]

# 2 · ancla del harness: valor declarado vs hash real
D["ancla_meta"] = {k: v for k,v in q("SELECT key,value FROM ssot_meta WHERE key LIKE ?", "%AGENTS%")}
ag = R/"AGENTS.md"
if ag.exists():
    txt = ag.read_text(encoding="utf-8")
    m = re.search(r"<!-- BLOQUE_INVARIANTE_BEGIN.*?-->(.*?)<!-- BLOQUE_INVARIANTE_END -->", txt, re.S)
    D["agents"] = {"bytes": ag.stat().st_size, "sha256_total": hashlib.sha256(ag.read_bytes()).hexdigest()}
    if m:
        for nombre, cuerpo in (("crudo", m.group(1)), ("strip", m.group(1).strip()),
                               ("strip_nl", m.group(1).strip()+"\n")):
            D["agents"]["sha256_invariante_"+nombre] = hashlib.sha256(cuerpo.encode("utf-8")).hexdigest()
    D["agents"]["denominador_literal"] = re.findall(r"\d+ de [~]?\d+ archivos", txt)

# 3 · ancla de dos niveles
pl = R/"00_Instrucciones_Auditor"/"MANIFEST.json"
D["pliego"] = json.loads(pl.read_text(encoding="utf-8")).get("agents_md", "AUSENTE") if pl.exists() else "MANIFEST_AUSENTE"

# 4 · calibración del oráculo
hits = list(R.rglob("JEV_CALIBRACION.json"))
D["jev_calibracion"] = {"rutas": [str(p.relative_to(R)) for p in hits]}
if hits: D["jev_calibracion"]["contenido"] = hits[0].read_text(encoding="utf-8")[:3000]

# 5 · hay plan hacia adelante?
D["tareas_estado"] = [list(r) for r in q("SELECT estado,COUNT(*) FROM tasks GROUP BY 1 ORDER BY 2 DESC")]
D["tareas_vivas"] = [list(r) for r in q(
    "SELECT id,fase,prioridad,substr(objetivo,1,70) FROM tasks WHERE estado NOT IN (?,?) ORDER BY prioridad LIMIT 25",
    "completada","saltada_con_declaracion")]
D["deudas_estado"] = [list(r) for r in q("SELECT estado,COUNT(*) FROM debts GROUP BY 1")]

# 6 · denominador exacto, dos ventanas
EX = {".git","__pycache__","node_modules"}
todos = [p for p in R.rglob("*") if p.is_file() and not (EX & set(p.parts))]
D["denominador"] = {"arbol_completo": len(todos),
                    "py": sum(1 for p in todos if p.suffix==".py"),
                    "por_ext": {}}
for p in todos:
    e = p.suffix.lower() or "(sin ext)"
    D["denominador"]["por_ext"][e] = D["denominador"]["por_ext"].get(e,0)+1

# extra: capacidades en canary (#499) y journal
D["capabilities"] = [list(r) for r in q(
    "SELECT ruta_archivo,generador FROM contracts WHERE generador<>?", "ast_python")][:30]
jr = R/"06_Herramientas_Auditor"/"trigger_journal.json"
if jr.exists():
    j = json.loads(jr.read_text(encoding="utf-8"))
    ent = j.get("entradas", j if isinstance(j,list) else [])
    cs = sorted({e.get("changeset") or e.get("changeset_id") for e in ent if isinstance(e,dict)} - {None})
    D["journal"] = {"n": len(ent), "max": max(cs) if cs else None,
                    "actual": q("SELECT MAX(id) FROM changesets")[0][0]}
c.close()
(SAL/"DIAG_CIERRE.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k:v for k,v in D.items() if k!="leyes"}, ensure_ascii=False, indent=1)[:6000])
print("\n>> completo en:", SAL/"DIAG_CIERRE.json")
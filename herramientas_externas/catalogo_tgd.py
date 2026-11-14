import ast, json, hashlib, sqlite3, collections
from pathlib import Path
from datetime import datetime, timezone

TALLER = Path(r"C:\Users\juancarlos\TGD\taller")
SALIDA = Path(r"C:\Users\juancarlos\TGD\custodia"); SALIDA.mkdir(exist_ok=True)

ZONAS = {"01_Motor_SSoT": "motor", "06_Herramientas_Auditor": "herramienta",
         "07_Mecanismos_Dominio": "dominio", "08_Hijo": "hijo", "09_Ejemplos": "ejemplo"}

def analizar(p):
    src = p.read_bytes()
    try:
        tree = ast.parse(src.decode("utf-8"))
    except Exception as e:
        return {"error": str(e)[:100], "bytes": len(src)}
    main, flags, funcs, ops, checks = False, [], [], [], []
    for n in ast.walk(tree):
        if isinstance(n, ast.If) and "__name__" in ast.dump(n.test) and "__main__" in ast.dump(n.test):
            main = True
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
            for a in n.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    flags.append(a.value)
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if n.name.startswith("op_"): ops.append(n.name[3:])
            elif n.name.startswith("check_"): checks.append(n.name[6:])
            elif not n.name.startswith("_"): funcs.append(n.name)
        elif isinstance(n, ast.ClassDef) and not n.name.startswith("_"):
            funcs.append(n.name)
    return {"invocable": main or bool(flags), "flags": sorted(set(flags)),
            "ops": sorted(ops), "checks": sorted(checks), "publicos": sorted(funcs),
            "bytes": len(src), "sha256": hashlib.sha256(src).hexdigest()}

# 1 · inventario por AST
mods, corpus = {}, []
for p in sorted(TALLER.rglob("*.py")):
    if "__pycache__" in str(p): continue
    rel = p.relative_to(TALLER).as_posix()
    zona = ZONAS.get(rel.split("/")[0], "otro")
    if zona in ("hijo", "ejemplo"): continue
    mods[rel] = dict(analizar(p), zona=zona, stem=p.stem)
    corpus.append((rel, p.read_text(encoding="utf-8", errors="replace")))

# 2 · BD read-only
db = "file:" + (TALLER / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro"
c = sqlite3.connect(db, uri=True)
q = lambda s: c.execute(s).fetchall()
gsh = [v for k, v in q("SELECT key,value FROM ssot_meta") if k == "GLOBAL_STATE_HASH"][0]
contratados = {r[0].split("/")[-1] for r in q("SELECT ruta_archivo FROM contracts")}
texto_db = " ".join(str(x) for t, col in (("criteria","cotejo"),("audit_findings","comando"),
                                          ("tasks","evidencia"))
                    for (x,) in q("SELECT " + col + " FROM " + t))

# 3 · anclas y registros
man = json.loads((TALLER / "02_Base_Datos" / "STATE_MANIFEST.json").read_text(encoding="utf-8"))
ancl = man.get("anclajes", {})
firmadas = set()
for k in ("herramientas", "pliego"):
    bloque = ancl.get(k, {})
    arch = bloque.get("archivos", bloque) if isinstance(bloque, dict) else {}
    firmadas |= {Path(x).name for x in arch}
reg = TALLER / "06_Herramientas_Auditor" / "registro_herramientas.json"
registradas = set()
if reg.exists():
    r = json.loads(reg.read_text(encoding="utf-8"))
    registradas = {Path(str(x)).name for x in (r if isinstance(r, list) else r.get("herramientas", r.keys()))}
idx = TALLER / "02_Base_Datos" / "CONNECTIONS_INDEX.json"
productores = set()
if idx.exists():
    productores = set(json.loads(idx.read_text(encoding="utf-8")).keys())

# 4 · referencias cruzadas → detecta órganos dormidos
for rel, m in mods.items():
    stem = m["stem"]
    refs = sum(1 for otra, txt in corpus if otra != rel and stem in txt)
    m["refs_codigo"] = refs
    m["refs_db"] = texto_db.count(stem)
    m["contratado"] = Path(rel).name in contratados
    m["firmada"] = Path(rel).name in firmadas
    m["registrada"] = Path(rel).name in registradas
    m["dormido"] = m["invocable"] and refs == 0 and m["refs_db"] == 0

cat = {"ts": datetime.now(timezone.utc).isoformat(), "gsh": gsh,
       "modulos": mods,
       "ops_puerta": sorted({o for m in mods.values() for o in m.get("ops", [])}),
       "checks_codigo": sorted({k for m in mods.values() for k in m.get("checks", [])}),
       "dormidos": sorted(r for r, m in mods.items() if m.get("dormido")),
       "invocables": sorted(r for r, m in mods.items() if m.get("invocable")),
       "conteos": {"modulos": len(mods),
                   "invocables": sum(1 for m in mods.values() if m.get("invocable")),
                   "dormidos": sum(1 for m in mods.values() if m.get("dormido")),
                   "ops": len({o for m in mods.values() for o in m.get("ops", [])})}}
c.close()

(SALIDA / "CATALOGO_TGD.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")

print("GSH:", gsh)
print("CONTEOS:", cat["conteos"])
print("\nOPS DE LA PUERTA (" + str(len(cat["ops_puerta"])) + "):", " ".join(cat["ops_puerta"]))
print("\nDORMIDOS (invocable, 0 referencias):")
for r in cat["dormidos"]: print("  ", r)
print("\nHERRAMIENTAS INVOCABLES:")
for r in cat["invocables"]:
    m = mods[r]
    if m["zona"] != "motor":
        print("  ", r, "| flags:", " ".join(m["flags"]) or "(sin flags)",
              "| refs:", m["refs_codigo"], "| firmada:", m["firmada"])
print("\nescrito:", SALIDA / "CATALOGO_TGD.json")
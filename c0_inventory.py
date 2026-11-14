# -*- coding: utf-8 -*-
"""C0 · INVENTARIO DE ELEMENTOS (read-only, generado y persistido).
No propone capacidades, no escribe documentación, no toca el core.
Salida: estado/C0_ELEMENTOS.json + estado/C0_SHA256SUMS.txt
"""
import ast, hashlib, json, os, re, sqlite3, subprocess
from datetime import datetime, timezone
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
DB = T / "02_Base_Datos" / "tgd_core.db"
E = R / "estado"
PROBE = R / "sandbox" / "C0_probe"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p): return Path(p).relative_to(T).as_posix()

ZONA = {"01_Motor_SSoT": "motor", "06_Herramientas_Auditor": "herramienta",
        "07_Mecanismos_Dominio": "dominio", "08_Hijo": "hijo",
        "09_Ejemplos": "ejemplo", "04_Evidencia_Correcciones": "evidencia"}
SISTEMA = {"motor", "herramienta", "dominio"}

# ── 1 · arbol ──────────────────────────────────────────────────
todos = [p for p in sorted(T.rglob("*")) if p.is_file()]
pys = [p for p in todos if p.suffix == ".py" and "__pycache__" not in str(p)]
por_ext = {}
for p in todos:
    ext = p.suffix.lower() or "(sin_ext)"
    por_ext[ext] = por_ext.get(ext, 0) + 1
por_zona = {}
for p in pys:
    z = ZONA.get(rel(p).split("/")[0], "otro")
    por_zona[z] = por_zona.get(z, 0) + 1

# ── 2 · DB (mode=ro) ───────────────────────────────────────────
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
def q(sql, args=()): return [dict(r) for r in c.execute(sql, args)]

gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
contratos = {os.path.basename(r["ruta_archivo"]): r for r in q("SELECT * FROM contracts")}
deps = q("SELECT origen, destino, tipo_arista, estado FROM dependencies")
crits = q("SELECT code, decision_id, criterion, severity, cotejo FROM criteria")
decs = q("SELECT id, domain, title, estado, fecha FROM decisions ORDER BY id")
comandos = [r["comando"] for r in q("SELECT comando FROM audit_findings")]
tareas = q("SELECT id, fase, objetivo, estado, prioridad, changeset_id, criterio_completitud, evidencia FROM tasks")
deudas = q("SELECT id, hallazgo, categoria, motivo, fecha, plazo, estado FROM debts")
bindings = q("SELECT clave, valor, tipo_valor, descripcion, ref_decision, estado FROM domain_bindings")
findings = q("SELECT finding_id, fase, tipo, objetivo, resultado, veredicto FROM audit_findings")
patterns = q("SELECT id, categoria, tipo, disparador, estado, pattern_type, operation_type, patron_id FROM system_patterns")
views = q("SELECT id, ruta, sha256 FROM views")
meta_keys = [r["key"] for r in q("SELECT key FROM ssot_meta")]

# ── 3 · fuentes .py (para refs y checks) ───────────────────────
textos = {}
for p in pys:
    try: textos[rel(p)] = p.read_text(encoding="utf-8", errors="replace")
    except Exception: textos[rel(p)] = ""
stems = {rel(p): p.stem for p in pys}

# ── 4 · registro de checks (AST de tgd_validate) ───────────────
vsrc = (T / "01_Motor_SSoT" / "tgd_validate.py").read_text(encoding="utf-8")
vtree = ast.parse(vsrc)
reg = []
for n in ast.walk(vtree):
    if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CHECKS" for t in n.targets) and isinstance(n.value, ast.List):
        for e in n.value.elts:
            if isinstance(e, ast.Tuple) and len(e.elts) == 3:
                cid = e.elts[0].value if isinstance(e.elts[0], ast.Constant) else None
                nom = e.elts[1].value if isinstance(e.elts[1], ast.Constant) else None
                fn = e.elts[2]
                if isinstance(fn, ast.Name): reg.append({"cid": cid, "nombre": nom, "fn": fn.id, "modulo": None})
                elif isinstance(fn, ast.Attribute): reg.append({"cid": cid, "nombre": nom, "fn": fn.attr, "modulo": fn.value.id + ".py" if isinstance(fn.value, ast.Name) else None})
# localizar el modulo de cada fn local
defs = {}
for relp, src in textos.items():
    if not relp.startswith("01_Motor_SSoT/") and not relp.startswith("06_Herramientas_Auditor/"):
        continue
    try: tree = ast.parse(src)
    except SyntaxError: continue
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs.setdefault(n.name, relp)
for r in reg:
    if r["modulo"] is None: r["modulo"] = defs.get(r["fn"], "(no localizado)")
    r["fuente_sha256"] = sha(T / r["modulo"]) if (T / r["modulo"]).is_file() else None

# ── 5 · validar (en copia) para capturar 54 veredictos + detalle ─
if not PROBE.is_dir():
    raise SystemExit("NO_VERIFICADO: falta sandbox/C0_probe")
rv = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(PROBE),
                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
vout = (rv.stdout or "") + (rv.stderr or "")
(E / "C0_VALIDATE.log").write_text(vout, encoding="utf-8")
vl = vout.splitlines()
vdet = {}
i = 0
while i < len(vl):
    m = re.match(r"^\[(VERDE|ROJO)\]\s+(\S+)\s+(.*)$", vl[i])
    if m:
        det = vl[i + 1].strip() if i + 1 < len(vl) and not re.match(r"^\[(VERDE|ROJO)\]", vl[i + 1]) else ""
        vdet[m.group(2)] = {"veredicto": m.group(1), "nombre": m.group(3), "detalle": det[:500]}
        i += 2
    else:
        i += 1
veredicto_global = next((l for l in vl if l.startswith("VEREDICTO")), None)

def denominador(txt):
    t = txt or ""
    for pat in (r"\d+\s*/\s*\d+", r"\d+\s+(?:archivo|fila|contrato|criterio|check|tabla|nodo|unidad|eslab|regla|vista|hallazgo|deuda|tarea|trigger|disparador)",
                r"de\s+\d+"):
        m = re.search(pat, t)
        if m: return True, m.group(0)
    return False, None

# fuente de cada check (para tokens citados)
check_src = {}
for r in reg:
    src = textos.get(r["modulo"], "")
    try:
        tr = ast.parse(src)
        seg = None
        for n in tr.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == r["fn"]:
                seg = ast.get_source_segment(src, n); break
        check_src[r["cid"]] = (seg or "")
    except SyntaxError:
        check_src[r["cid"]] = ""

# ── 6 · elementos .py ───────────────────────────────────────────
elementos = []
no_ver = []
for p in pys:
    relp = rel(p); z = ZONA.get(relp.split("/")[0], "otro")
    src = textos.get(relp, "")
    el = {"ruta": relp, "zona": z, "en_sistema": z in SISTEMA, "bytes": p.stat().st_size, "sha256": sha(p)}
    try: tree = ast.parse(src)
    except SyntaxError as e:
        el["ast_error"] = str(e); tree = None
    if tree is not None:
        flags, pos, pubs, ops, checks, imports, clases = [], [], [], [], [], [], []
        main = False
        for n in ast.walk(tree):
            if isinstance(n, ast.If) and "__name__" in ast.dump(n.test): main = True
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
                for a in n.args:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        (flags if a.value.startswith("-") else pos).append(a.value)
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                if isinstance(n, ast.Import):
                    imports += [a.name for a in n.names]
                elif n.module and n.level == 0:
                    imports.append(n.module)
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if n.name.startswith("op_"): ops.append(n.name[3:])
                elif n.name.startswith("check_"): checks.append(n.name[6:])
                elif not n.name.startswith("_"): pubs.append(n.name)
            elif isinstance(n, ast.ClassDef) and not n.name.startswith("_"):
                clases.append(n.name)
        el.update({"main": main, "flags": sorted(set(flags)), "args_posicionales": sorted(set(pos)),
                   "funciones_publicas": pubs, "ops": ops, "checks": checks,
                   "imports": sorted(set(imports)), "clases_publicas": clases})
    # SQL
    base = p.name
    el["contratado"] = base in contratos
    if base in contratos:
        cr = contratos[base]
        el["contrato"] = {"hash_codigo": cr["hash_codigo"], "simbolos": cr["simbolos"], "conexiones": cr["conexiones"],
                          "refs_nivel1": cr["refs_nivel1"], "limite_tamano": cr["limite_tamano"],
                          "limite_exports": cr["limite_exports"], "limite_fanout": cr["limite_fanout"]}
    el["refs_codigo"] = sum(t.count(p.stem) for k, t in textos.items() if k != relp)
    el["refs_bd"] = sum(str(r.get("cotejo") or "").count(p.stem) for r in crits) + \
                    sum(str(x or "").count(p.stem) for x in comandos) + \
                    sum(str(r.get("evidencia") or "").count(p.stem) for r in tareas) + \
                    sum(str(r.get("motivo") or "").count(p.stem) for r in deudas)
    el["aristas_grafo"] = [d for d in deps if p.name in (d["origen"], d["destino"])]
    el["checks_que_lo_citan"] = sorted([cid for cid, s in check_src.items() if p.stem in (s or "")])
    elementos.append(el)

# comportamiento (C0_BEHAVIOR) normalizado
beh = {}
bp = E / "C0_BEHAVIOR.json"
if bp.is_file():
    raw = json.loads(bp.read_text(encoding="utf-8"))
    for r in raw["resultados"]:
        mods = r["modificados"]; adds = r["agregados"]
        sidecar = {"02_Base_Datos/tgd_core.db-wal", "02_Base_Datos/tgd_core.db-shm"}
        solo_sidecar = (not mods) and all(a in sidecar for a in adds) and all(d in sidecar for d in r["eliminados"])
        if r["clasificacion"] == "ESCRIBE_ANCLADO" and solo_sidecar:
            beh[r["invocacion"]] = {"clasificacion": "READ_ONLY (sidecar WAL; .db intacto)", "exit": r["exit"]}
        else:
            beh[r["invocacion"]] = {"clasificacion": r["clasificacion"], "exit": r["exit"],
                                    "modificados": mods, "agregados": adds}

# ── 7 · ADRs/PDRs ──────────────────────────────────────────────
def clasificar_cotejo(cot):
    s = cot or ""; u = s.upper()
    if not s.strip(): return {"tipo": "sin_cotejo", "puede_fallar": False}
    if "SELECT" not in u:
        return {"tipo": "prosa", "puede_fallar": False}
    ejec, err, val = False, None, None
    try:
        val = c.execute(s).fetchone()[0]; ejec = True
    except Exception as e:
        err = f"{type(e).__name__}: {e}"[:140]
    vacuo = ("LIKE '%'" in u and "=" not in u) or (("COUNT" in u) and not re.search(r">=|<=|<>|!=|BETWEEN|HAVING|[<>=]", u))
    return {"tipo": ("sql_ejecutable" if ejec else "sql_no_ejecutable"), "ejecutable": ejec,
            "valor": str(val) if ejec else None, "error": err, "vacuo": vacuo,
            "puede_fallar": bool(ejec and not vacuo)}

adrs = []
for d in decs:
    cr = [x for x in crits if x["decision_id"] == d["id"]]
    cl = [{"code": x["code"], **clasificar_cotejo(x["cotejo"]), "cotejo": (x["cotejo"] or "")[:300]} for x in cr]
    adrs.append({
        "id": d["id"], "domain": d["domain"], "title": d["title"], "estado": d["estado"], "fecha": d["fecha"],
        "n_criterios": len(cr),
        "criterios": cl,
        "n_criterios_fallables": sum(1 for x in cl if x.get("puede_fallar")),
        "n_criterios_vacuos": sum(1 for x in cl if x.get("vacuo")),
        "n_criterios_prosa": sum(1 for x in cl if x["tipo"] == "prosa"),
        "codigo_que_lo_cita": sorted([k for k, t in textos.items() if d["id"] in t]),
        "n_refs_codigo": sum(t.count(d["id"]) for t in textos.values()),
        "n_tasks_que_lo_citan": sum(1 for t in tareas if d["id"] in (t["objetivo"] or "")),
        "n_findings_que_lo_citan": sum(1 for f in findings if d["id"] in (f["objetivo"] or "")),
    })

# ── 8 · checks del gate ────────────────────────────────────────
checks_out = []
for r in reg:
    d = vdet.get(r["cid"], {})
    det = d.get("detalle", "")
    has_den, frag = denominador(det)
    src = check_src.get(r["cid"], "")
    toks = sorted(set(re.findall(r"(ADR-\d+|PDR-\d+|NEW-\d+|CRIT-\d+|H\d{2}|F\d{2}|C\d{2,3})", (r["nombre"] or "") + " " + src)))
    checks_out.append({
        "cid": r["cid"], "nombre": (r["nombre"] or "")[:160], "funcion": r["fn"], "modulo": r["modulo"],
        "sha256_modulo": r["fuente_sha256"], "veredicto_sandbox": d.get("veredicto"),
        "detalle": det, "denominador_declarado": has_den, "denominador_texto": frag,
        "tokens_citados": toks,
    })

# ── 9 · cruces ─────────────────────────────────────────────────
cruces = {
  "tasks": {"total": len(tareas), "por_estado": {k: sum(1 for t in tareas if t["estado"] == k) for k in sorted({t["estado"] for t in tareas})},
             "pendientes": [{"id": t["id"], "fase": t["fase"], "prioridad": t["prioridad"], "objetivo": (t["objetivo"] or "")[:140]} for t in tareas if t["estado"] == "pendiente"]},
  "debts": {"total": len(deudas), "por_estado": {k: sum(1 for d in deudas if d["estado"] == k) for k in sorted({d["estado"] for d in deudas})},
             "abiertas": [{"id": d["id"], "categoria": d["categoria"], "estado": d["estado"], "motivo": (d["motivo"] or "")[:140]} for d in deudas if d["estado"] in ("declarada", "revisada")]},
  "domain_bindings": {"total": len(bindings), "bindings": bindings},
  "audit_findings": {"total": len(findings), "por_tipo": {k: sum(1 for f in findings if f["tipo"] == k) for k in sorted({f["tipo"] for f in findings})},
                      "por_veredicto": {k: sum(1 for f in findings if (f["veredicto"] or "") == k) for k in sorted({(f["veredicto"] or "") for f in findings})},
                      "null": sum(1 for f in findings if f["veredicto"] is None or f["veredicto"] == "")},
  "contracts": {"total": len(contratos)},
  "criteria": {"total": len(crits), "clasificacion": {t: sum(1 for x in crits if clasificar_cotejo(x["cotejo"])["tipo"] == t) for t in ("sql_ejecutable", "sql_no_ejecutable", "prosa", "sin_cotejo")}},
  "patterns": {"total": len(patterns), "por_estado": {k: sum(1 for p in patterns if p["estado"] == k) for k in sorted({p["estado"] for p in patterns})},
                "operation_type_null": sum(1 for p in patterns if p["operation_type"] is None)},
  "views": {"total": len(views)},
  "ssot_meta_keys": meta_keys,
}

# ── 10 · NO_VERIFICADO ─────────────────────────────────────────
invocados = set(beh.keys())
for el in elementos:
    if not el["en_sistema"]: continue
    # marca comportamiento: por invocacion conocida o estatico
    base = Path(el["ruta"]).stem
    claves = [k for k in beh if base in k]
    if claves:
        el["comportamiento"] = {k: beh[k] for k in claves}
    else:
        el["comportamiento"] = {"clasificacion": "NO_VERIFICADO (no invocado en sandbox)",
                                "metodo": "estatico no concluyente"}
        no_ver.append({"elemento": el["ruta"], "hueco": "comportamiento",
                       "comando": f"python -B {el['ruta']} (no ejecutado: escritura potencial / requiere args)"})
for a in adrs:
    for x in a["criterios"]:
        if x["tipo"] == "sql_no_ejecutable" and x.get("error"):
            no_ver.append({"elemento": f"criteria:{x['code']}", "hueco": "cotejo no ejecutable", "comando": (x["cotejo"] or "")[:200], "error": x["error"]})
for ch in checks_out:
    if not ch["denominador_declarado"]:
        no_ver.append({"elemento": f"check:{ch['cid']}", "hueco": "denominador no declarado en el detalle",
                       "comando": "python -B 01_Motor_SSoT/tgd_validate.py", "detalle": ch["detalle"][:160]})

# ── 11 · ensamblar ─────────────────────────────────────────────
inv = {
  "meta": {"fase": "C0 · inventario de elementos", "generado_utc": datetime.now(timezone.utc).isoformat(),
           "gsh": gsh, "db_sha256": sha(DB), "db_bytes": DB.stat().st_size,
           "taller_bytes": sum(p.stat().st_size for p in todos), "taller_archivos": len(todos)},
  "alcance": {
    "denominador": {"archivos_totales": len(todos), "py_total": len(pys), "por_extension": dict(sorted(por_ext.items()))},
    "por_zona_py": dict(sorted(por_zona.items())),
    "sistema": "motor + herramienta + dominio = %d .py" % sum(1 for p in pys if ZONA.get(rel(p).split('/')[0], 'otro') in SISTEMA),
    "excluidos_del_sistema": {
      "hijo": "08_Hijo: replica de taller anidada (53 .py) — cuenta en el denominador, no en el sistema",
      "ejemplo": "09_Ejemplos: ejemplos (6 .py) — cuenta, no es organo",
      "evidencia": "04_Evidencia_Correcciones/onboarding: evidencia (1 .py) — cuenta, no es organo",
      "__pycache__": "excluido siempre (compilado)"
    }
  },
  "elementos": elementos,
  "adrs_pdrs": adrs,
  "checks_gate": checks_out,
  "validacion_sandbox": {"veredicto": veredicto_global, "exit": rv.returncode, "log": "estado/C0_VALIDATE.log"},
  "cruces": cruces,
  "no_verificado": no_ver,
}
out = E / "C0_ELEMENTOS.json"
out.write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")
print("C0_ELEMENTOS.json:", out.stat().st_size, "bytes")
print("py total:", len(pys), "| sistema:", inv["alcance"]["sistema"], "| por zona:", por_zona)
print("elementos:", len(elementos), "| adrs:", len(adrs), "| checks:", len(checks_out))
print("veredicto sandbox:", veredicto_global)
print("no_verificado:", len(no_ver))
c.close()

"""Auditoria de calidad de gobernanza (solo lectura). Produce JSON con hallazgos
medidos por modulo/plano para componer AUDITORIA_CALIDAD.md. No escribe BD ni taller."""
import ast, hashlib, json, re, sqlite3
from collections import Counter
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
MOTOR = TALLER / "01_Motor_SSoT"; NUC = TALLER / "instalador" / "nucleo"
c = sqlite3.connect(f"file:{TALLER / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
R = {}

# ---------- A · modulos del motor
limites = {}
src = (MOTOR / "tgd_contract_scan.py").read_text(encoding="utf-8")
m = re.search(r"LIMITES_POR_ARCHIVO = (\{.*?\n\})", src, re.S)
if m:
    try:
        limites = ast.literal_eval(m.group(1))
    except Exception:
        limites = {}
contratos = {Path(r[0]).name: dict(r) for r in c.execute(
    "SELECT ruta_archivo, limite_tamano, limite_exports, hash_codigo FROM contracts")}
textos_motor = {}
for p in MOTOR.glob("*.py"):
    textos_motor[p.name] = p.read_text(encoding="utf-8", errors="ignore")
textos_bateria = ""
for p in MOTOR.glob("tgd_battery*.py"):
    textos_bateria += textos_motor.get(p.name, "")
mods = []
for p in sorted(MOTOR.glob("*.py")):
    t = textos_motor[p.name]
    tree = ast.parse(t)
    exports = [getattr(n, "name", None) or (n.targets[0].id if isinstance(n, ast.Assign) and n.targets and isinstance(n.targets[0], ast.Name) else "?")
               for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Assign))]
    imports = sum(1 for otro, tx in textos_motor.items() if otro != p.name
                  and (f"import {p.stem}" in tx or f"from {p.stem}" in tx))
    lim = limites.get(p.name)
    lim_tam = lim.get("limite_tamano") if isinstance(lim, dict) else lim
    lim_exp = lim.get("limite_exports") if isinstance(lim, dict) else None
    nucp = NUC / "01_Motor_SRoT".replace("SRoT", "SSoT") / p.name
    sha_v = hashlib.sha256(p.read_bytes()).hexdigest()
    sha_n = hashlib.sha256(nucp.read_bytes()).hexdigest() if nucp.exists() else None
    mods.append({
        "modulo": p.name, "bytes": p.stat().st_size, "exports": len(exports),
        "techo_tam_decl": lim_tam, "techo_exp_decl": lim_exp,
        "headroom_pct": round(100 * (1 - p.stat().st_size / lim_tam), 1) if lim_tam else None,
        "con_contrato": p.name in contratos,
        "importado_por": imports,
        "en_bateria": p.name in textos_bateria,
        "nucleo_igual": sha_v == sha_n,
    })
R["modulos"] = mods
R["mod_sin_contrato"] = [x["modulo"] for x in mods if not x["con_contrato"]]
R["mod_headroom_bajo"] = [x for x in mods if x["headroom_pct"] is not None and x["headroom_pct"] < 15]
R["mod_huerfanos_posibles"] = [x["modulo"] for x in mods if x["importado_por"] == 0]
R["mod_sin_bateria"] = [x["modulo"] for x in mods if not x["en_bateria"]]
R["mod_nucleo_difiere"] = [x["modulo"] for x in mods if not x["nucleo_igual"]]

# ---------- B · checks del validate (72) y su eco en bateria
val = subprocess = None
import subprocess as _sp, os as _os
_env = dict(_os.environ); _env["TGD_RAIZ"] = str(TALLER)
_r = _sp.run([r"C:\Python315\python.exe", "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"],
             cwd=str(TALLER), env=_env, capture_output=True, text=True)
_linea = [l for l in _r.stdout.splitlines() if l.strip().startswith('{"veredicto"')]
vd = json.loads(_linea[-1]) if _linea else {}
R["validate_resumen"] = {k: vd.get(k) for k in ("veredicto", "n_conformes", "n_total", "gsh")}
checks = vd.get("checks") or vd.get("detalle") or []
R["checks_n"] = len(checks)
R["checks_sin_eco_bateria"] = []
if isinstance(checks, list):
    for ch in checks:
        code = ch.get("code") if isinstance(ch, dict) else str(ch)
        if code and code not in textos_bateria:
            R["checks_sin_eco_bateria"].append(code)

# ---------- C · BD: tablas, nulos, deudas, meta, ocupaciones
tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
conteos = {}
for t in tabs:
    try:
        conteos[t] = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    except Exception:
        conteos[t] = -1
R["tablas"] = conteos
def q1(sql):
    try:
        return c.execute(sql).fetchone()[0]
    except Exception as e:
        return f"ERR {e}"
R["nulos"] = {
    "changesets_agente_vacio": q1("SELECT COUNT(*) FROM changesets WHERE coalesce(agente_id,'')=''"),
    "findings_veredicto_vacio": q1("SELECT COUNT(*) FROM audit_findings WHERE coalesce(veredicto,'')=''"),
    "decisions_sin_proponente": q1("SELECT COUNT(*) FROM decisions WHERE coalesce(proponente_id,'')=''"),
    "decisions_sin_evaluador": q1("SELECT COUNT(*) FROM decisions WHERE coalesce(evaluador_id,'')=''"),
    "tasks_sin_changeset": q1("SELECT COUNT(*) FROM tasks WHERE changeset_id IS NULL"),
    "criteria_sin_contraejemplo": q1("SELECT COUNT(*) FROM criteria WHERE coalesce(contraejemplo_estado,'')=''"),
    "capabilities_probation": q1("SELECT COUNT(*) FROM capabilities WHERE estado='probation'"),
    "capabilities_total": q1("SELECT COUNT(*) FROM capabilities"),
    "patterns_activos": q1("SELECT COUNT(*) FROM system_patterns WHERE estado='active'"),
    "proposals_pendientes": q1("SELECT COUNT(*) FROM pattern_proposals WHERE estado='pendiente'"),
    "meta_total": q1("SELECT COUNT(*) FROM ssot_meta"),
    "ocupaciones_vivas": q1("SELECT COUNT(*) FROM ssot_meta WHERE key LIKE 'ocupacion:%'"),
    "exceptions_total": q1("SELECT COUNT(*) FROM exception_registry"),
}
R["deudas_abiertas"] = [dict(r) for r in c.execute(
    "SELECT id, categoria, estado, dueno, plazo FROM debts WHERE estado NOT IN ('cerrada','closed') ORDER BY id")]
R["criterios_por_severidad"] = [dict(r) for r in c.execute(
    "SELECT severity, estado, COUNT(*) n FROM criteria GROUP BY 1,2")] if False else \
    [dict(r) for r in c.execute("SELECT severity, COUNT(*) n FROM criteria GROUP BY 1")]
try:
    R["criteria_cols"] = [r[1] for r in c.execute("PRAGMA table_info(criteria)")]
except Exception:
    R["criteria_cols"] = []

# ---------- D · declarado vs real
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
front_vivo = {}
for p in (TALLER / "10_Frontend").rglob("*"):
    if p.is_file() and "__pycache__" not in str(p) and "node_modules" not in str(p):
        front_vivo[str(p.relative_to(TALLER / "10_Frontend"))] = sha(p)
front_nuc = {}
for p in (NUC / "10_Frontend").rglob("*"):
    if p.is_file() and "__pycache__" not in str(p) and "node_modules" not in str(p):
        front_nuc[str(p.relative_to(NUC / "10_Frontend"))] = sha(p)
R["front_nucleo_difiere"] = sorted(k for k in set(front_vivo) | set(front_nuc)
                                   if front_vivo.get(k) != front_nuc.get(k))
vault = TALLER / "TGD_Pattern_Vault.json"
R["vault_formas"] = len(json.loads(vault.read_text(encoding="utf-8")).get("formas", [])) if vault.exists() else None
agents = (TALLER / "AGENTS.md").read_text(encoding="utf-8", errors="ignore")
mg = re.search(r"gsh:([0-9a-f]{16})", agents)
R["agents_gsh_prefijo"] = mg.group(1) if mg else None
R["gsh_vivo_prefijo"] = (vd.get("gsh") or "")[:16]
readme = (TGD / "README.md").read_text(encoding="utf-8", errors="ignore")[:600]
R["readme_ini"] = readme.replace("\n", " ")[:300]

# ---------- E · frontend rutas vs llamadas
srv = (TALLER / "10_Frontend" / "gateway" / "server.mjs").read_text(encoding="utf-8", errors="ignore")
rutas = sorted(set(re.findall(r"'(/(?:api)/[a-z0-9/_-]+)'", srv)))
llamadas = set()
for p in (TALLER / "10_Frontend" / "ui").rglob("*.mjs"):
    tx = p.read_text(encoding="utf-8", errors="ignore")
    llamadas |= set(re.findall(r"api\.(?:get|post)\('([^']+)'", tx))
    llamadas |= set(re.findall(r"fetch\('([^']+)'", tx))
R["rutas_gateway"] = rutas
R["llamadas_sin_ruta"] = sorted(x for x in llamadas if x.startswith("/api") and x not in rutas)
R["rutas_sin_llamada"] = sorted(x for x in rutas if x not in llamadas)

# ---------- F · ops y su eco en bateria
ops = sorted(set(re.findall(r'"([a-z_]+)"', textos_bateria)) & set(re.findall(r"op_([a-z_]+)\b", textos_motor.get("tgd_amend_ops.py", ""))))
R["ops_con_eco_bateria"] = len(ops)

meta_keys = [r[0] for r in c.execute("SELECT key FROM ssot_meta ORDER BY key")]
R["meta_keys"] = meta_keys
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\auditoria_calidad.json").write_text(
    json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print("validate:", R["validate_resumen"])
print("modulos:", len(mods), "| sin contrato:", R["mod_sin_contrato"])
print("headroom<15%:", [(x["modulo"], x["headroom_pct"]) for x in R["mod_headroom_bajo"]])
print("huerfanos?:", R["mod_huerfanos_posibles"])
print("nucleo difiere (motor):", R["mod_nucleo_difiere"])
print("front nucleo difiere:", R["front_nucleo_difiere"][:10], "n=", len(R["front_nucleo_difiere"]))
print("checks sin eco:", R["checks_sin_eco_bateria"])
print("nulos:", R["nulos"])
print("deudas abiertas:", len(R["deudas_abiertas"]), [d["id"] for d in R["deudas_abiertas"]])
print("vault:", R["vault_formas"], "| agents gsh:", R["agents_gsh_prefijo"], "vs vivo:", R["gsh_vivo_prefijo"])
print("llamadas sin ruta:", R["llamadas_sin_ruta"])
print("rutas sin llamada:", R["rutas_sin_llamada"])
print("meta keys n:", len(meta_keys))

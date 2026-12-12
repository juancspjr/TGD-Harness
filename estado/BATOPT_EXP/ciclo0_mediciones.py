"""Ciclo 0 del plan adaptativo de calidad: mediciones uno a uno (solo lectura).
A2 huerfanos (uso real incl. dinamico/genesis), A3 mapa modulo->casos,
B5 mapa check->casos, B7 universo check_54 completo, C2/C3 escritores de
tablas en cero, D3 uso repo-wide de rutas sin consumidor."""
import ast, json, re, sqlite3
from collections import defaultdict
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"; MOTOR = TALLER / "01_Motor_SSoT"
R = {}

def buscar_en(arboles, patron_txt):
    hits = []
    for base, dirs, files in __import__("os").walk(arboles):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "node_modules", ".git")]
        for f in files:
            if f.endswith((".py", ".mjs", ".js", ".json", ".md")):
                p = Path(base) / f
                try:
                    if patron_txt in p.read_text(encoding="utf-8", errors="ignore"):
                        hits.append(str(p.relative_to(TGD)))
                except Exception:
                    pass
    return sorted(hits)

# A2 · uno a uno
a2 = {}
for mod in ("tgd_cycle_audit", "tgd_delivery"):
    hits = buscar_en(TALLER, mod)
    a2[mod] = {"menciones": hits,
               "import_dinamico": any("importlib" in (TGD / h).read_text(encoding="utf-8", errors="ignore") and mod in (TGD / h).read_text(encoding="utf-8", errors="ignore") for h in hits if h.endswith(".py"))}
R["A2"] = a2

# A3 · mapa modulo -> casos que lo nombran + clausura de imports desde battery/validate/amend
textos = {p.name: p.read_text(encoding="utf-8", errors="ignore") for p in MOTOR.glob("*.py")}
imports = defaultdict(set)
for nombre, tx in textos.items():
    for m in re.findall(r"(?:import|from)\s+(tgd_[a-z0-9_]+)", tx):
        imports[nombre].add(m + ".py")
def clausura(semillas):
    vistos, pila = set(), list(semillas)
    while pila:
        x = pila.pop()
        if x in vistos:
            continue
        vistos.add(x)
        pila.extend(imports.get(x, ()))
    return vistos
bat = [n for n in textos if n.startswith("tgd_battery")]
cl_bat = clausura(bat + ["tgd_validate.py", "tgd_amend.py", "tgd_preflight.py"])
a3 = {}
for p in sorted(MOTOR.glob("*.py")):
    nominal = [bn for bn in bat if p.name in textos[bn]]
    a3[p.name] = {"caso_nominal": nominal, "via_clausura_bateria_validate_amend": p.name in cl_bat}
R["A3"] = a3
R["A3_sin_nada"] = [k for k, v in a3.items() if not v["caso_nominal"] and not v["via_clausura_bateria_validate_amend"]]

# B5 · checks con --solo en bateria y checks ejercidos por validate completo
solo_checks = set()
for bn in bat:
    solo_checks |= set(re.findall(r"--solo[\"' ,]+([A-Z0-9\-]+(?:,[A-Z0-9\-]+)*)", textos[bn]))
R["B5_solo_en_bateria"] = sorted(solo_checks)

# B7 · universo check_54 completo: conteo por extension en taller/ (sin instalador/nucleo duplicado? se cuenta todo y por zona)
conteo = defaultdict(int)
for ext in ("*.py", "*.mjs", "*.js"):
    for p in TALLER.rglob(ext):
        if "__pycache__" in str(p) or "node_modules" in str(p):
            continue
        zona = "instalador" if "instalador" in p.parts else ("nucleo" if "nucleo" in p.parts else "vivo")
        conteo[f"{ext}:{zona}"] += 1
R["B7_universo"] = dict(sorted(conteo.items()))

# C2/C3 · escritores de tablas en cero
escritores = {}
for t in ("capability_coverage", "checkpoint_artifacts", "cache_access"):
    escritores[t] = [n for n, tx in textos.items() if f"INSERT INTO {t}" in tx or f"INSERT OR REPLACE INTO {t}" in tx or f"INTO {t} " in tx]
R["C2 escritores"] = escritores

# D3 · rutas sin consumidor: uso repo-wide (taller vivo + nucleo + herramientas)
d3 = {}
for ruta in ("/api/files/write", "/api/files/delete", "/api/files/uploads", "/api/activity"):
    frag = ruta.split("/")[-1]
    hits = buscar_en(TALLER, frag)
    d3[ruta] = [h for h in hits if "server.mjs" not in h][:12]
R["D3"] = d3

Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\ciclo0.json").write_text(
    json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print("A2:", json.dumps(a2, ensure_ascii=False)[:700])
print("A3 sin nada:", R["A3_sin_nada"])
print("A3 nominales:", sum(1 for v in a3.values() if v["caso_nominal"]), "| via clausura:", sum(1 for v in a3.values() if v["via_clausura_bateria_validate_amend"]))
print("B5 solo:", R["B5_solo_en_bateria"])
print("B7 universo:", R["B7_universo"])
print("C2 escritores:", escritores)
print("D3:", json.dumps(d3, ensure_ascii=False)[:900])

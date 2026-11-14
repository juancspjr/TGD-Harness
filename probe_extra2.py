# -*- coding: utf-8 -*-
"""probe_extra2.py — descubrimiento read-only fase 1 (workspace raiz, NO escribe en taller)."""
import sqlite3, os, re

DB = os.path.join("taller", "02_Base_Datos", "tgd_core.db")
c = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
c.row_factory = sqlite3.Row

def q(sql, args=()):
    return [dict(r) for r in c.execute(sql, args)]

print("=== audit_findings F22-K ===")
for r in q("SELECT finding_id, objetivo, veredicto FROM audit_findings WHERE objetivo LIKE '%F22-K%' ORDER BY finding_id DESC LIMIT 25"):
    print(r["finding_id"], "|", r["objetivo"][:100], "|", r["veredicto"])

print("=== tasks F22-K ===")
for r in q("SELECT id, estado, objetivo FROM tasks WHERE objetivo LIKE '%F22-K%' OR fase LIKE 'F22-K%'"):
    print({k: str(v)[:90] for k, v in r.items()})

print("=== decisions por estado ===")
print(q("SELECT estado, COUNT(*) n FROM decisions GROUP BY estado"))

print("=== ADR-071 / ADR-072 ===")
for r in q("SELECT id, estado, fecha, title, decision_txt FROM decisions WHERE id IN ('ADR-071','ADR-072')"):
    print(r["id"], r["estado"], r["fecha"], "|", r["title"], "|", str(r["decision_txt"])[:220])

print("=== CRITERIOS: clasificacion cotejo ===")
rows = q("SELECT code, cotejo FROM criteria")
n = len(rows)
sel = [r for r in rows if r["cotejo"] and "SELECT" in r["cotejo"].upper()]
comp = [r for r in rows if r["cotejo"] and re.search(r"(>=|<=|!=|<>|=|BETWEEN|COUNT\()", r["cotejo"])]
like_pct = [r for r in rows if r["cotejo"] and "LIKE '%'" in r["cotejo"].upper()]
print("total", n, "| con SELECT:", len(sel), "| con comparador/COUNT:", len(comp), "| con LIKE '%':", len(like_pct))
print("vacuos LIKE:", [r["code"] for r in like_pct])
# cotejos que solo cuentan sin comparador o existencia sin negativo (heuristico)
vac = []
for r in rows:
    t = (r["cotejo"] or "").upper()
    if not t:
        continue
    has_cmp = bool(re.search(r"(>=|<=|!=|<>|>=|<|>|=|BETWEEN)", t))
    if re.search(r"SELECT\s+COUNT", t) and not has_cmp:
        vac.append(r["code"])
print("COUNT sin comparador:", vac)

print("=== CAPABILITIES (domain_literals CAP:) ===")
for r in q("SELECT literal, fuente FROM domain_literals WHERE literal LIKE 'CAP:%' ORDER BY literal"):
    print({k: str(v)[:70] for k, v in r.items()})

print("=== CAPABILITIES (domain_bindings like %CAP%) ===")
for r in q("SELECT clave, valor, estado FROM domain_bindings WHERE clave LIKE '%CAP%' OR clave LIKE '%EXTRACTOR%'"):
    print({k: str(v)[:70] for k, v in r.items()})

print("=== changeset_outcome por veredicto_final ===")
print(q("SELECT veredicto_final, COUNT(*) n FROM changeset_outcome GROUP BY veredicto_final"))

print("=== cotejos de los vacuos candidatos ===")
for code in ("CRIT-066-1", "CRIT-066-2", "CRIT-083-1", "CRIT-083-2", "F16-NO-FARM", "C-MULTIMEDIA_USB-MOD-10", "USO_RETROACTIVO_CONVERGENTE", "CRIT-068-1"):
    for r in q("SELECT code, cotejo FROM criteria WHERE code=?", (code,)):
        print(code, "->", (r["cotejo"] or "(NULL)")[:150])

print("=== ssot_meta: total y AGENTS_NUCLEO_ANCLA presente ===")
print(q("SELECT COUNT(*) n FROM ssot_meta"))
print(q("SELECT clave FROM ssot_meta WHERE clave='AGENTS_NUCLEO_ANCLA'"))

print("=== extractores mencionados en system_patterns (CAP) ===")
for r in q("SELECT id, categoria, nombre, estado FROM system_patterns WHERE nombre LIKE '%EXTRACTOR%' OR nombre LIKE '%extractor%'"):
    print({k: str(v)[:80] for k, v in r.items()})

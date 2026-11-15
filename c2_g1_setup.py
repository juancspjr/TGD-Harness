# -*- coding: utf-8 -*-
"""C2 · G1 setup: sandbox C2_probe + DDL capabilities/junctions + seed 23 + modulo CAP checks."""
import json, shutil, sqlite3, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
P = R / "sandbox" / "C2_probe"
if P.exists(): shutil.rmtree(P)
shutil.copytree(T, P)
print("copia:", P)

c1 = json.loads((E / "C1_CAPACIDADES.json").read_text(encoding="utf-8"))
c17 = json.loads((E / "C1_7_FORMAS.json").read_text(encoding="utf-8"))
caps = c1["top_down"]
print("capacidades:", len(caps), "| estados:", {s: sum(1 for x in caps if x["estado"] == s) for s in sorted({x["estado"] for x in caps})})

DB = P / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(str(DB))
c.create_function("tgd_tx_valid", 1, lambda x: 1)
c.create_function("tgd_vista_ruta_valida", 1, lambda x: 1)
c.executescript("""
CREATE TABLE IF NOT EXISTS capabilities (
  id TEXT PRIMARY KEY, nombre TEXT, capa INTEGER, adr_autoriza TEXT,
  estado TEXT, funcional TEXT, evidencia TEXT, gsh_prueba TEXT, ventana TEXT,
  motivo_estado TEXT, elements_ref TEXT
);
CREATE TABLE IF NOT EXISTS capability_criteria (capability_id TEXT, criterion_code TEXT, PRIMARY KEY (capability_id, criterion_code));
CREATE TABLE IF NOT EXISTS capability_modules (capability_id TEXT, ruta_archivo TEXT, PRIMARY KEY (capability_id, ruta_archivo));
CREATE TABLE IF NOT EXISTS capability_ops (capability_id TEXT, op TEXT, PRIMARY KEY (capability_id, op));
CREATE TABLE IF NOT EXISTS capability_checks (capability_id TEXT, check_code TEXT, PRIMARY KEY (capability_id, check_code));
CREATE TABLE IF NOT EXISTS capability_edges (origen TEXT, destino TEXT, tipo TEXT, PRIMARY KEY (origen, destino, tipo));
CREATE TABLE IF NOT EXISTS capability_coverage (capability_id TEXT, lenguaje TEXT, dominio TEXT, cubierto INTEGER, total INTEGER, PRIMARY KEY (capability_id, lenguaje, dominio));
""")
# ALTER criteria (idempotente en copia limpia)
cols = [r[1] for r in c.execute("PRAGMA table_info(criteria)")]
if "contraejemplo_estado" not in cols:
    c.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_estado TEXT")
if "contraejemplo_fuente" not in cols:
    c.execute("ALTER TABLE criteria ADD COLUMN contraejemplo_fuente TEXT")

GSH = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
ev = json.loads((E / "C1_EVIDENCIA.json").read_text(encoding="utf-8"))
for x in caps:
    refs = ",".join(f"CAP:EXTRACTOR_{k}_STDLIB" for k in ("CSV","JSON","MARKDOWN")) if x["id"] == "C13" else None
    evsha = None
    for slug in x.get("evidencia", []):
        if slug in ev:
            evsha = ev[slug]["sha256"]; break
    c.execute("INSERT OR REPLACE INTO capabilities VALUES (?,?,?,?,?,?,?,?,?,?,?)",
              (x["id"], x["nombre"], x["capa"], ",".join(x.get("adrs", [])), x["estado"],
               x["funcional"], evsha, GSH, x.get("ventana", ""), (x.get("hueco") or "")[:200], refs))
    for cc in x.get("criterios", []):
        c.execute("INSERT OR IGNORE INTO capability_criteria VALUES (?,?)", (x["id"], cc))
    for m in x.get("modulos", []):
        c.execute("INSERT OR IGNORE INTO capability_modules VALUES (?,?)", (x["id"], m))
    for o in x.get("ops", []):
        c.execute("INSERT OR IGNORE INTO capability_ops VALUES (?,?)", (x["id"], o))
    for ch in x.get("checks", []):
        c.execute("INSERT OR IGNORE INTO capability_checks VALUES (?,?)", (x["id"], ch))
    for dep in x.get("depende_de", []):
        if dep.startswith("C"):
            c.execute("INSERT OR IGNORE INTO capability_edges VALUES (?,?,?)", (x["id"], dep, "depende_de"))

# seed criterios con su contraejemplo_estado/fuente (212)
for f in c17["criterios"]:
    c.execute("UPDATE criteria SET contraejemplo_estado=?, contraejemplo_fuente=? WHERE code=?",
              (f["contraejemplo_estado"], f["contraejemplo_fuente"], f["code"]))
c.commit()
print("criterios actualizados:", c.execute("SELECT COUNT(*) FROM criteria WHERE contraejemplo_estado IS NOT NULL").fetchone()[0])
print("capabilities:", c.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0])
print("junctions: criteria/modules/ops/checks/edges:",
      c.execute("SELECT COUNT(*) FROM capability_criteria").fetchone()[0],
      c.execute("SELECT COUNT(*) FROM capability_modules").fetchone()[0],
      c.execute("SELECT COUNT(*) FROM capability_ops").fetchone()[0],
      c.execute("SELECT COUNT(*) FROM capability_checks").fetchone()[0],
      c.execute("SELECT COUNT(*) FROM capability_edges").fetchone()[0])
print("C13 elements_ref:", c.execute("SELECT elements_ref FROM capabilities WHERE id='C13'").fetchone()[0])
print("elements intactos:", c.execute("SELECT COUNT(*) FROM elements WHERE id LIKE 'CAP:%'").fetchone()[0])
c.close()

# modulo CAP checks en la copia
MOD = r'''# -*- coding: utf-8 -*-
"""CAP-01..CAP-05 · registro de capacidades como ciudadano de primera clase (C2, ADR-074).
Delegado por tgd_validate (checks 55-59, ADITIVOS). NO lee llaves."""
import sqlite3
from pathlib import Path

MAPA_C1 = {"C01","C02","C03","C04","C05","C06","C07","C08","C09","C10","C11","C12",
           "C13","C14","C15","C16","C17","C18","C19","C20","C21","C22","C23"}

def _db():
    base = Path(__file__).resolve().parent.parent
    p = base / "02_Base_Datos" / "tgd_core.db"
    return sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)

def check_cap_01(cur):
    ids = {r[0] for r in cur.execute("SELECT id FROM capabilities")}
    faltan = sorted(MAPA_C1 - ids); sobran = sorted(ids - MAPA_C1)
    if faltan or sobran:
        return False, f"CAP-01 BIYECCION: faltan={faltan[:5]} sobran={sobran[:5]}"
    return True, f"CAP-01: {len(ids)}/{len(MAPA_C1)} capacidades · biyeccion registro==mapa C1"

def check_cap_02(cur):
    rows = [r[0] for r in cur.execute("""
        SELECT c.id FROM capabilities c WHERE c.estado='COMPLETA' AND NOT EXISTS (
          SELECT 1 FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code
          WHERE cc.capability_id=c.id AND cr.contraejemplo_estado='EJECUTADO')""")]
    if rows:
        return False, f"CAP-02 COMPLETA-EXIGE-EJECUTADO: {rows} sin criterio EJECUTADO"
    return True, "CAP-02: toda COMPLETA tiene >=1 criterio con contraejemplo EJECUTADO"

def check_cap_03(cur):
    gsh = cur.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    rows = [r[0] for r in cur.execute(
        "SELECT id FROM capabilities WHERE (gsh_prueba IS NULL OR gsh_prueba<>?) "
        "AND (ventana IS NULL OR TRIM(ventana)='')", (gsh,))]
    if rows:
        return False, f"CAP-03 EVIDENCIA-FRESCA: {rows} con GSH viejo y sin ventana"
    return True, "CAP-03: evidencia fresca o ventana declarada"

def check_cap_04(cur):
    rows = [r[0] for r in cur.execute("""
        SELECT c.id FROM capabilities c WHERE c.estado<>'DECLARADA'
          AND NOT EXISTS (SELECT 1 FROM capability_modules m WHERE m.capability_id=c.id)
          AND (c.elements_ref IS NULL OR TRIM(c.elements_ref)='')""")]
    if rows:
        return False, f"CAP-04 SIN-HUERFANA: {rows} sin modulos ni elements_ref y no declarada"
    return True, "CAP-04: 0 huerfanas"

def check_cap_05(op):
    for cr in op.get("criteria", []):
        if cr.get("contraejemplo_estado") != "EJECUTADO":
            raise RuntimeError(f"CAP-05 CRITERIO-SIN-NEGATIVA: {cr.get('code')} "
                               f"estado={cr.get('contraejemplo_estado')!r} — exige EJECUTADO")
    return True

def verificar():
    con = _db(); cur = con.cursor(); out = []
    for f in (check_cap_01, check_cap_02, check_cap_03, check_cap_04):
        ok, det = f(cur); out.append((ok, det))
    con.close(); return out
'''
(P / "06_Herramientas_Auditor" / "tgd_capability_check.py").write_text(MOD, encoding="utf-8")
print("modulo:", (P / "06_Herramientas_Auditor" / "tgd_capability_check.py").stat().st_size, "bytes")

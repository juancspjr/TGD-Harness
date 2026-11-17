# -*- coding: utf-8 -*-
"""O5 · Denominador de PATTERN: ¿qué cuenta 196 y qué contaba 477-487? Solo lectura."""
import json, os, sys
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_common as C
import tgd_checks_v2 as V

conn = C.connect(readonly=True)
cur = conn.cursor()

def one(q, *a):
    r = cur.execute(q, a).fetchone()
    return r[0] if r else None

meta = {}
for k in ("FASE_16_PATTERNS_DESDE", "PATTERN_FORMAS_DESDE", "CAPACIDADES_SIN_NEGATIVA_DESDE"):
    meta[k] = one("SELECT value FROM ssot_meta WHERE key=?", k)

def contar(desde):
    n_cs = one("SELECT COUNT(*) FROM changesets WHERE estado='aplicado' AND id>?", desde)
    n_unidades = 0
    n_spec = 0
    n_ops = 0
    for (spec_s,) in cur.execute(
            "SELECT s.spec_json FROM changesets c JOIN changeset_spec s ON s.changeset_id=c.id "
            "WHERE c.estado='aplicado' AND c.id>? ORDER BY c.id", (desde,)).fetchall():
        try:
            spec = json.loads(spec_s)
        except ValueError:
            continue
        n_spec += 1
        n_ops += sum(1 for op in spec.get("operations", []) if isinstance(op, dict))
    return {"changesets": n_cs, "sobres": n_spec, "ops": n_ops, "unidades": n_spec + n_ops}

formas = cur.execute("SELECT operation_type, COUNT(*) FROM system_patterns "
                     "WHERE estado='active' AND pattern_type='operation' "
                     "AND operation_type IS NOT NULL GROUP BY operation_type").fetchall()
tipos = {r[0] for r in formas}

def contar_con_forma(desde):
    n = 0
    for (spec_s,) in cur.execute(
            "SELECT s.spec_json FROM changesets c JOIN changeset_spec s ON s.changeset_id=c.id "
            "WHERE c.estado='aplicado' AND c.id>? ORDER BY c.id", (desde,)).fetchall():
        try:
            spec = json.loads(spec_s)
        except ValueError:
            continue
        if "spec" in tipos:
            n += 1
        n += sum(1 for op in spec.get("operations", [])
                 if isinstance(op, dict) and op.get("op") in tipos)
    return n

ok, det = V.check_pattern_conformance(cur)
res = {
    "meta": meta,
    "desde_319": contar(319),
    "desde_fase16": contar(int(meta["FASE_16_PATTERNS_DESDE"])) if str(meta["FASE_16_PATTERNS_DESDE"]).isdigit() else None,
    "formas_por_tipo": dict(formas), "n_formas": len(formas),
    "con_forma_desde_319": contar_con_forma(319),
    "check": {"ok": bool(ok), "detalle": det},
}
print(json.dumps(res, ensure_ascii=False, indent=1))
(Path(r"C:\Users\juancarlos\TGD\estado") / "O5_PATTERN_DENOM.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
conn.close()

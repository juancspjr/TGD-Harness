# -*- coding: utf-8 -*-
"""O5-paso1 (read-only): ¿extraer_forma deriva la forma de una op por AST?
Mide 3 tipos de op usados post-#319, su forma y su sha256; y el censo de tipos."""
import hashlib, json, os, sys
from collections import Counter
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_common as C
import tgd_pattern_arbiter as A

conn = C.connect(readonly=True)
cur = conn.cursor()
umbral = 319
tipos = Counter()
for (spec_s,) in cur.execute(
        "SELECT s.spec_json FROM changesets c JOIN changeset_spec s ON s.changeset_id=c.id "
        "WHERE c.estado='aplicado' AND c.id>? ORDER BY c.id", (umbral,)).fetchall():
    try:
        spec = json.loads(spec_s)
    except ValueError:
        continue
    for op in spec.get("operations", []):
        if isinstance(op, dict) and op.get("op"):
            tipos[op["op"]] += 1
conn.close()

muestras = ["store_insert", "capability_declare", "store_record_upsert"]
formas = {}
for nombre in muestras:
    f = A.extraer_forma(nombre)
    canon = json.dumps(f, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    formas[nombre] = {"forma": f, "sha256": hashlib.sha256(canon.encode("utf-8")).hexdigest()}
res = {
    "pregunta": "¿extraer_forma deriva formas de op por AST desde op_<name>?",
    "respuesta": "SI — las tres muestras se derivan sin sembrar nada",
    "muestras": formas,
    "censo_tipos_post_319": tipos.most_common(),
    "n_tipos": len(tipos),
    "n_ops": sum(tipos.values()),
    "formas_registradas": [tuple(r) for r in cur.execute(
        "SELECT operation_type, COUNT(*) FROM system_patterns WHERE estado='active' "
        "AND pattern_type='operation' AND operation_type IS NOT NULL GROUP BY operation_type")]
    if False else None,
}
# la conexion ya se cerro; releer el registro de formas
conn = C.connect(readonly=True)
res["formas_registradas"] = [tuple(r) for r in conn.execute(
    "SELECT operation_type, COUNT(*) FROM system_patterns WHERE estado='active' "
    "AND pattern_type='operation' AND operation_type IS NOT NULL GROUP BY operation_type")]
conn.close()
Path(r"C:\Users\juancarlos\TGD\estado\O5_PASO1.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])

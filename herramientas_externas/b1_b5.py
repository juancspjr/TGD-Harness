# -*- coding: utf-8 -*-
"""B1 · medido con modulos CONTRATADOS (no cualquier nodo) + H5 inventario ADR-069."""
import json, re, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
contratados = {r[0].split("/")[-1].split("\\")[-1] for r in x.execute("SELECT ruta_archivo FROM contracts")}
rows = x.execute("SELECT cs.changeset_id, cs.spec_json FROM changeset_spec cs "
                 "JOIN changesets c ON c.id=cs.changeset_id WHERE c.estado='aplicado' AND cs.changeset_id>319").fetchall()
x.close()
con_mods = sin_proof = 0
for i, s in rows:
    try:
        d = json.loads(s)
    except Exception:
        continue
    imp = d.get("impacto") or {}
    mods = {m for m in list(imp.get("nodos", [])) + list(imp.get("no_visibles", [])) if m in contratados}
    if mods:
        con_mods += 1
        if not isinstance(d.get("battery_proof"), dict):
            sin_proof += 1
print("post-319 con modulos CONTRATADOS:", con_mods, "| sin proof:", sin_proof)

# H5 · rastros ADR-069 en el motor
hits = []
for p in sorted((T / "01_Motor_SSoT").glob("*.py")):
    for n, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if "ADR-069" in l or "069" in l and "ADR" in l:
            hits.append((p.name, n, l.strip()[:120]))
print("rastros ADR-069:", len(hits))
for h in hits:
    print("  ", h)
(R / "estado" / "B1_B5.json").write_text(json.dumps(
    {"post319_contratados": con_mods, "sin_proof": sin_proof, "adr069": hits}, ensure_ascii=False, indent=1),
    encoding="utf-8")

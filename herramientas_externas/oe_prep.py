# -*- coding: utf-8 -*-
"""O-E · sandbox: el arbitro hereda fase y ancla (constructor) y deja de declarar contract_sync.
No se toca el juez: se le quita la causa que lo hacia fallar."""
import shutil, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "OE_FIX"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

A = D / "01_Motor_SSoT" / "tgd_pattern_arbiter.py"
s = A.read_text(encoding="utf-8")

# (1) el arbitro no muta modulos: no declara contract_sync (causa del ADV falso)
old_cs = '''    return {"spec_version": "1.0", "expect_hash": _gsh(), "motivo": motivo,
            "operations": [op], "contract_sync": True}'''
new_cs = '''    return {"spec_version": "1.0", "expect_hash": _gsh(), "motivo": motivo,
            "operations": [op]}'''
assert old_cs in s, "no se encontro contract_sync de _spec_patron"
s = s.replace(old_cs, new_cs, 1)

# (2) la puerta del arbitro hereda fase y ancla (constructor compartido)
old_pp = '''    return tgd_amend.aplicar_spec(spec)'''
new_pp = '''    import tgd_spec_gob as _G
    _raiz = os.path.dirname(C.BASE_DIR)
    try:
        _fase = _G.fase_heredada(_raiz)
    except Exception as exc:
        raise RuntimeError(f"ARBITER_SIN_FASE: {exc}") from exc
    if _fase == "SIN-FASE":
        raise RuntimeError("ARBITER_SIN_FASE: el ultimo changeset no declara fase — "
                           "el arbitro no crea eslabones SIN-FASE")
    spec = dict(spec)
    spec["motivo"] = f"{_fase} · {spec.get('motivo', '')}"
    _nid = C.connect(readonly=True).execute(
        "SELECT COALESCE(MAX(id),0)+1 FROM changesets").fetchone()[0]
    spec["operations"] = list(spec.get("operations", [])) + [{"op": "task_upsert", "tareas": [{
        "id": f"ARBITER-{_nid}", "fase": _fase, "objetivo": "arbitraje de formas (arbiter)",
        "estado": "completada", "prioridad": 3, "changeset_id": _nid,
        "evidencia": "tgd_pattern_arbiter"}]}]
    return tgd_amend.aplicar_spec(spec)'''
assert old_pp in s, "no se encontro aplicar_spec"
s = s.replace(old_pp, new_pp, 1)
A.write_text(s, encoding="utf-8")
print("arbiter:", A.stat().st_size, "B | contract_sync fuera:", "contract_sync" not in new_cs,
      "| hereda fase:", "ARBITER_SIN_FASE" in s)

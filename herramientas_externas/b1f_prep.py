# -*- coding: utf-8 -*-
"""B1_FINAL · copia limpia con O-E + B1 (parches) y bateria fresca de ESTE lote."""
import shutil, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B1_FINAL"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

# --- O-E: helper con contract_sync
H = D / "01_Motor_SSoT" / "tgd_spec_gob.py"
h = H.read_text(encoding="utf-8")
h = h.replace("def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None):",
              "def construir(root, motivo, operaciones, fase=None, prueba=None, ancla=True, id_tarea=None, "
              "contract_sync=False):")
h = h.replace('    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops}',
              '    spec = {"spec_version": "1.0", "expect_hash": gsh, "motivo": motivo_full, "operations": ops}\n'
              '    if contract_sync:\n        spec["contract_sync"] = True')
H.write_text(h, encoding="utf-8")

A = D / "01_Motor_SSoT" / "tgd_pattern_arbiter.py"
s = A.read_text(encoding="utf-8")
# --- O-E: sin contract_sync + fase y ancla en _por_puerta
s = s.replace('''    return {"spec_version": "1.0", "expect_hash": _gsh(), "motivo": motivo,
            "operations": [op], "contract_sync": True}''',
              '''    return {"spec_version": "1.0", "expect_hash": _gsh(), "motivo": motivo,
            "operations": [op]}''', 1)
s = s.replace("    return tgd_amend.aplicar_spec(spec)",
              '''    import tgd_spec_gob as _G
    _raiz = os.path.dirname(C.BASE_DIR)
    try:
        _fase = _G.fase_heredada(_raiz)
    except Exception as exc:
        raise RuntimeError(f"ARBITER_SIN_FASE: {exc}") from exc
    if _fase == "SIN-FASE":
        raise RuntimeError("ARBITER_SIN_FASE: el ultimo changeset no declara fase")
    spec = dict(spec)
    spec["motivo"] = f"{_fase} · {spec.get('motivo', '')}"
    _c = C.connect(readonly=True)
    try:
        _nid = _c.execute("SELECT COALESCE(MAX(id),0)+1 FROM changesets").fetchone()[0]
    finally:
        _c.close()
    spec["operations"] = list(spec.get("operations", [])) + [{"op": "task_upsert", "tareas": [{
        "id": f"ARBITER-{_nid}", "fase": _fase, "objetivo": "arbitraje de formas (arbiter)",
        "estado": "completada", "prioridad": 3, "changeset_id": _nid,
        "evidencia": "tgd_pattern_arbiter"}]}]
    return tgd_amend.aplicar_spec(spec)''', 1)
# --- B1: ventana de la referencia
s = s.replace("    umbral = int(fila[0])\n    problemas = []",
              "    umbral = int(fila[0])\n"
              "    _fd = cur.execute(\"SELECT value FROM ssot_meta WHERE key='PATTERN_FORMAS_DESDE'\").fetchone()\n"
              "    _desde = int(str(_fd[0]).lstrip('#')) if _fd and str(_fd[0]).lstrip('#').isdigit() else umbral\n"
              "    umbral = max(umbral, _desde)  # la referencia tambien tiene ventana (B1)\n"
              "    problemas = []", 1)
# --- B1: condicionalidad (contratados declarados OR drift real)
s = s.replace("    n_ops = 0\n    n_unidades = 0",
              "    import os as _os\n"
              "    from tgd_contract_scan import ast_sha256 as _ast\n"
              "    _contratados = {_os.path.basename(r[0]) for r in cur.execute(\"SELECT ruta_archivo FROM contracts\")}\n"
              "    _drift = False\n"
              "    for _ruta, _h in cur.execute(\"SELECT ruta_archivo, hash_codigo FROM contracts\"):\n"
              "        _p = _os.path.join(C.BASE_DIR, _os.path.basename(_ruta))\n"
              "        if _os.path.isfile(_p) and _ast(_p) != _h:\n"
              "            _drift = True\n"
              "            break\n"
              "    n_ops = 0\n    n_unidades = 0", 1)
s = s.replace("            for pid, shape in mapa[otype]:\n                nl, dv, fa = _comparar(op, otype, shape)",
              "            for pid, shape in mapa[otype]:\n"
              "                _sh = shape\n"
              "                if otype == \"spec\":\n"
              "                    _imp = spec.get(\"impacto\") or {}\n"
              "                    _mods = {x for x in list(_imp.get(\"nodos\", [])) + list(_imp.get(\"no_visibles\", []))\n"
              "                             if x in _contratados}\n"
              "                    if not _mods and not _drift:\n"
              "                        _req = [c for c in shape.get(\"requeridos\", []) if c != \"battery_proof\"]\n"
              "                        _opt = sorted(set(shape.get(\"opcionales\", [])) |\n"
              "                                      ({\"battery_proof\"} if \"battery_proof\" in shape.get(\"requeridos\", []) else set()))\n"
              "                        _sh = {\"requeridos\": _req, \"opcionales\": _opt, \"subcampos\": shape.get(\"subcampos\", {})}\n"
              "                nl, dv, fa = _comparar(op, otype, _sh)", 1)
A.write_text(s, encoding="utf-8")
print("B1_FINAL listo | arbiter", A.stat().st_size, "B | helper", H.stat().st_size, "B")

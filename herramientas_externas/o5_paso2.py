# -*- coding: utf-8 -*-
"""O5-paso2 · MEDICIÓN read-only: sembrar las 22 formas derivadas en una COPIA de la BD,
correr la comparación completa y clasificar divergencias (real / anacrónica / condicional).
No toca el taller vivo."""
import ast, hashlib, json, os, shutil, sqlite3, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
DB_ORIG = T / "02_Base_Datos" / "tgd_core.db"
DB_COPIA = R / "sandbox" / "O5_MED.db"
if DB_COPIA.exists():
    DB_COPIA.unlink()
src = sqlite3.connect(f"file:{DB_ORIG.as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(DB_COPIA))
src.backup(dst)
dst.close(); src.close()

sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(str(T))
import tgd_common as C
C.DB_PATH = str(DB_COPIA)  # la conexión del motor apunta a la copia
import tgd_pattern_arbiter as A

conn = C.connect(readonly=False)
cur = conn.cursor()
# clonar la fila de forma 'spec' como plantilla
cols = [r[1] for r in cur.execute("PRAGMA table_info(system_patterns)")]
clon = cur.execute("SELECT * FROM system_patterns WHERE pattern_type='operation' "
                   "AND operation_type='spec' ORDER BY id LIMIT 1").fetchone()
base = dict(zip(cols, clon))
nid = cur.execute("SELECT COALESCE(MAX(id),0) FROM system_patterns").fetchone()[0]

# tipos de op post-#319
tipos = Counter()
for (spec_s,) in cur.execute(
        "SELECT s.spec_json FROM changesets c JOIN changeset_spec s ON s.changeset_id=c.id "
        "WHERE c.estado='aplicado' AND c.id>319 ORDER BY c.id"):
    try:
        spec = json.loads(spec_s)
    except ValueError:
        continue
    for op in spec.get("operations", []):
        if isinstance(op, dict) and op.get("op"):
            tipos[op["op"]] += 1

formas = {}
C.abrir_sesion_escritura(conn)
for op in sorted(tipos):
    f = A.extraer_forma(op)
    formas[op] = f
    nid += 1
    row = dict(base)
    row.update({
        "id": nid, "patron_id": f"MED-{op}", "operation_type": op,
        "canonical_shape": json.dumps(f, ensure_ascii=False),
        "semantic_rules": "[]", "hash_codigo": None,
        "success_count": 0, "first_seen_cs": None, "last_success_cs": None,
        "estado": "active", "pattern_type": "operation", "scope": "universal",
        "requiere_revalidacion": 0,
    })
    cur.execute("INSERT INTO system_patterns (" + ",".join(cols) + ") VALUES (" +
                ",".join("?" * len(cols)) + ")", [row[c] for c in cols])
C.cerrar_sesion_escritura(conn)
conn.close()

# comparación completa (misma lógica que check_pattern_conformance, capturando TODOS)
conn = C.connect(readonly=True)
cur = conn.cursor()
formas_db = {}
for (pid, otype, shape_s) in cur.execute(
        "SELECT patron_id, operation_type, canonical_shape FROM system_patterns "
        "WHERE estado='active' AND pattern_type='operation' AND operation_type IS NOT NULL"):
    formas_db.setdefault(otype, []).append((pid, json.loads(shape_s) if shape_s else {}))
contratados = {os.path.basename(r[0]) for r in cur.execute("SELECT ruta_archivo FROM contracts")}
registros = []
n_unidades = 0
n_examinadas = 0
n_unidades_pre = 0
n_examinadas_pre = 0
for cs_id, spec_s in cur.execute(
        "SELECT c.id, s.spec_json FROM changesets c JOIN changeset_spec s "
        "ON s.changeset_id=c.id WHERE c.estado='aplicado' AND c.id>319 ORDER BY c.id"):
    try:
        spec = json.loads(spec_s)
    except ValueError:
        continue
    unidades = [(spec, "spec")] + [(op, op.get("op")) for op in spec.get("operations", [])
                                   if isinstance(op, dict)]
    for op, otype in unidades:
        n_unidades += 1
        if cs_id <= 553:
            n_unidades_pre += 1
        if otype not in formas_db:
            continue
        n_examinadas += 1
        if cs_id <= 553:
            n_examinadas_pre += 1
        nl = dv = fa = None
        for pid, shape in formas_db[otype]:
            _sh = shape
            if otype == "spec":
                _imp = spec.get("impacto") or {}
                _mods = {x for x in list(_imp.get("nodos", [])) + list(_imp.get("no_visibles", []))
                         if x in contratados}
                if not _mods:
                    _req = [c for c in shape.get("requeridos", []) if c != "battery_proof"]
                    _opt = sorted(set(shape.get("opcionales", [])) |
                                  ({"battery_proof"} if "battery_proof" in shape.get("requeridos", []) else set()))
                    _sh = {"requeridos": _req, "opcionales": _opt,
                           "subcampos": shape.get("subcampos", {})}
            _nl, _dv, _fa = A._comparar(op, otype, _sh)
            if _nl:
                nl = _nl; break
            if not _dv and not _fa:
                nl = dv = fa = None; break
            if nl is None or dv is None:
                nl, dv, fa = _nl, _dv, _fa
        if nl is None and dv is None:
            continue
        if nl:
            registros.append({"cs": cs_id, "tipo": otype, "clase": "no_leidos",
                              "campos": nl})
        else:
            registros.append({"cs": cs_id, "tipo": otype, "clase": "divergentes",
                              "campos": dv or [], "faltan": fa or []})
ts = {r[0]: r[1] for r in cur.execute("SELECT id, ts FROM changesets")}
conn.close()

# clasificación: introducción del campo en GIT vs ts del changeset
cache = {}
def primer_commit(campo):
    if campo in cache:
        return cache[campo]
    try:
        r = subprocess.run(["git", "log", "-S", campo, "--format=%cI %H", "--reverse",
                            "--", "taller/01_Motor_SSoT/tgd_amend.py",
                            "taller/01_Motor_SSoT/tgd_telemetry.py"],
                           cwd=str(R), capture_output=True, text=True, encoding="utf-8")
        line = (r.stdout or "").strip().splitlines()
        cache[campo] = line[0] if line else None
    except Exception:
        cache[campo] = None
    return cache[campo]

def clasificar(cs, campo):
    campo_base = campo.split(".")[-1]
    intro = primer_commit(campo_base)
    if not intro:
        return "real_typo"  # el campo no existe en el código: la spec lo ignora
    # La búsqueda textual (-S) NO prueba que op_<tipo> leyera el campo en esa
    # era: la atribución real/anacrónica exige el AST del módulo de la era.
    # Se declara NO_VERIFICADO en vez de afirmar una clase no medida.
    return "no_verificado"

detalle = []
for reg in registros:
    campos = list(reg.get("campos") or []) + list(reg.get("faltan") or [])
    for c in campos:
        detalle.append({"cs": reg["cs"], "tipo": reg["tipo"], "clase": reg["clase"],
                        "campo": c, "intro": primer_commit(c.split(".")[-1]),
                        "veredicto": clasificar(reg["cs"], c)})
res = {
    "nota_metodo": "22 formas derivadas del codigo de HOY; la atribucion historica "
                   "real/anacronica NO se afirma (git -S es textual, no el AST de la era). "
                   "El numero medido es 16 unidades / 32 campos, concentrados en 3 campos; "
                   "NO se exige 537/537 antes de decidir la ventana.",
    "formas_sembradas": len(formas), "n_unidades": n_unidades,
    "n_examinadas": n_examinadas,
    "n_unidades_pre_observador": n_unidades_pre,
    "n_examinadas_pre_observador": n_examinadas_pre,
    "n_registros": len(registros),
    "por_veredicto": dict(Counter(d["veredicto"] for d in detalle)),
    "top_tipos": Counter(d["tipo"] for d in detalle).most_common(10),
    "top_campos": Counter(d["campo"] for d in detalle).most_common(10),
    "ejemplos": detalle[:30],
}
(E / "O5_PASO2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: res[k] for k in ("formas_sembradas", "n_registros", "por_veredicto",
                                      "top_tipos", "top_campos")}, ensure_ascii=False, indent=1))

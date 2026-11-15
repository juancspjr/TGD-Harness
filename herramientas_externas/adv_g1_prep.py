# -*- coding: utf-8 -*-
"""ADV · G1-prep: sandbox del fix (copia durable) + check 60 + registro + archivo de datos."""
import shutil, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "ADV_fix"

if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

CHECK = '''
# ── ADV (ADR-075) · check 60: la prueba de bateria se enlaza al ESTADO del changeset ──
ADV_UMBRAL_KEY = "ADV_UMBRAL"


def _adv_umbral(cur):
    """Ventana de exigibilidad: el changeset que instala la ley (meta ADV_UMBRAL).
    Sin fila o ilegible = 0 (fail-closed: se exige a todo el diario)."""
    r = cur.execute("SELECT value FROM ssot_meta WHERE key=?", (ADV_UMBRAL_KEY,)).fetchone()
    try:
        return int(str(r[0]).lstrip("#")) if r and r[0] else 0
    except (TypeError, ValueError):
        return 0


def check_adv_por_changeset(cur):
    """60 · ADV-POR-CHANGESET (enmienda de ADR-051, cierra DEUDA-ADVERSARIAL-COBERTURA):
    la bateria no se acredita por EXISTENCIA historica, se enlaza al ESTADO del
    changeset que aterriza la mutacion. (i) DRIFT VIVO: si el AST de un modulo
    contratado difiere de su ancla, solo lo cubre un changeset aplicado
    post-ventana que lo declare Y no haya re-anclado (sin contract_sync) Y
    traiga battery_proof enlazado al estado; si el ultimo declarante re-anclo,
    el archivo se muto DESPUES del gate → ROJO nombrándolo. (ii) PRUEBA
    ENLAZADA: todo changeset aplicado >= ADV_UMBRAL que declara modulos
    contratados exige battery_proof con gsh == state_hash_before (o
    changeset_id == cid), log bajo 04_Evidencia_Correcciones con [CONFORME] y
    hallazgo tipo 'test' que lo cite. La historia queda exenta por ventana
    declarada (precedente FASE_16_PATTERNS_DESDE): 29 changesets pre-ley con
    0/29 proofs enlazados; exigirlo retroactivo seria ROJO de 29/29."""
    import json as _j
    import os as _os
    from tgd_contract_scan import ast_sha256 as _ast
    motor = _os.path.dirname(_os.path.abspath(__file__))
    umbral = _adv_umbral(cur)
    contratados = {}
    for ruta, ancla in cur.execute("SELECT ruta_archivo, hash_codigo FROM contracts"):
        base = _os.path.basename(ruta)
        p = _os.path.join(motor, base)
        if _os.path.isfile(p):
            contratados[base] = (p, ancla, _ast(p))
    decl, proof, sincronizo = {}, {}, set()
    for cid, sj in cur.execute("SELECT changeset_id, spec_json FROM changeset_spec"):
        try:
            s = _j.loads(sj)
        except (TypeError, ValueError):
            continue
        imp = s.get("impacto") or {}
        mods = {x for x in list(imp.get("nodos", [])) + list(imp.get("no_visibles", []))
                if x in contratados}
        if mods:
            decl[cid] = mods
        bp = s.get("battery_proof")
        if isinstance(bp, dict):
            proof[cid] = bp
        if s.get("contract_sync") or any(isinstance(o, dict) and o.get("op") == "contract_sync"
                                         for o in s.get("operations", [])):
            sincronizo.add(cid)
    aplicados = {cid: shb for cid, shb in cur.execute(
        "SELECT id, state_hash_before FROM changesets WHERE estado='aplicado'")}
    problemas = []
    # (i) drift vivo sin declaracion post-ventana que lo cubra sin re-anclar
    for base, (p, ancla, vivo) in sorted(contratados.items()):
        if vivo == ancla:
            continue
        declarantes = sorted(cid for cid, m in decl.items() if base in m and cid in aplicados)
        cubre = None
        for cid in declarantes:
            bp = proof.get(cid) or {}
            if cid >= umbral and cid not in sincronizo and (
                    bp.get("gsh") == aplicados[cid] or bp.get("changeset_id") == cid):
                cubre = cid
        if cubre is None:
            ult = declarantes[-1] if declarantes else None
            cola = ""
            if ult is not None:
                cola = (f"; ultima declaracion post-{umbral}: #{ult}"
                        + (" (re-anclo contratos: el archivo se muto DESPUES del gate)" if ult in sincronizo
                           else " (sin enlace battery_proof↔estado)"))
            problemas.append(f"ADV_DRIFT_SIN_DECLARACION: {base} difiere de su ancla AST{cola}")
    # (ii) prueba enlazada al estado, por changeset
    for cid, mods in sorted(decl.items()):
        if cid not in aplicados or cid < umbral:
            continue
        bp = proof.get(cid)
        if not isinstance(bp, dict):
            problemas.append(f"ADV_PROOF_AUSENTE: #{cid} declara {len(mods)} modulo(s) sin battery_proof")
            continue
        if not (bp.get("gsh") == aplicados[cid] or bp.get("changeset_id") == cid):
            problemas.append(f"ADV_PROOF_SIN_ESTADO: battery_proof de #{cid} no se enlaza al estado "
                             f"(gsh={str(bp.get('gsh'))[:12]} != state_hash_before={str(aplicados[cid])[:12]})")
            continue
        log = _os.path.basename(str(bp.get("log", "")))
        p_log = _os.path.join(motor, "..", "04_Evidencia_Correcciones", log)
        if not log or not _os.path.isfile(p_log):
            problemas.append(f"ADV_PROOF_LOG_AUSENTE: #{cid} cita '{log}' que no existe")
            continue
        if "[CONFORME]" not in open(p_log, encoding="utf-8", errors="ignore").read():
            problemas.append(f"ADV_PROOF_SIN_CONFORMIDAD: #{cid} log '{log}' sin [CONFORME]")
            continue
        n = cur.execute("SELECT COUNT(*) FROM audit_findings WHERE tipo='test' AND "
                        "(objetivo LIKE ? OR hipotesis LIKE ? OR resultado LIKE ? OR comando LIKE ?)",
                        (f"%#{cid}%",) * 4).fetchone()[0]
        if n < 1:
            problemas.append(f"ADV_SIN_HALLAZGO: #{cid} con prueba enlazada pero sin hallazgo 'test'")
    if problemas:
        return False, "ADV-POR-CHANGESET: " + "; ".join(problemas[:6])
    en_ventana = len([c for c in decl if c in aplicados and c >= umbral])
    return True, (f"ADV-POR-CHANGESET: ventana #{umbral} — {en_ventana} changeset(s) con prueba "
                  f"enlazada al estado, 0 drift sin declarar ({len(contratados)} contratos)")


CHECKS_ADV = [
    ("ADV-POR-CHANGESET",
     "60 · ADV-POR-CHANGESET: la bateria se enlaza al ESTADO del changeset (gsh==state_hash_before) "
     "y todo drift vivo exige declaracion post-ventana sin re-anclar; cierra DEUDA-ADVERSARIAL-COBERTURA (ADR-075)",
     check_adv_por_changeset),
]
'''

p = S / "01_Motor_SSoT" / "tgd_diagnostic_check.py"
s = p.read_text(encoding="utf-8")
assert "check_adv_por_changeset" not in s
p.write_text(s.rstrip() + "\n" + CHECK, encoding="utf-8")
print("diagnostic_check parcheado:", p.stat().st_size, "B")

v = S / "01_Motor_SSoT" / "tgd_validate.py"
sv = v.read_text(encoding="utf-8")
old = "CHECKS.extend(tgd_diagnostic_check.CHECKS_CAP)"
assert old in sv and "CHECKS_ADV" not in sv
v.write_text(sv.replace(old, old + "\nCHECKS.extend(tgd_diagnostic_check.CHECKS_ADV)", 1), encoding="utf-8")
print("validate parcheado:", v.stat().st_size, "B")

# archivo de datos: el criterio nace con su contraejemplo EJECUTADO (N1)
import hashlib, json
data = {"criterios_estado": {"CRIT-075-1": ["EJECUTADO", "N1 (ADV_G1)"]},
        "nota": "ADV: el criterio nuevo entra con su negativa ejecutada (N1: mutacion sin bateria propia)"}
raw = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
(S / "02_Base_Datos" / "CRITERIOS_ADV.json").write_bytes(raw)
print("CRITERIOS_ADV.json:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest())

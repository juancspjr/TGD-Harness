# -*- coding: utf-8 -*-
"""O1 · guarda de 3 lados + ancla ENCADENADA (changesets.state_hash_after) + ausencia fail-closed."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "OB4"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
P = D / "01_Motor_SSoT" / "tgd_battery.py"
s = P.read_text(encoding="utf-8")
i = s.find("def _copia():")
j = s.find("\n\ndef _aborta(", i)
assert i > 0 and j > i
NUEVO = '''_SNAP = []


def _gsh_recalculado(raiz):
    """state_hash RECALCULADO desde la base, en subproceso (no contamina sys.modules)."""
    r = subprocess.run([sys.executable, "-B", "-c",
                        "import sys; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C; "
                        "c = C.connect(readonly=True); print(C.state_hash(c))"],
                       cwd=raiz, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None
    out = (r.stdout or "").strip()
    return out.splitlines()[-1] if out else None


def _anclas(raiz):
    """(g_meta, g_cadena, artefactos) — el ancla es la CADENA de changesets (event sourcing),
    no un JSON suelto: editarla exige pasar por la puerta y H02 la recalcula."""
    import sqlite3 as _s3
    p = os.path.join(raiz, "02_Base_Datos", "tgd_core.db")
    if not os.path.isfile(p):
        return None, None, []
    c = _s3.connect("file:" + p.replace("\\\\", "/") + "?mode=ro", uri=True)
    try:
        try:
            g_meta = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()
            g_meta = g_meta[0] if g_meta else None
        except Exception:
            g_meta = None
        try:
            row = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                            "ORDER BY id DESC LIMIT 1").fetchone()
            g_cad = row[0] if row else None
        except Exception:
            g_cad = None
        try:
            arts = [r[0] for r in c.execute("SELECT id FROM stores WHERE id LIKE 'cap:%'")]
        except Exception:
            arts = []
        return g_meta, g_cad, arts
    finally:
        c.close()


def _snapshot_raiz():
    if _SNAP:
        return _SNAP[0]
    g_meta, g_cad, arts = _anclas(RAIZ)
    # LADO AUSENCIA (fail-closed): sin ancla encadenada NO se vigila "a medias"
    if not g_meta or not g_cad:
        raise RuntimeError("FIXTURE_SIN_ANCLA: la base no declara GSH ni cadena de changesets "
                           "— sin ancla no hay medicion confiable (fail-closed)")
    d = tempfile.mkdtemp(prefix="tgd_snap_")
    dst = os.path.join(d, "taller")
    shutil.copytree(RAIZ, dst, ignore=_ignorar_copias)
    _snapshot_db(RAIZ, dst)
    g_recalc = _gsh_recalculado(dst)
    # LADO BASE SUCIA: la BD contiene cambios que la cadena no registra
    if g_recalc != g_cad:
        raise RuntimeError(f"FIXTURE_BASE_SUCIA: recalculado {str(g_recalc)[:16]} != cadena {g_cad[:16]} "
                           f"· artefactos cap:* en stores: {arts[:3]} ({len(arts)})")
    # LADO PUBLICACION ATRASADA: la cadena avanzo y el meta no (o al reves)
    if g_meta != g_cad:
        raise RuntimeError(f"PUBLICACION_ATRASADA: ssot_meta {g_meta[:16]} != cadena {g_cad[:16]} "
                           "— el estado publicado no es el de la cadena")
    _SNAP.append(dst)
    return dst


def _copia():
    base = _snapshot_raiz()
    tmp = tempfile.mkdtemp(prefix="tgd_adversarial_")
    copia = os.path.join(tmp, "TGD_Audit_Package")
    shutil.copytree(base, copia, ignore=_ignorar_copias)
    g0, g1 = _gsh_db(base), _gsh_db(copia)
    if g0 and g1 and g0 != g1:
        raise RuntimeError(f"FIXTURE_BASE_INCONSISTENTE: la copia nace con GSH {g1[:16]} != base {g0[:16]}")
    return tmp, copia'''
P.write_text(s[:i] + NUEVO + s[j:], encoding="utf-8")
print("guarda 3 lados escrita | bytes:", P.stat().st_size)

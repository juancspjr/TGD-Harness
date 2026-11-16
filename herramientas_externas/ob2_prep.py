# -*- coding: utf-8 -*-
"""O-B' · base anclada al MANIFIESTO FIRMADO con GSH RECALCULADO en subproceso.
Dos lados: inmutable (artefacto -> suma distinta) y fresco (estado != firmado -> ROJO)."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "OB2"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
P = D / "01_Motor_SSoT" / "tgd_battery.py"
s = P.read_text(encoding="utf-8")
OLD = '''    g0, g1 = _gsh_db(RAIZ), _gsh_db(copia)
    if g0 and g1 and g0 != g1:
        raise RuntimeError(f"FIXTURE_BASE_INCONSISTENTE: la copia nace con GSH {g1[:16]} != base {g0[:16]} "
                           "— el fixture no corre sobre estado ajeno")'''
NEW = '''    g0, g1 = _gsh_db(RAIZ), _gsh_db(copia)
    if g0 and g1 and g0 != g1:
        raise RuntimeError(f"FIXTURE_BASE_INCONSISTENTE: la copia nace con GSH {g1[:16]} != base {g0[:16]} "
                           "— el fixture no corre sobre estado ajeno")
    # O-B' (ADR-087): la base se ancla al MANIFIESTO FIRMADO y el GSH se RECALCULA
    # desde la base (subproceso: sin contaminar sys.modules). Comparar meta contra
    # meta no detecta suciedad; recalcular contra lo firmado si.
    _g_recalc = _gsh_recalculado(RAIZ)
    _man = os.path.join(RAIZ, "02_Base_Datos", "STATE_MANIFEST.json")
    _g_firmado = None
    if os.path.isfile(_man):
        try:
            with open(_man, encoding="utf-8") as _f:
                _g_firmado = (_json.load(_f).get("anclajes", {}).get("ssot_meta", {}) or {}).get("gsh")
        except (OSError, ValueError):
            _g_firmado = None
    if _g_recalc and _g_firmado and _g_recalc != _g_firmado:
        import sqlite3 as _s3
        _c = _s3.connect("file:" + os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db").replace("\\\\", "/") + "?mode=ro", uri=True)
        try:
            _art = _c.execute("SELECT COUNT(*) FROM stores WHERE id LIKE 'cap:%'").fetchone()[0]
        except Exception:
            _art = -1
        finally:
            _c.close()
        raise RuntimeError(
            f"FIXTURE_BASE_NO_ANCLADA: GSH recalculado {_g_recalc[:16]} != firmado {_g_firmado[:16]} "
            f"· artefactos cap:* en stores: {_art} — base sucia o publicacion atrasada")


def _gsh_recalculado(raiz):
    """state_hash RECALCULADO desde la base, en subproceso (no contamina sys.modules)."""
    r = subprocess.run([sys.executable, "-B", "-c",
                        "import sys; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C; "
                        "c = C.connect(readonly=True); print(C.state_hash(c))"],
                       cwd=raiz, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None
    return (r.stdout or "").strip().splitlines()[-1] if (r.stdout or "").strip() else None'''
assert OLD in s
P.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("guarda O-B' anadida | bytes:", P.stat().st_size)
# comprobar el nombre de la clave del manifiesto para ssot_meta
man = json.loads((D / "02_Base_Datos" / "STATE_MANIFEST.json").read_text(encoding="utf-8"))
print("anclajes diarios:", list((man.get("anclajes") or {}).get("diarios", {}))[:6])
print("ssot_meta en anclajes:", list((man.get("anclajes") or {}).get("ssot_meta", {}))[:4] if isinstance(man.get("anclajes", {}).get("ssot_meta"), dict) else type(man.get("anclajes", {}).get("ssot_meta")))
print("claves manifiesto:", list(man)[:8])

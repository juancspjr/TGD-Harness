# -*- coding: utf-8 -*-
"""OBJ 1 · sandbox: _copia con snapshot WAL-safe (sqlite3.backup) + guarda de GSH.
Negativa: base con WAL pendiente -> la copia vieja pierde el commit, la nueva no."""
import shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "DET"
if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

B = S / "01_Motor_SSoT" / "tgd_battery.py"
s = B.read_text(encoding="utf-8")
assert "sqlite3" in s.split("\n")[0] or "import sqlite3" in s, "tgd_battery no importa sqlite3"
OLD = '''def _copia():
    tmp = tempfile.mkdtemp(prefix="tgd_adversarial_")
    copia = os.path.join(tmp, "TGD_Audit_Package")
    shutil.copytree(RAIZ, copia, ignore=_ignorar_copias)
    return tmp, copia'''
NEW = '''def _snapshot_db(origen, copia):
    """AISLAMIENTO-DEL-OBSERVADOR (ADR-083): la copia de la base se toma con la API
    de backup de sqlite (WAL-safe), no copiando el archivo: un .db-wal pendiente
    hacia que la copia perdiera commits y el fixture fuera NO DETERMINISTA."""
    o = os.path.join(origen, "02_Base_Datos", "tgd_core.db")
    d = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
    if not os.path.isfile(o):
        return
    src = sqlite3.connect("file:" + o.replace("\\\\", "/") + "?mode=ro", uri=True)
    dst = sqlite3.connect(d)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


def _gsh_db(raiz):
    import sqlite3 as _s
    p = os.path.join(raiz, "02_Base_Datos", "tgd_core.db")
    if not os.path.isfile(p):
        return None
    c = _s.connect("file:" + p.replace("\\\\", "/") + "?mode=ro", uri=True)
    try:
        r = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()
        return r[0] if r else None
    finally:
        c.close()


def _copia():
    tmp = tempfile.mkdtemp(prefix="tgd_adversarial_")
    copia = os.path.join(tmp, "TGD_Audit_Package")
    shutil.copytree(RAIZ, copia, ignore=_ignorar_copias)
    _snapshot_db(RAIZ, copia)
    g0, g1 = _gsh_db(RAIZ), _gsh_db(copia)
    if g0 and g1 and g0 != g1:
        raise RuntimeError(f"FIXTURE_BASE_INCONSISTENTE: la copia nace con GSH {g1[:16]} != base {g0[:16]} "
                           "— el fixture no corre sobre estado ajeno")
    return tmp, copia'''
assert OLD in s, "no se encontro _copia de tgd_battery"
B.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("tgd_battery parcheado:", B.stat().st_size, "B")
# f15/f16: mismo snapshot
for f in ("tgd_battery_f15.py", "tgd_battery_f16.py"):
    P = S / "01_Motor_SSoT" / f
    t = P.read_text(encoding="utf-8")
    o = '''def _copia(tag):
    d = tempfile.mkdtemp(prefix='''
    i = t.find(o)
    if i < 0:
        o = o.replace("'", '"'); i = t.find(o)
    assert i >= 0, f
    j = t.find("return d, os.path.join(d, \"taller\")", i)
    assert j > 0
    t = t[:j] + ('    import tgd_battery as _B\n    _B._snapshot_db(RAIZ, os.path.join(d, "taller"))\n'
                 + t[j:])
    P.write_text(t, encoding="utf-8")
    print(f, "parcheado")

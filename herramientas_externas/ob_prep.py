# -*- coding: utf-8 -*-
"""O-B · toda copia nace de base prístina ANCLADA POR SUMA (meta BASE_PRISTINA_GSH).
Negativa: base con artefacto de corrida previa -> ROJO nombrando el artefacto."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "OB"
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
    # O-B (ADR-087): la base misma debe ser la pristina ANCLADA POR SUMA. Comparar
    # copia contra base no detecta que AMBAS hereden la suciedad de otra corrida.
    import sqlite3 as _s3
    _c = _s3.connect("file:" + os.path.join(RAIZ, "02_Base_Datos", "tgd_core.db").replace("\\\\", "/") + "?mode=ro", uri=True)
    try:
        _ancla = _c.execute("SELECT value FROM ssot_meta WHERE key='BASE_PRISTINA_GSH'").fetchone()
        _artefactos = _c.execute("SELECT COUNT(*) FROM stores WHERE id LIKE 'cap:%'").fetchone()[0]
    finally:
        _c.close()
    if _ancla and _ancla[0] and g0 and g0 != _ancla[0]:
        raise RuntimeError(
            f"FIXTURE_BASE_SUCIA: el GSH de la base ({g0[:16]}) != ancla pristina ({_ancla[0][:16]}) "
            f"· artefactos de corrida previa en stores: {_artefactos} — la copia heredaria suciedad")'''
assert OLD in s, "no se encontro la guarda de DET"
P.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
print("guarda O-B anadida")
# anclar el GSH pristino (en la copia, como haria el changeset)
x = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db"))
g = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
x.execute("INSERT OR REPLACE INTO ssot_meta (key, value) VALUES ('BASE_PRISTINA_GSH', ?)", (g,))
x.commit(); x.close()
print("ancla BASE_PRISTINA_GSH:", g[:16])
code = r'''
import os, sqlite3, sys, tempfile, shutil
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery as B
# lado VERDE: base pristina -> copia OK
tmp, copia = B._copia()
print("VERDE: copia creada", copia.endswith("TGD_Audit_Package"))
shutil.rmtree(tmp, ignore_errors=True)
# lado ROJO: se ensucia la base (artefacto de corrida previa) -> FIXTURE_BASE_SUCIA
c = sqlite3.connect("02_Base_Datos/tgd_core.db")
c.execute("INSERT INTO stores (id, name, writer, description) VALUES ('cap:mcp_grafos.py','x','P1','x')")
c.commit(); c.close()
try:
    tmp, copia = B._copia()
    print("ROJO NO DISPARO")
except RuntimeError as exc:
    print("ROJO:", str(exc)[:150])
'''
(D / "_ob.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_ob.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=900)
print((r.stdout or "").strip()[:500])

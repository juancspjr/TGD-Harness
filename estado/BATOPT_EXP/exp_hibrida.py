"""Experimentos de optimizacion _copia/sandbox (solo medicion, en TEMP).
Cada seccion imprime nombre | segundos | nota. Nada escribe en el proyecto."""
import os, sys, time, shutil, tempfile, subprocess, statistics
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
os.environ.setdefault("TGD_RAIZ", str(TALLER))

def med(nombre, fn, reps=2):
    ts = []
    for _ in range(reps):
        t0 = time.time()
        try:
            r = fn()
        except Exception as e:
            print(f"{nombre} | ERROR {type(e).__name__}: {str(e)[:120]}")
            return
        ts.append(time.time() - t0)
    print(f"{nombre} | mediana {statistics.median(ts):.2f}s (reps {[round(x,2) for x in ts]})")
    return statistics.median(ts)

def limpia(p):
    shutil.rmtree(p, ignore_errors=True)

print("== A. copia del arbol (fuente: taller vivo, solo lectura) ==")
def v_copytree():
    d = Path(tempfile.mkdtemp(prefix="tgd_exp_"))
    try:
        shutil.copytree(TALLER, d / "copia", ignore=shutil.ignore_patterns("__pycache__", "node_modules", ".git"))
    finally:
        limpia(d)
med("A1 copytree completo", v_copytree, 2)

import tgd_battery as B
def v_copia_actual():
    tmp, copia = B._copia()
    try:
        pass
    finally:
        limpia(tmp)
med("A2 _copia() actual (con zips copy2)", v_copia_actual, 2)

def _copia_var(link_evidencia=False, link_zips=False, link_pycache=False):
    base = B._snapshot_raiz()
    tmp = Path(tempfile.mkdtemp(prefix="tgd_exp_"))
    copia = tmp / "TGD_Audit_Package"
    links = set(B._LINKS_DIRS) | ({"04_Evidencia_Correcciones"} if link_evidencia else set())
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        rel = os.path.relpath(root, base)
        destino = copia if rel == "." else copia / rel
        os.makedirs(destino, exist_ok=True)
        enlazar = rel.split(os.sep)[0] in links
        for nombre in files:
            if nombre.endswith((".db-wal", ".db-shm")):
                continue
            o = os.path.join(root, nombre); s = os.path.join(destino, nombre)
            if enlazar:
                try:
                    os.link(o, s); continue
                except OSError:
                    pass
            shutil.copy2(o, s)
    pyc = Path(base) / "01_Motor_SSoT" / "__pycache__"
    if pyc.is_dir():
        dst = copia / "01_Motor_SSoT" / "__pycache__"; dst.mkdir(parents=True, exist_ok=True)
        for f in pyc.iterdir():
            if f.is_file():
                if link_pycache:
                    try: os.link(f, dst / f.name); continue
                    except OSError: pass
                shutil.copy2(f, dst / f.name)
    import glob as _g
    for z in _g.glob(str(TGD / "TGD_Audit_Package_*.zip")):
        s = tmp / os.path.basename(z)
        if link_zips:
            try: os.link(z, s); continue
            except OSError: pass
        shutil.copy2(z, s)
    return tmp

for nombre, kw in [
    ("A3 hibrida base (zips link)", dict(link_zips=True)),
    ("A4 hibrida +evidencia link", dict(link_zips=True, link_evidencia=True)),
    ("A5 hibrida +evidencia+pycache link", dict(link_zips=True, link_evidencia=True, link_pycache=True)),
]:
    def make(kw=kw):
        def f():
            tmp = _copia_var(**kw)
            try: pass
            finally: limpia(tmp)
        return f
    med(nombre, make(), 2)

print("== B. componentes sueltos ==")
def v_zips_copy():
    d = Path(tempfile.mkdtemp(prefix="tgd_exp_"))
    try:
        import glob as _g
        for z in _g.glob(str(TGD / "TGD_Audit_Package_*.zip")): shutil.copy2(z, d / os.path.basename(z))
    finally: limpia(d)
med("B1 copiar 35 zips raiz (copy2)", v_zips_copy, 2)
def v_zips_link():
    d = Path(tempfile.mkdtemp(prefix="tgd_exp_"))
    try:
        import glob as _g
        for z in _g.glob(str(TGD / "TGD_Audit_Package_*.zip")): os.link(z, d / os.path.basename(z))
    finally: limpia(d)
med("B2 enlazar 35 zips raiz", v_zips_link, 2)
def v_startup():
    for _ in range(5): subprocess.run([sys.executable, "-B", "-c", "pass"], capture_output=True)
med("B3 arranque interprete python -B -c pass", v_startup, 1)
def v_git():
    subprocess.run(["git", "status", "--porcelain"], cwd=str(TGD), capture_output=True, text=True, timeout=600)
med("B4 git status (8280 entradas)", v_git, 2)
def v_borrado_copia():
    tmp = _copia_var(link_zips=True, link_evidencia=True, link_pycache=True)
    t0 = time.time(); limpia(tmp); return time.time() - t0
med("B5 borrar copia hibrida (con links)", v_borrado_copia, 1)

print("== C. correccion en copia hibrida ==")
tmp = _copia_var(link_zips=True, link_evidencia=True, link_pycache=True)
copia = tmp / "TGD_Audit_Package"
env = dict(os.environ); env["TGD_RAIZ"] = str(copia)
for etiqueta, args in [("F09", ["01_Motor_SSoT/tgd_validate.py", "--solo", "F09", "--sin-diario"]), ("H02", ["01_Motor_SSoT/tgd_validate.py", "--solo", "H02", "--sin-diario"])]:
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(copia), env=env, capture_output=True, text=True, timeout=600)
    verde = "VERDE" in (r.stdout + r.stderr)
    print(f"C1 validate --solo {etiqueta} en hibrida | {time.time()-t0:.2f}s rc={r.returncode} VERDE={verde}")
# aislamiento: escritura in-place sobre fichero enlazado de evidencia (demo en la copia, NO en el snapshot)
ev_orig = None
for p in (copia / "04_Evidencia_Correcciones").iterdir():
    if p.is_file(): ev_orig = p; break
if ev_orig:
    snap_path = Path(B._snapshot_raiz()) / "04_Evidencia_Correcciones" / ev_orig.name
    antes = snap_path.read_bytes() if snap_path.exists() else b""
    try:
        with open(ev_orig, "r+b") as fh: fh.write(b"X")
        despues = snap_path.read_bytes() if snap_path.exists() else b""
        print(f"C2 escritura in-place enlazado evidencia | snapshot intacto: {antes == despues} (si False: el guardian stat debe cazarlo)")
    except Exception as e:
        print(f"C2 escritura in-place | error {type(e).__name__} (snapshot a salvo)")
limpia(tmp)

print("== D. proceso: subcostes ==")
import tgd_proceso as P
med("D1 inventario_copias", lambda: P.inventario_copias(), 2)
def v_enc():
    import tgd_encoding_check as E
    return E.escanear(str(TALLER))
med("D2 escanear encoding arbol", v_enc, 1)
def v_dataset():
    import sqlite3, tgd_dataset_health as D
    conn = sqlite3.connect("file:" + str(TALLER / "02_Base_Datos" / "tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
    r = D.resumen(conn); conn.close(); return r
med("D3 dataset_health.resumen", v_dataset, 1)

print("== E. snapshot raiz en frio (subproceso nuevo) ==")
code = ("import sys,time; sys.path.insert(0,r'" + str(TALLER / "01_Motor_SSoT") + "');"
        "import tgd_battery as B; t0=time.time(); B._snapshot_raiz(); print(round(time.time()-t0,2))")
r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=900, env={**os.environ, "TGD_RAIZ": str(TALLER)})
print("E1 _snapshot_raiz() frio subproceso |", (r.stdout + r.stderr).strip().splitlines()[-1][:160] if (r.stdout + r.stderr).strip() else "sin salida")
print("FIN exp_hibrida")

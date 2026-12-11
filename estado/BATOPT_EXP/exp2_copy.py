"""E2: _copia() (copytree ~87MB) vs arbol hardlink + BD por backup sqlite.
Incluye prueba de fuga (mutacion in-place sobre hardlink) y protocolo unlink-first."""
import os, sys, time, json, subprocess, shutil, sqlite3, hashlib, statistics, glob
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

L = []
def reg(s): L.append(s); print(s, flush=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]

snap = B._snapshot_raiz()
reg(f"snapshot: {snap}")

# --- tiempos _copia() actual ---
ts = []
for _ in range(4):
    t0 = time.time(); tmp, copia = B._copia(); ts.append(round(time.time() - t0, 3))
    shutil.rmtree(tmp, ignore_errors=True)
reg(f"_copia() copytree: mediana={statistics.median(ts)}s ts={ts}")

# --- BD backup aislada ---
def db_backup(dst):
    src = sqlite3.connect("file:" + os.path.join(snap, "02_Base_Datos/tgd_core.db").replace("\\", "/") + "?mode=ro", uri=True)
    d = sqlite3.connect(dst)
    try: src.backup(d)
    finally: d.close(); src.close()
ts = []
for i in range(3):
    t0 = time.time(); db_backup(str(HERE / f"_dbtmp{i}.db")); ts.append(round(time.time() - t0, 3))
    os.remove(HERE / f"_dbtmp{i}.db")
reg(f"backup BD sqlite (42MB): mediana={statistics.median(ts)}s ts={ts}")

# --- builder hardlink ---
def hardcopy():
    import tempfile
    tmpd = tempfile.mkdtemp(prefix="tgd_hard_")
    dst = os.path.join(tmpd, "TGD_Audit_Package")
    for root, dirs, files in os.walk(snap):
        rel = os.path.relpath(root, snap)
        # __pycache__: archivos REALES (nunca link: el interprete puede reescribir .pyc)
        es_pyc = "__pycache__" in rel.split(os.sep)
        outdir = os.path.join(dst, rel) if rel != "." else dst
        os.makedirs(outdir, exist_ok=True)
        for f in files:
            if f.endswith((".db-wal", ".db-shm")): continue
            s = os.path.join(root, f); d = os.path.join(outdir, f)
            r = os.path.join(rel, f) if rel != "." else f
            if r == os.path.join("02_Base_Datos", "tgd_core.db"):
                db_backup(d)
            elif es_pyc:
                shutil.copy2(s, d)
            else:
                try: os.link(s, d)
                except OSError: shutil.copy2(s, d)
    # extras de _copia(): zips de entrega hermanos + excepcion + registro
    import glob as g
    for z in g.glob(os.path.join(os.path.dirname(B.RAIZ), "TGD_Audit_Package_*.zip")):
        try: os.link(z, os.path.join(tmpd, os.path.basename(z)))
        except OSError: shutil.copy2(z, os.path.join(tmpd, os.path.basename(z)))
    for extra in [os.path.join(os.path.dirname(B.RAIZ), "estado", "EXCEPCION_ARBITRO_825.json"),
                  os.path.join(os.path.dirname(B.RAIZ), "registro", "VERIFICACIONES.jsonl")]:
        if os.path.isfile(extra):
            os.makedirs(os.path.dirname(os.path.join(tmpd, os.path.basename(extra))), exist_ok=True)
            shutil.copy2(extra, os.path.join(tmpd, os.path.basename(extra)))
    return tmpd, dst

ts = []
for _ in range(4):
    t0 = time.time(); tmpd, dst = hardcopy(); ts.append(round(time.time() - t0, 3))
    shutil.rmtree(tmpd, ignore_errors=True)
reg(f"hardcopy (links+BD backup+pycache real): mediana={statistics.median(ts)}s ts={ts}")

# --- equivalencia de veredicto F09 en hardcopy ---
tmpd, dst = hardcopy()
env = dict(os.environ); env["TGD_RAIZ"] = dst; env["TGD_CLAVE_RAIZ"] = "0" * 64; env.pop("TGD_AST_CACHE_DIR", None)
t0 = time.time()
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"],
                   cwd=dst, capture_output=True, text=True, timeout=600, env=env)
reg(f"validate --solo F09 en hardcopy: {round(time.time()-t0,2)}s rc={r.returncode} {[l for l in (r.stdout+r.stderr).splitlines() if 'VEREDICTO' in l]}")

# --- fuga: mutacion in-place sobre hardlink (sacrificial) ---
sac = HERE / "_sac_origen.txt"; sac.write_text("ORIGINAL", encoding="utf-8")
lnk = HERE / "_sac_link.txt"; os.link(sac, lnk)
with open(lnk, "w", encoding="utf-8") as f: f.write("MUTADO")   # in-place: MISMO inode
reg(f"FUGA in-place: origen tras escribir en el link = {sac.read_text(encoding='utf-8')!r} (el snapshot quedaria CORROMPIDO)")
sac.write_text("ORIGINAL", encoding="utf-8")
os.remove(lnk); lnk.write_text("MUTADO", encoding="utf-8")       # unlink-first: inode nuevo
reg(f"unlink-first: origen={sac.read_text(encoding='utf-8')!r} copia={lnk.read_text(encoding='utf-8')!r} (aislada)")

# --- protocolo unlink-first sobre un .md REAL de la hardcopy ---
mds = glob.glob(os.path.join(dst, "00_Instrucciones_Auditor", "*.md")) or glob.glob(os.path.join(dst, "**", "*.md"), recursive=True)
if mds:
    real = mds[0]; rel = os.path.relpath(real, dst); contra = os.path.join(snap, rel)
    h0, hc0 = sha(contra), sha(real)
    os.remove(real)  # unlink-first: la copia recibe inode nuevo, el snapshot queda intacto
    Path(real).write_bytes(open(contra, "rb").read() + b"\nEXP-BATOPT\n")
    reg(f"unlink-first en .md real ({rel}): snapshot {h0} -> {sha(contra)} (intacto: {h0 == sha(contra)}), copia {hc0} -> {sha(real)}")

for p in ["_sac_origen.txt", "_sac_link.txt"]:
    try: os.remove(HERE / p)
    except OSError: pass
shutil.rmtree(tmpd, ignore_errors=True)
(HERE / "exp2_copy.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("EXP2_OK")

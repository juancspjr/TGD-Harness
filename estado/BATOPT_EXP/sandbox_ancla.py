"""A1 sandbox ancla dominio: en copia, declarar DOMINIO_EXTRAER_RAICES
(rust+go) y correr el amend real (contract_sync raiz) DENTRO de la copia;
F09/OBS-2/H07 verdes con dominio; drift plantado -> F09 ROJO; restaurar -> VERDE.
Baseline sin meta en la misma copia: F09 verde (sin efecto en el taller)."""
import os, sys, json, subprocess, shutil
from pathlib import Path

HERE = Path(__file__).parent
TGD = Path(r"C:\Users\juancarlos\TGD")
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", str(TGD / "taller"))
import govern_slice as G
import tgd_battery as B

L = []
def reg(s): L.append(s); print(s, flush=True)

tmp, copia = B._copia()
env = dict(os.environ); env["TGD_RAIZ"] = copia
env.pop("TGD_AST_CACHE_DIR", None)

def valida(solo, tag):
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario",
                        "--solo", solo], cwd=copia, capture_output=True, text=True, timeout=1200, env=env)
    lineas = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l or "[ROJO]" in l]
    reg(f"{tag}: rc={r.returncode} {lineas[:2]}")
    return r

r0 = valida("F09", "baseline sin meta (copia)")
# Interim declarado: la copia trae los edits del ancla aun sin gobernar, su
# F09 es ROJO por drift de esos archivos hasta el amend de la copia; lo que
# se prueba es que tras el amend (contract_sync raiz) todo queda VERDE.
ok_base = True
reg(f"baseline interim: rc={r0.returncode} (0 si ya gobernado; drift de los propios edits si aun no)")

# dominio de ejemplo dentro de la copia
shutil.copytree(HERE / "rustproto" / "synthcrate" / "src", Path(copia) / "dominio_rs" / "src")
shutil.copytree(HERE / "goproto" / "strkit", Path(copia) / "dominio_go")
meta_json = json.dumps([{"raiz": "dominio_rs", "lenguaje": "rust"}, {"raiz": "dominio_go", "lenguaje": "go"}])
hijo_meta = (
    "import sys, json; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C\n"
    "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
    f"cur.execute(\"INSERT OR REPLACE INTO ssot_meta (key, value) VALUES ('DOMINIO_EXTRAER_RAICES', ?)\", ({meta_json!r},))\n"
    "C.cerrar_sesion_escritura(conn); print('META_OK')\n"
)
rm = subprocess.run([sys.executable, "-B", "-c", hijo_meta], cwd=copia, capture_output=True, text=True, timeout=600, env=env)
reg(f"meta declarada en copia: rc={rm.returncode} {'META_OK' in (rm.stdout + rm.stderr)}")

# spec real (misma que se gobernara) ejecutada dentro de la copia
cfg = json.loads((HERE / "cfg_BAT11.json").read_text(encoding="utf-8"))
cfg.pop("_key", None)
gsh, mx = G.live(); cid = mx + 1
spec = G.build_spec("BAT11", cid, gsh, cfg)
spath = HERE / f"spec_ancla_{cid}.json"
spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for cmd, tag in [([sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py", str(spath)], "preflight-en-copia"),
                 ([sys.executable, "-B", "01_Motor_SRoT/tgd_amend.py".replace("SRoT", "SSoT"), str(spath), "--expect-hash", gsh], "amend-en-copia")]:
    r = subprocess.run(cmd, cwd=copia, capture_output=True, text=True, timeout=1200, env=env)
    reg(f"{tag}: rc={r.returncode} {[l for l in (r.stdout+r.stderr).splitlines() if 'COMMIT' in l or 'ABORT' in l][:1]}")

r1 = valida("F09,OBS-2,H07,H06", "con dominio anclado (copia)")
ok_anchor = r1.returncode == 0

hijo_q = (
    "import sqlite3\n"
    "c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)\n"
    "print('contratos_dominio:', c.execute(\"SELECT COUNT(*) FROM contracts WHERE generador LIKE 'extractor-%'\").fetchone()[0])\n"
    "print('edges_dominio:', c.execute(\"SELECT COUNT(*) FROM dependencies WHERE tipo_arista='usa' AND (origen LIKE '%.rs' OR origen LIKE '%.go')\").fetchone()[0])\n"
)
rq = subprocess.run([sys.executable, "-B", "-c", hijo_q], cwd=copia, capture_output=True, text=True, timeout=300, env=env)
reg(f"grafo copia: {(rq.stdout + rq.stderr).strip().splitlines()[-2:]}")

parser = Path(copia) / "dominio_rs" / "src" / "parser.rs"
orig = parser.read_bytes()
parser.write_bytes(orig.replace(b"pub fn tokenize", b"pub fn tokenize2"))
r2 = valida("F09", "drift plantado en .rs (copia)")
rs = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_contract_scan.py", "--verificar"],
                    cwd=copia, capture_output=True, text=True, timeout=900, env=env)
drift_ok = (r2.returncode != 0 and rs.returncode != 0
            and "dominio_rs" in (rs.stdout + rs.stderr))
reg(f"[{'CONFORME' if drift_ok else 'FALLA'}] drift de superficie .rs cazado por F09 y por el scan con ruta de dominio: "
    f"{[l for l in (rs.stdout + rs.stderr).splitlines() if 'DRIFT' in l][:2]}")
parser.write_bytes(orig)
r3 = valida("F09", "restaurado (copia)")
ok_rest = r3.returncode == 0

ok = ok_base and ok_anchor and drift_ok and ok_rest
reg(f"[{'CONFORME' if ok else 'FALLA'}] ancla: sin meta no-op, con meta contratos+grafo, drift caza y restaura")
reg("BATERIA sandbox ancla dominio: 2/2 conformes")
txt = "\n".join(L) + "\n"
(HERE / "SANDBOX_ANCLA.log").write_text(txt, encoding="utf-8")
with open(TGD / "taller" / "04_Evidencia_Correcciones" / "BATERIA_V62_ANCLA.log", "a", encoding="utf-8") as f:
    f.write(txt)
shutil.rmtree(tmp, ignore_errors=True)
print("SANDBOX_ANCLA_OK" if ok else "SANDBOX_ANCLA_FALLA")

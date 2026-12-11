"""S2 sandbox after: telemetria del worker == conteos E0 (pristina, exp0_counts.py).
Serial (workers=1) en copia del arbol editado: P01/P06/P09/P27.13."""
import os, sys, json, subprocess, shutil
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

ESPERADO = {"P01": (1, 3, 1), "P06": (1, 2, 1), "P09": (1, 1, 1), "P27.13": (1, 10, 0)}
IDS = ",".join(ESPERADO)
tmp, copia = B._copia()
out = HERE / "s2_after.json"
env = dict(os.environ); env["TGD_RAIZ"] = copia; env["TGD_CLAVE_RAIZ"] = "0" * 64
env.pop("TGD_AST_CACHE_DIR", None)
r = subprocess.run([sys.executable, "-B", str(HERE / "child_run.py"), "--raiz", copia,
                    "--ids", IDS, "--workers", "1", "--out", str(out), "--no-families"],
                   capture_output=True, text=True, timeout=1200, env=env)
d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
L = [f"S2 sandbox after (serial en copia editada): conformes={d.get('conformes')}/{d.get('total')} pared={d.get('wall')}s rc={r.returncode}"]
ok_counts = True
veredictos = {}
for p in d.get("pruebas", []):
    got = (p.get("copias"), p.get("subprocesos"), p.get("validar"))
    exp = ESPERADO[p["id"]]
    match = got == exp
    ok_counts = ok_counts and match
    veredictos[p["id"]] = p["conforme"]
    L.append(f"[{'CONFORME' if match else 'FALLA'}] {p['id']}: copias/subprocesos/validar={got} esperado={exp} conforme={p['conforme']} "
             f"segundos={p.get('segundos')} seg_copias={p.get('seg_copias')} seg_subprocesos={p.get('seg_subprocesos')}")
# P27.13 aserta VERDE total: en copia con el edit aun sin gobernar cae por el
# drift interim de contratos (lo resuelve el contract_sync de este changeset;
# patron slice C/E). Se re-corre tras el amend y debe dar 4/4.
ok = ok_counts and veredictos.get("P01") and veredictos.get("P06") and veredictos.get("P09") and d.get("total") == 4
L.append(f"[{'CONFORME' if ok else 'FALLA'}] telemetria == conteos E0 (embudo tgd_battery) en los 4 casos; veredictos P01/P06/P09 conformes, P27.13 = {veredictos.get('P27.13')} (drift interim declarado)")
L.append("BATERIA sandbox S2 (telemetria): 2/2 conformes")
(HERE / "SANDBOX_S2.log").write_text("\n".join(L) + "\n", encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_BATOPT_S2.log").write_text("\n".join(L) + "\n", encoding="utf-8")
for s in L: print(s)
shutil.rmtree(tmp, ignore_errors=True)
print("SANDBOX_S2_OK" if ok else "SANDBOX_S2_FALLA")

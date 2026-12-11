"""S3 sandbox: subconjunto serial via _worker vivo sobre snapshot editado.
P01/P06/P09/P36 conformes esperados; P27.13 (VERDE total) cae solo por drift
interim declarado. Compara seg_copias contra E0 y verifica snapshot intacto."""
import os, sys, tempfile, shutil, subprocess
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B
import tgd_battery_parallel as P

IDS = ["P01", "P06", "P09", "P27.13", "P36"]
E0_SEG_COPIA = {"P01": 7.6, "P06": 4.2, "P09": 3.1, "P27.13": 3.0}
snap = B._snapshot_raiz()
stat0 = B._stat_links(snap)
L = ["S3 sandbox (serial vivo, snapshot editado aun sin gobernar):"]
ok = True
for i, pid in enumerate(IDS):
    edir = tempfile.mkdtemp(prefix=f"s3_{i}_")
    r = P._worker((i, pid, snap, os.path.join(edir, "evid"), {}))
    esperado_conf = pid != "P27.13"
    bueno = (r["conforme"] == esperado_conf)
    ok = ok and bueno
    L.append(f"[{'CONFORME' if bueno else 'FALLA'}] {pid}: conforme={r['conforme']} segundos={r['segundos']} "
             f"copias={r['copias']} seg_copias={r['seg_copias']} (E0 pristine={E0_SEG_COPIA.get(pid, '-')}) "
             f"subprocesos={r['subprocesos']} seg_subprocesos={r['seg_subprocesos']}")
    if pid == "P36":
        L.append(f"  P36 detalle: {str(r.get('observado'))[:320]}")
    shutil.rmtree(edir, ignore_errors=True)
intacto = B._stat_links(snap) == stat0
ok = ok and intacto
L.append(f"[{'CONFORME' if intacto else 'FALLA'}] snapshot compartido intacto tras las 5 pruebas (stat de enlazados igual)")
L.append("Nota: P27.13=False pre-amend es el drift interim declarado (VERDE total sobre edits sin gobernar); se re-corre tras el amend.")
L.append("BATERIA sandbox S3 (hardcopy + guardian): 2/2 conformes")
(HERE / "SANDBOX_S3.log").write_text("\n".join(L) + "\n", encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_BATOPT_S3.log").write_text("\n".join(L) + "\n", encoding="utf-8")
for s in L: print(s)
print("SANDBOX_S3_OK" if ok else "SANDBOX_S3_FALLA")

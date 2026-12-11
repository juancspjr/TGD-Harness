"""S3 NEGATIVA (proceso propio, snapshot temporal propio): escritura in-place
ingenua sobre un archivo enlazado de la copia CORROMPE el snapshot temporal
y el guardian por stat lo DETECTA. Si el guardian no detectara, esto falla."""
import os, sys, hashlib, shutil, glob
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

tmp, copia = B._copia()
snap = B._snapshot_raiz()
cands = glob.glob(os.path.join(copia, "instalador", "**", "*.md"), recursive=True)
rel = os.path.relpath(cands[0], copia)
antes_stat = B._stat_links(snap)
sha_antes = hashlib.sha256(open(os.path.join(snap, rel), "rb").read()).hexdigest()
with open(os.path.join(copia, rel), "ab") as f:  # in-place ingenua: MISMO inode enlazado
    f.write(b"\nESCRITURA-INGENUA-S3\n")
sha_despues = hashlib.sha256(open(os.path.join(snap, rel), "rb").read()).hexdigest()
detecta = B._stat_links(snap) != antes_stat
corrompe = sha_antes != sha_despues
print(f"[{'CONFORME' if corrompe and detecta else 'FALLA'}] negativa in-place: snapshot temporal corrupto={corrompe} "
      f"guardian_stat_detecta={detecta} archivo={rel}")
print(f"[{'CONFORME' if corrompe and detecta else 'FALLA'}] el bloqueo existe: sin unlink-first la bateria SABRIA que su snapshot cambio")
shutil.rmtree(tmp, ignore_errors=True)
print("S3_NEGATIVO_OK" if corrompe and detecta else "S3_NEGATIVO_FALLA")

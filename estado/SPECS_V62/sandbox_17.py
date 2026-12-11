import os, sys, json, sqlite3, time, hashlib
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SRoT'.replace('SRoT', 'SSoT'))
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
import tgd_common as C, tgd_obs as O

conn = C.connect(readonly=True)
t0 = time.time(); obs2_real = O.check_obs2_derivation_reality(conn.cursor()); dt = round(time.time() - t0, 2)
C.cerrar_lector(conn)

# plantado OBS-2 en copia temporal: detalle con nodo inexistente
tmpdb = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\bd_plantada_obs2.db')
if tmpdb.exists():
    tmpdb.unlink()
src = sqlite3.connect('file:C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
dst = sqlite3.connect(str(tmpdb)); src.backup(dst); dst.close(); src.close()
c = sqlite3.connect(str(tmpdb))
c.create_function('tgd_tx_valid', 1, lambda v: 1)
c.execute("UPDATE ssot_meta SET value='atacante' WHERE key='TX_OWNER'")
for (tn,) in c.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND (name LIKE 'trg_guard_%' OR name LIKE '%inmutable%')").fetchall():
    c.execute(f"DROP TRIGGER IF EXISTS {tn}")
fid = c.execute("SELECT id FROM graph_derivations ORDER BY id LIMIT 1").fetchone()[0]
c.execute("UPDATE graph_derivations SET detalle='mod:INEXISTENTE_XYZ_777' WHERE id=?", (fid,))
c.commit()
obs2_plantado = O.check_obs2_derivation_reality(c.cursor())
c.close(); tmpdb.unlink(missing_ok=True)

# file_sha256: hash, mutacion mismo tamano (mtime cambia), hash de nuevo
probe = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\probe_sha.txt')
probe.write_text('contenido-original-1234\n', encoding='utf-8')
h1 = C.file_sha256(str(probe))
probe.write_text('contenido-MODIFICADO-99\n', encoding='utf-8')
h2 = C.file_sha256(str(probe))
h2_ref = hashlib.sha256(probe.read_bytes()).hexdigest()
probe.unlink(missing_ok=True)

res = {'obs2_real': list(obs2_real), 'seg_obs2': dt, 'obs2_plantado': list(obs2_plantado),
       'fid_plantado': fid, 'file_sha': {'antes': h1, 'mutado_ok': h2 == h2_ref, 'distinto': h1 != h2}}
Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('seg obs2', dt, 'plantado ok:', 'INEXISTENTE_XYZ_777' in str(obs2_plantado), 'file_sha mutado detectado:', h2 == h2_ref and h1 != h2)

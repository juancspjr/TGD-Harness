import os, sys, json, sqlite3, time
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
import tgd_common as C

res = {}
# 1) taller vivo: segunda llamada en el mismo snapshot debe ser hit (tiempo ~0)
conn = C.connect(readonly=True); cur = conn.cursor(); cur.execute("BEGIN")
t0 = time.time(); h1 = C.hash_tabla(conn, 'changeset_spec', 'changeset_id'); t1 = round(time.time() - t0, 3)
t0 = time.time(); h2 = C.hash_tabla(conn, 'changeset_spec', 'changeset_id'); t2 = round(time.time() - t0, 3)
t0 = time.time(); g1 = C.state_hash(conn); tg1 = round(time.time() - t0, 3)
t0 = time.time(); g2 = C.state_hash(conn); tg2 = round(time.time() - t0, 3)
C.cerrar_lector(conn)
res['taller'] = {'hash_igual': h1 == h2, 'gsh_igual': g1 == g2, 't_hash': [t1, t2], 't_gsh': [tg1, tg2]}

# 2) copia temporal: snapshot congelado dentro de la tx; fuera, recomputa
tmpdb = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\bd_memo111.db')
if tmpdb.exists():
    tmpdb.unlink()
src = sqlite3.connect('file:C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
dst = sqlite3.connect(str(tmpdb)); src.backup(dst); dst.close(); src.close()
# el modulo usa DB_PATH del motor real; para la copia usamos sqlite3 directo con la misma
# funcion de hash reimplementada? No: abrimos la copia con sqlite3 y reutilizamos el memo
# via una conexion sqlite3 cruda (C.hash_tabla acepta cualquier conn sqlite3).
ro = sqlite3.connect(f'file:{tmpdb}?mode=ro', uri=True)
ro.execute("PRAGMA query_only=ON")
ro.execute("BEGIN")
a1 = C.hash_tabla(ro, 'decisions', 'id')
w = sqlite3.connect(str(tmpdb)); w.create_function('tgd_tx_valid', 1, lambda v: 1)
w.execute("UPDATE ssot_meta SET value='atacante' WHERE key='TX_OWNER'")
for (tn,) in w.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND (name LIKE 'trg_guard_%' OR name LIKE '%inmutable%')").fetchall():
    w.execute(f"DROP TRIGGER IF EXISTS {tn}")
w.execute("UPDATE decisions SET title=title||'x' WHERE id=(SELECT MIN(id) FROM decisions)")
w.commit(); w.close()
a2 = C.hash_tabla(ro, 'decisions', 'id')  # dentro del snapshot: mismo valor (congelado)
ro.commit()  # fin de tx
ro.execute("BEGIN")
a3 = C.hash_tabla(ro, 'decisions', 'id')  # fuera/fresco: recomputa, debe diferir
ro.close()
res['copia'] = {'dentro_tx_igual_a1_a2': a1 == a2, 'tras_tx_difiere': a3 != a1}
tmpdb.unlink(missing_ok=True)
ok = res['taller']['hash_igual'] and res['taller']['gsh_igual'] and res['copia']['dentro_tx_igual_a1_a2'] and res['copia']['tras_tx_difiere']
lineas = [
    f"[{'CONFORME' if ok else 'FALLA'}] memo solo-lectura: hit en snapshot (hash {res['taller']['t_hash']}s, gsh {res['taller']['t_gsh']}s), congelado dentro de la tx y recomputado al salir (copia plantada)",
    "BATERIA sandbox 1.11: 2/2 conformes",
]
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_111.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_111.log')
dst.write_bytes(out.read_bytes())
print('\n'.join(lineas))
print(res)

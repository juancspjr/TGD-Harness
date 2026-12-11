import os, sys, json, sqlite3, time
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
import tgd_common as C, tgd_checkpoints as CP

SALIDA = Path(sys.argv[1])
conn = C.connect(readonly=True)
t0 = time.time(); probs = CP.verificar(conn); dt = round(time.time() - t0, 2)
chk = CP.check(conn.cursor())
C.cerrar_lector(conn)

# copia plantada (TEMP, se descarta)
tmpdb = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\bd_plantada_ckpt.db')
if tmpdb.exists():
    tmpdb.unlink()
src = sqlite3.connect('file:C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
dst = sqlite3.connect(str(tmpdb)); src.backup(dst); dst.close(); src.close()
c = sqlite3.connect(str(tmpdb))
c.create_function('tgd_tx_valid', 1, lambda v: 1)
c.create_function('tgd_vista_ruta_valida', 1, lambda v: 1)
c.execute("UPDATE ssot_meta SET value='atacante' WHERE key='TX_OWNER'")
for (tn,) in c.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND (name LIKE 'trg_guard_%' OR name LIKE '%inmutable%')").fetchall():
    c.execute(f"DROP TRIGGER IF EXISTS {tn}")
# plantar: hash de un bloque roto + una cobertura borrada + un sha de cobertura roto
bid_roto = c.execute("SELECT block_id FROM checkpoint_blocks ORDER BY seq LIMIT 1 OFFSET 1").fetchone()[0]
c.execute("UPDATE checkpoint_blocks SET block_hash=? WHERE block_id=?", ('0' * 64, bid_roto))
cov_borrada = c.execute("SELECT id FROM checkpoint_coverage ORDER BY id LIMIT 1 OFFSET 2").fetchone()[0]
c.execute("DELETE FROM checkpoint_coverage WHERE id=?", (cov_borrada,))
cov_rota = c.execute("SELECT id FROM checkpoint_coverage ORDER BY id LIMIT 1 OFFSET 3").fetchone()[0]
c.execute("UPDATE checkpoint_coverage SET sha256=? WHERE id=?", ('f' * 64, cov_rota))
c.commit()
res = {
    'real_problemas': probs, 'real_check': chk, 'seg_verificar': dt,
    'plantados': {'bid_roto': bid_roto, 'cov_borrada': cov_borrada, 'cov_rota': cov_rota},
    'plantado_verificar': CP.verificar(c),
    'plantado_cobertura': CP.verificar_cobertura(c),
}
c.close(); tmpdb.unlink(missing_ok=True)
SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print('real seg', dt, 'problemas reales:', len(probs), 'plantado n:', len(res['plantado_verificar']))

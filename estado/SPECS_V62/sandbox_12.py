import os, sys, json, sqlite3, shutil, time
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SRoT'.replace('SRoT', 'SSoT'))
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
import tgd_common as C, tgd_instrument_check as IC

SALIDA = Path(sys.argv[1])

# 1) salidas reales sobre la BD viva (solo lectura)
conn = C.connect(readonly=True)
t0 = time.time()
ctx = IC.check_contexto(conn); imp = IC.check_impacto(conn); cob = IC.check_cobertura(conn)
dt_real = round(time.time() - t0, 2)
ev = IC.check_impact_evidence(conn.cursor())
C.cerrar_lector(conn)

# 2) gaps plantados en copia de la BD (backup API a TEMP)
tmpdb = Path(r'C:\Users\juancarlos\AppData\Local\Temp\opencode\bd_plantada.db')
if tmpdb.exists():
    tmpdb.unlink()
src = sqlite3.connect('file:C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
dst = sqlite3.connect(str(tmpdb))
src.backup(dst); dst.close(); src.close()
c = sqlite3.connect(str(tmpdb))
c.create_function('tgd_tx_valid', 1, lambda v: 1)
c.create_function('tgd_vista_ruta_valida', 1, lambda v: 1)
c.execute("UPDATE ssot_meta SET value='atacante' WHERE key='TX_OWNER'")
# SOLO en la copia TEMP: bajar guards para poder plantar (la copia se descarta)
for (tn,) in c.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND (name LIKE 'trg_guard_%' OR name LIKE '%inmutable%')").fetchall():
    c.execute(f"DROP TRIGGER IF EXISTS {tn}")
# gap contexto: borrar la sesion AMEND de un changeset aplicado >=1053 con sesion
cid_ses = c.execute("SELECT CAST(substr(session_id,7) AS INTEGER) FROM audit_sessions WHERE session_id LIKE 'AMEND-%' ORDER BY 1 DESC LIMIT 1").fetchone()[0]
c.execute("DELETE FROM audit_sessions WHERE session_id=?", (f'AMEND-{cid_ses}',))
# gap impacto: borrar filas de impact_analyses de un changeset cuya spec declara nodos
cid_imp = None
_max_aplicado = c.execute("SELECT MAX(id) FROM changesets WHERE estado='aplicado'").fetchone()[0]
for (cid_cand,) in c.execute("SELECT DISTINCT changeset_id FROM impact_analyses ORDER BY changeset_id DESC"):
    if cid_cand >= _max_aplicado - 1:
        continue
    sj = c.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=?", (cid_cand,)).fetchone()
    if not sj:
        continue
    try:
        imp = (json.loads(sj[0]).get('impacto') or {})
    except Exception:
        continue
    if (len(imp.get('nodos') or []) + len(imp.get('no_visibles') or []) + len(imp.get('nodos_transitivos') or [])) > 0:
        cid_imp = cid_cand
        break
c.execute("DELETE FROM impact_analyses WHERE changeset_id=?", (cid_imp,))
# gap cobertura sin_spec: borrar el spec de un aplicado
cid_sin = c.execute("SELECT id FROM changesets WHERE estado='aplicado' AND id>=1053 ORDER BY id DESC LIMIT 1").fetchone()[0]
c.execute("DELETE FROM changeset_spec WHERE changeset_id=?", (cid_sin,))
# gap cobertura ilegible: corromper otro spec
cid_leg = c.execute("SELECT id FROM changesets WHERE estado='aplicado' AND id>=1053 AND id<>? ORDER BY id DESC LIMIT 1", (cid_sin,)).fetchone()[0]
c.execute("UPDATE changeset_spec SET spec_json='@@roto@@' WHERE changeset_id=?", (cid_leg,))
c.commit()
res = {
    'real': {'contexto': ctx, 'impacto': imp, 'cobertura': cob, 'evidencia': list(ev), 'segundos': dt_real},
    'plantados': {'cid_sesion_borrada': cid_ses, 'cid_impacto_borrado': cid_imp, 'cid_sin_spec': cid_sin, 'cid_ilegible': cid_leg},
    'plantado_ctx': IC.check_contexto(c), 'plantado_imp': IC.check_impacto(c), 'plantado_cob': IC.check_cobertura(c),
}
c.close(); tmpdb.unlink(missing_ok=True)
SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print('escrito', SALIDA, 'real seg', dt_real)

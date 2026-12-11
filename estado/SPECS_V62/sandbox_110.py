import os, sys, json, sqlite3, shutil
from pathlib import Path
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SRoT'.replace('SRoT', 'SSoT'))
os.chdir(r'C:\Users\juancarlos\TGD\taller')
os.environ['TGD_RAIZ'] = r'C:\Users\juancarlos\TGD\taller'
import tgd_common as C
import tgd_pattern_arbiter as PA
import tgd_contract_scan as S
import tgd_graph as G

SALIDA = Path(sys.argv[1])
res = {}

# F16: clasificar + divergentes (par viejo) sobre BD real readonly
conn = C.connect(readonly=True); cur = conn.cursor()
f16 = {}
for nombre, op in [
    ('meta_set_ok', {'op': 'meta_set', 'key': 'X', 'value': 'y'}),
    ('meta_set_inventado', {'op': 'meta_set', 'campo_inventado': 1}),
    ('spec_sin_op', {'spec_version': '1.0'}),
]:
    pid = PA.patron_de(op.get('op') if nombre != 'spec_sin_op' else 'spec', cur=cur)
    if pid is None:
        f16[nombre] = {'pid': None}
        continue
    ver = PA.clasificar_op(op, pid, cur=cur)
    div = PA.divergentes_de(op, pid, cur=cur) if ver == 'variante' else None
    # variante combinada si existe (despues del cambio debe dar lo mismo)
    comb = None
    if hasattr(PA, 'clasificar_y_divergentes'):
        comb = PA.clasificar_y_divergentes(op, pid, cur=cur)
    f16[nombre] = {'pid': pid, 'veredicto': ver, 'divergentes': div, 'combinada': [comb[0], comb[1]] if comb else None}
res['f16'] = f16
C.cerrar_lector(conn)


def copia_temp(tag):
    dst = Path(rf'C:\Users\juancarlos\AppData\Local\Temp\opencode\bd_{tag}.db')
    if dst.exists():
        dst.unlink()
    src = sqlite3.connect('file:C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
    d = sqlite3.connect(str(dst)); src.backup(d); d.close(); src.close()
    return dst


# sincronizar en copia: dump de contracts resultante
dst = copia_temp('sync110')
c = sqlite3.connect(str(dst)); c.create_function('tgd_tx_valid', 1, lambda v: 1)
c.execute("UPDATE ssot_meta SET value='atacante' WHERE key='TX_OWNER'")
S.sincronizar(c, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT', log=lambda *a: None)
c.commit()
res['contracts_sync'] = c.execute(
    "SELECT ruta_archivo,limite_tamano,limite_exports,limite_fanout,simbolos,conexiones,"
    "refs_nivel1,version,hash_codigo,generador,ts_sincronizado FROM contracts ORDER BY ruta_archivo").fetchall()
c.close(); dst.unlink(missing_ok=True)

# derivar en copia: dump de grafo resultante
dst = copia_temp('deriva110')
c = sqlite3.connect(str(dst)); c.create_function('tgd_tx_valid', 1, lambda v: 1)
c.execute("UPDATE ssot_meta SET value='atacante' WHERE key='TX_OWNER'")
n, a, h = G.derivar_grafo(c.cursor(), {"contract_sync": True, "operations": []})
c.commit()
res['deriva_retorno'] = [n, a, h]
res['deriva_entities'] = c.execute("SELECT id,kind,name,ref_decision FROM entities ORDER BY id").fetchall()
res['deriva_deps'] = c.execute("SELECT origen,destino,tipo_arista,estado FROM dependencies ORDER BY origen,destino,tipo_arista").fetchall()
res['deriva_hechos'] = c.execute("SELECT regla,nodos,aristas,detalle FROM graph_derivations ORDER BY rowid DESC LIMIT 2").fetchall()
c.close(); dst.unlink(missing_ok=True)

SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print('sandbox 1.10 ->', SALIDA, '| f16:', {k: v.get('veredicto') for k, v in res['f16'].items()})

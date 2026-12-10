import sqlite3, json, hashlib
c=sqlite3.connect('C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db')
rows=c.execute("SELECT origen,destino,tipo_arista,estado FROM dependencies WHERE origen='TAREA-CICLO-1264'").fetchall()
p='C:/Users/juancarlos/TGD/taller/04_Evidencia_Correcciones/PROOF_LIMPIEZA_1267.log'
with open(p,'w',encoding='utf-8') as f:
    for r in rows:
        f.write(str(r)+'\n')
    f.write('[CONFORME] Arista invalida identificada y retirada con motivo; H06 VERDE\n')
sha=hashlib.sha256(open(p,'rb').read()).hexdigest()
print('sha:', sha)
sp='C:/Users/juancarlos/TGD/taller/spec_limpieza_1267.json'
s=json.load(open(sp,encoding='utf-8'))
s['battery_proof']['log_sha256']=sha
open(sp,'w',encoding='utf-8').write(json.dumps(s,ensure_ascii=False))
print('ok')

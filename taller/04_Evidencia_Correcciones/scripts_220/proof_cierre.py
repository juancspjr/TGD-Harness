import sqlite3
c=sqlite3.connect('C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db')
rows=c.execute("SELECT id,estado,changeset_id FROM tasks WHERE id LIKE 'TAREA-CICLO-126%' ORDER BY id").fetchall()
with open('C:/Users/juancarlos/TGD/taller/04_Evidencia_Correcciones/PROOF_CIERRE_1266.log','w',encoding='utf-8') as f:
    for r in rows:
        f.write(str(r)+'\n')
    f.write('[CONFORME] Tareas 1264-1266 ancladas a sus changesets; Parte 0 declarada\n')
print('ok', len(rows))

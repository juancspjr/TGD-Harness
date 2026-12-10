import sys, os, json
os.environ['TGD_RAIZ']='C:/Users/juancarlos/TGD/taller'
sys.path.insert(0,'C:/Users/juancarlos/TGD/taller/01_Motor_SSoT')
import tgd_cycle_audit as CA
nid=1266; ciclo=220; fase='F22-Q-V43'
gsh='7fc4e638406627a18aa94d70d23a7106d25969092cf375cb56bdc297e8231573'
gsh_final='4ec263ea72e8481f45825f063f87e2c08660730b404784b3e5bfd84639127f8f'
unidades=[]
for n,t in [(1264,'U-JEV-RAG'),(1265,'U-TAREA-1264'),(1266,'U-CIERRE-TAREAS')]:
    unidades.append({"id":t,"task_id":"TAREA-CICLO-"+str(n),"fase":fase,
        "hipotesis":"anclaje de tareas y Parte 0 del ciclo 220",
        "falsifier":"GATE-PLAN rojo o audit_reasoning <4",
        "comando":"cycle_audit_1266.py",
        "proof":{"archivo":"04_Evidencia_Correcciones/PROOF_CIERRE_1266.log",
                 "sha256":"e2fc37c0f1929bb001d3b6dcd7e88f82831ba7b3c191f51121868cebdf5dba73"}})
print(json.dumps(CA.registrar_auditoria_ciclo(ciclo,unidades,'a',gsh,gsh_final,
    {'changeset_id':nid,'veredicto':'RUNNER_FINAL','doble':'RUNNER_FINAL'}),ensure_ascii=False))
print('OK')

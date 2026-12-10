import sys, os, json
os.environ['TGD_RAIZ']='C:/Users/juancarlos/TGD/taller'
sys.path.insert(0,'C:/Users/juancarlos/TGD/taller/01_Motor_SSoT')
import tgd_cycle_audit as CA
nid=1267; ciclo=220; fase='F22-Q-V43'
gsh='4ec263ea72e8481f45825f063f87e2c08660730b404784b3e5bfd84639127f8f'
gsh_final='10094b3b8f083ac2ac8abb34889f5adb25afe9525ef0ebce78c4a2e88524e38d'
unidades=[{"id":"U-LIMPIEZA-H06","task_id":"TAREA-CICLO-1267","fase":fase,
    "hipotesis":"la arista TAREA-CICLO-1264 -> ADR-JEV-RAG-1263 es un extremo no declarado y se retira con motivo",
    "falsifier":"H06 sigue rojo o la arista no estaba activa",
    "comando":"cycle_audit_1267.py",
    "proof":{"archivo":"04_Evidencia_Correcciones/PROOF_LIMPIEZA_1267.log",
             "sha256":"b7ec3f83439c3833400149f52bf1afab1b9fed90ece82ffc7e3f0f4eb18e68b6"}}]
print(json.dumps(CA.registrar_auditoria_ciclo(ciclo,unidades,'a',gsh,gsh_final,
    {'changeset_id':nid,'veredicto':'RUNNER_FINAL','doble':'RUNNER_FINAL'}),ensure_ascii=False))
print('OK')

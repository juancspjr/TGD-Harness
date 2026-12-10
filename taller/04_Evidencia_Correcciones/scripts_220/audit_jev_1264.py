import sys, os, hashlib
os.environ['TGD_RAIZ']='C:/Users/juancarlos/TGD/taller'
sys.path.insert(0,'C:/Users/juancarlos/TGD/taller/01_Motor_SSoT')
import tgd_audit as A
nid=1264; ciclo=220; fase='F22-Q-V43'
pre_name='PROOF_JEV_RAG_1263B.log'
sha=hashlib.sha256(open('C:/Users/juancarlos/TGD/taller/04_Evidencia_Correcciones/'+pre_name,'rb').read()).hexdigest()
for fid,obj in [('PROOF-P0-'+str(nid),'Parte 0 . '+fase),
                ('PROOF-T11-'+str(nid),'T.11/T.12 . '+fase+' . JEV RAG acotado'),
                ('PROOF-ADV-'+str(nid),'bateria JEV real . '+fase+' . #'+str(nid))]:
    s=A.abrir_sesion(ciclo,'auditor','proof@jev',obj)
    A.registrar_hallazgo(s,fid,'test',obj,'JEV V2 RAG acotado y receipt real','audit_jev_1264.py',sha,'REPRODUCIDO',antes={'log':pre_name},despues={'changeset_id':nid,'battery_proof':{'bateria':'JEV-RAG-ACOTADO-1263','log':pre_name}},veredicto='VERDE')
    A.cerrar_sesion(s,'VERDE')
    print('registrado', fid)
print('OK')

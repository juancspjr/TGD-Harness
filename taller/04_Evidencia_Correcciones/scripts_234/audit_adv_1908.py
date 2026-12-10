import sys, os, hashlib
os.environ['TGD_RAIZ'] = 'C:/Users/juancarlos/TGD/taller'
sys.path.insert(0, 'C:/Users/juancarlos/TGD/taller/01_Motor_SSoT')
import tgd_audit as A

log = 'C:/Users/juancarlos/TGD/taller/04_Evidencia_Correcciones/BATERIA_OBS_1908.log'
sha = hashlib.sha256(open(log, 'rb').read()).hexdigest()
nid = 1908
objetivo = 'ADVERSARIAL-VERIFIED: bateria adversarial real sobre la mutacion de motor del changeset #1908'
sid = A.abrir_sesion(234, 'auditor', 'observacion@he234', objetivo)
A.registrar_hallazgo(
    sid, 'ADV-OBS-1908', 'test', objetivo,
    'La baterial paralela 8 workers sobre el GSH 6c4db8b2 corrio antes del cierre y registro [CONFORME]; el campo reservada_a pasa a lectura explicita por el extractor AST.',
    'tgd_battery_parallel.py --workers 8', sha, 'REPRODUCIDO',
    antes={'changeset': nid, 'bateria': 'bateria_parallel_8workers', 'log': 'BATERIA_OBS_1908.log'},
    despues={'changeset_id': nid, 'battery_proof': {'bateria': 'bateria_parallel_8workers', 'log': 'BATERIA_OBS_1908.log'}, 'sha256': sha},
    veredicto='VERDE')
A.cerrar_sesion(sid, 'VERDE')
print('registrado ADV-OBS-1908', sha[:12])

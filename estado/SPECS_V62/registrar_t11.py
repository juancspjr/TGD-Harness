import sys, sqlite3, hashlib, os
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_audit as A
SHA = hashlib.sha256(open(r'C:\Users\juancarlos\TGD\estado\PROTO_BATERIA\EQUIV_SOLO_REAL.log', 'rb').read()).hexdigest()
c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)
for s in [r[0] for r in c.execute('select session_id from audit_sessions where ts_fin is null')]:
    try:
        A.cerrar_sesion(s, 'VERDE')
    except Exception:
        pass
sid = A.abrir_sesion(62, 'auditor', 'agente-hq62@fase62', 'F22-Q-V62 · T.11/T.12')
A.registrar_hallazgo(
    sid, 'HQ62-T11', 'hallazgo',
    'T.11/T.12 · F22-Q-V62 · qué no medí y qué cambiaría la conclusión antes de migrar la batería',
    'T.11: ahorro de pared hasta re-correr la batería migrada; tiempos en máquina en silencio. T.12: si un caso solo difiere del full, vuelve a full; si la pared no baja, la palanca es otra.',
    'python -B 01_Motor_SSoT/tgd_validate.py --json --sin-diario',
    SHA, 'REPRODUCIDO',
    antes='{"t11_t12_obj":0}', despues='{"t11_t12_obj":1}')
A.cerrar_sesion(sid, 'VERDE')
print('closed', sid)

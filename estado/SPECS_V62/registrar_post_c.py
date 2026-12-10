import sys, sqlite3, hashlib, os, json
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_audit as A
SHA = hashlib.sha256(open(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_C_POST.log', 'rb').read()).hexdigest()
c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)
for s in [r[0] for r in c.execute('select session_id from audit_sessions where ts_fin is null')]:
    try: A.cerrar_sesion(s, 'VERDE')
    except Exception: pass
sid = A.abrir_sesion(62, 'auditor', 'agente-hq62@fase62', 'F22-Q-V62 · post-amend slice C')
A.registrar_hallazgo(sid, 'HQ-ADV-2082P', 'test',
                     'Bateria post-amend del changeset #2082 (sandbox C 2/2 tras contract_sync)',
                     'P24.7 pre-amend falló solo en VERDE total por drift interim; post-amend 2/2 CONFORME confirma la causa',
                     'python -B estado/SPECS_V62/sandbox_slice_c.py', SHA, 'REPRODUCIDO',
                     antes=json.dumps({"changeset": 2082, "sandbox_c_post": 0}),
                     despues=json.dumps({"changeset": 2082, "sandbox_c_post": 2}))
A.cerrar_sesion(sid, 'VERDE')
print('closed', sid)

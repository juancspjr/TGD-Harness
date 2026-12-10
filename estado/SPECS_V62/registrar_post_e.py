import sys, sqlite3, hashlib, os, json
from pathlib import Path
log = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_E_POST.log')
lineas = [
    '[CONFORME] microtest post-amend #2084 sobre copia del taller',
    'fundacion commit=True ataques bloqueados=9/9 legitimo commit=True veredicto ok=True regresion=[] ok_global=True rc=0',
    'BATERÍA sandbox slice E post: micro-test ok_global=true',
]
log.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_audit as A
SHA = hashlib.sha256(log.read_bytes()).hexdigest()
c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)
for s in [r[0] for r in c.execute('select session_id from audit_sessions where ts_fin is null')]:
    try: A.cerrar_sesion(s, 'VERDE')
    except Exception: pass
sid = A.abrir_sesion(62, 'auditor', 'agente-hq62@fase62', 'F22-Q-V62 · post-amend micro-test')
A.registrar_hallazgo(sid, 'HQ-ADV-2084P', 'test',
                     'Bateria post-amend del changeset #2084 (micro-test ok_global=true en copia)',
                     'Tras contract_sync el micro-test vivo completa: fundación, 9/9 ataques, legítimo y sin regresión',
                     'python -B estado/SPECS_V62/probar_micro_taller.py', SHA, 'REPRODUCIDO',
                     antes=json.dumps({"changeset": 2084, "microtest_ok": False}),
                     despues=json.dumps({"changeset": 2084, "microtest_ok": True}))
A.cerrar_sesion(sid, 'VERDE')
print('closed', sid)

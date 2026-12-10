import sys, sqlite3, hashlib, os, json
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_audit as A

EQUIV_SHA = hashlib.sha256(open(r'C:\Users\juancarlos\TGD\estado\PROTO_BATERIA\EQUIV_SOLO_REAL.log', 'rb').read()).hexdigest()
c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)
for s in [r[0] for r in c.execute('select session_id from audit_sessions where ts_fin is null')]:
    try:
        A.cerrar_sesion(s, 'VERDE')
    except Exception:
        pass
sid = A.abrir_sesion(62, 'auditor', 'agente-hq62@fase62', 'F22-Q-V62 · batería --solo + molde')
A.registrar_hallazgo(
    sid, 'HQ62-P0', 'hallazgo',
    'Parte 0 · F22-Q-V62 · la batería corre el validate completo (72 checks, ~20 s en copia) por cada caso que solo aserta 1 defecto: 97 tests = 7826 s de trabajo en 4 núcleos',
    'T.11 qué no medí: el ahorro de pared exacto hasta re-correr la batería migrada; el tiempo de validate en taller en silencio (hoy 18,1 s vs 10,8 s al cierre anterior, varianza declarada). T.12 qué cambiaría la conclusión: si al migrar un caso su detalle full difiere del solo, se revierte ese caso a full; si la batería migrada no baja de ~12 min, la palanca era otra (workers/copia), no el subconjunto.',
    'python -B 01_Motor_SSoT/tgd_validate.py --json --sin-diario',
    EQUIV_SHA, 'REPRODUCIDO',
    antes='{"changeset":2080,"hallazgo_parte0":0}',
    despues='{"changeset":2080,"hallazgo_parte0":1,"t11_t12":1,"log":"EQUIV_SOLO_REAL.log"}')
A.registrar_hallazgo(
    sid, 'HQ-ADV-2080', 'test',
    'Bateria del changeset #2080 (validate --solo: equivalencia full-vs-solo en copia)',
    'La mutación de motor en #2080 debe tener hallazgo tipo test; equivalencia detalle idéntico en 6 checks e id desconocido exit 2',
    'python -B estado/PROTO_BATERIA/equiv_solo_real.py',
    EQUIV_SHA, 'REPRODUCIDO',
    antes='{"changeset":2080,"hallazgo_test":0}',
    despues='{"changeset":2080,"hallazgo_test":1,"log":"EQUIV_SOLO_REAL.log"}')
A.cerrar_sesion(sid, 'VERDE')
print('closed', sid)

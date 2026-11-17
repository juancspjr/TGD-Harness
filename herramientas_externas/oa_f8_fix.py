# -*- coding: utf-8 -*-
"""O-A sandbox: fase explicita en el constructor + finding 'test' por changeset."""
from pathlib import Path
import py_compile

p = Path(r"C:\Users\juancarlos\TGD\sandbox\OA\01_Motor_SSoT\tgd_battery_f8.py")
s = p.read_text(encoding="utf-8")
# 1) fase explicita en el constructor
old = "ancla=True, id_tarea="
if "fase='F22-Q-V8.5', ancla=True" not in s:
    s = s.replace("s=G.construir('.', old.get('motivo',''), old.get('operations',[]), \"\n        \"ancla=True, id_tarea=",
                  "s=G.construir('.', old.get('motivo',''), old.get('operations',[]), \"\n        \"fase='F22-Q-V8.5', ancla=True, id_tarea=", 1)
# 2) helper de finding
HELPER = '''def _registrar_finding_oA(copia):
    """O-A: hallazgo 'test' que cita el changeset del fixture (ADV)."""
    return _py(copia, (
        "import hashlib, sqlite3, sys\\n"
        "sys.path.insert(0,'01_Motor_SSoT')\\n"
        "import tgd_audit as A\\n"
        "c=sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro',uri=True)\\n"
        "cid=c.execute('SELECT MAX(id) FROM changesets').fetchone()[0]\\n"
        "c.close()\\n"
        "sha=hashlib.sha256(open('04_Evidencia_Correcciones/BATTERY_O6.log','rb').read()).hexdigest()\\n"
        "sid=A.abrir_sesion(22,'auditor','fixture-oA','O-A')\\n"
        "A.registrar_hallazgo(sid, 'TEST-OA-'+str(cid), 'test', "
        "'Fixture O-A cubre #'+str(cid), 'si el ciclo no cierra, el ROJO se nombra', "
        "'fixture', sha, 'REPRODUCIDO', antes={'log':'04_Evidencia_Correcciones/BATTERY_O6.log'})\\n"
        "A.cerrar_sesion(sid,'VERDE')\\n"
        "print('FINDING_OK',cid)\\n"))


'''
if "_registrar_finding_oA" not in s:
    anchor = "def _linea(salida):"
    s = s.replace(anchor, HELPER + anchor, 1)
# 3) llamada tras el amend
old2 = "        paso1 = r1[0] == 0\n"
new2 = "        paso1 = r1[0] == 0\n        if paso1:\n            _registrar_finding_oA(copia)\n"
if "_registrar_finding_oA(copia)" not in s.split("paso1 = r1[0] == 0")[-1][:200]:
    s = s.replace(old2, new2, 1)
p.write_text(s, encoding="utf-8")
py_compile.compile(str(p), doraise=True)
print("f8 sandbox O-A patched")

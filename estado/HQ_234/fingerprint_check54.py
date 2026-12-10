import hashlib
import json
import sys
import time

sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
import tgd_common as C  # noqa: E402
import tgd_check_54 as M  # noqa: E402

conn = C.connect(readonly=True)
wl = M._whitelist(conn)
binds = {r[0]: r[1] for r in conn.execute("SELECT clave, valor FROM domain_bindings")}
normativos = ({r[0] for r in conn.execute("SELECT code FROM criteria")}
              | {r[0] for r in conn.execute("SELECT id FROM decisions")}
              | M._literales_semilla()
              | {"veredicto", "estado", "code", "id", "nombre", "ruta", "sha256",
                 "gsh", "fecha", "plazo", "motivo", "categoria", "tipo", "descripcion",
                 "rol", "writer", "tech", "severity", "criterion", "cotejo"})
valores = {v for v in binds.values()
           if len(str(v)) < 40 and " " not in str(v)
           and not str(v).startswith(("ADR-", "PDR-")) and v not in normativos}
hallazgos, examinados = [], 0
t0 = time.time()
for carpeta in (M.MOTOR, M.TALLER / "06_Herramientas_Auditor",
                M.TALLER / "09_Ejemplos", M.TALLER / "04_Evidencia_Correcciones"):
    if not carpeta.is_dir():
        continue
    for p in sorted(carpeta.rglob("*.py")):
        rel = C.canon(p.relative_to(M.TALLER))
        if M._es_historia(str(rel)) and carpeta != M.MOTOR:
            continue
        if str(rel) in wl:
            continue
        if M._es_fuente_normativa(p.name):
            continue
        examinados += 1
        hallazgos.extend(M._examinar_archivo(p.name, p.read_text(encoding="utf-8"),
                                             binds=binds, valores_dominio=valores))
dt = round(time.time() - t0, 2)
blob = json.dumps(hallazgos, ensure_ascii=False)
print('EXAMINADOS', examinados, 'HALLAZGOS', len(hallazgos), 'SEG', dt)
print('SHA', hashlib.sha256(blob.encode('utf-8')).hexdigest())
from collections import Counter
print('CLASES', dict(sorted(Counter(h[0] for h in hallazgos).items())))
C.cerrar_lector(conn)

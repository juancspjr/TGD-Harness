import json, sqlite3
from pathlib import Path
sem = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\instalador\nucleo\SEMILLA_V3.json').read_text(encoding='utf-8'))
seed_dec = set()
for spec in sem.values():
    for op in spec.get('operations', []):
        if op.get('op') == 'decision_upsert':
            seed_dec.add(op.get('id'))
seed_dec |= {'ADR-1100', 'ADR-1101', 'ADR-1102'}
print('seed decisions:', len(seed_dec))
db = Path(r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\hijo2\02_Base_Datos\tgd_core.db')
c = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
fk = c.execute("SELECT sql FROM sqlite_master WHERE name='entities'").fetchone()[0]
print('entities DDL:\n', fk[:800])
bad = []
for ruta, refs in c.execute("SELECT ruta_archivo, refs_nivel1 FROM contracts ORDER BY ruta_archivo"):
    autores = [a for a in (refs or '').split() if a.startswith(('ADR-', 'PDR-'))]
    primero = autores[0] if autores else 'ADR-010'
    if primero not in seed_dec:
        bad.append((ruta.split('/')[-1], primero, autores[:3]))
print('modulos con autor[0] no sembrado:', len(bad), 'de', c.execute("SELECT COUNT(*) FROM contracts").fetchone()[0])
for b in bad[:15]:
    print(' ', b)
print('hijos decisiones ya en db hijo2:', c.execute("SELECT COUNT(*) FROM decisions").fetchone()[0])
print('FK pragma en conexion nueva:', c.execute("PRAGMA foreign_keys").fetchone())

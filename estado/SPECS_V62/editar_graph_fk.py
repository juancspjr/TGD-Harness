from pathlib import Path
P = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\tgd_graph.py')
t = P.read_text(encoding='utf-8')

HELPER = '''def _ref_decision(cur, did):
    """FK-segura: la ref solo si la decisión existe en ESTA base. Una base
    recién fundada (hijo) no hereda el historial ADR del taller de origen:
    sin esto, derivar_grafo aborta por FK al primer amend en base fresca."""
    if did and cur.execute("SELECT 1 FROM decisions WHERE id=?", (did,)).fetchone():
        return did
    return None


def _derivar_registro(cur):'''
assert t.count('def _derivar_registro(cur):') == 1
t = t.replace('def _derivar_registro(cur):', HELPER, 1)

PAIRS = [
    # REGISTRO:DEUDAS (registro y cada deuda)
    ('                 _REGLAS_REGISTRO[0][3], None, "ADR-030"))',
     '                 _REGLAS_REGISTRO[0][3], None, _ref_decision(cur, "ADR-030")))'),
    ('                     None, "ADR-030"))',
     '                     None, _ref_decision(cur, "ADR-030")))'),
    # REGISTRO:SSOT_META (registro y cada clave)
    ('                 _REGLAS_REGISTRO[1][3], None, "ADR-033"))',
     '                 _REGLAS_REGISTRO[1][3], None, _ref_decision(cur, "ADR-033")))'),
    ('                     None, "ADR-033"))',
     '                     None, _ref_decision(cur, "ADR-033")))'),
    # criteria_insert: decisión del criterio
    ('                             None, cr.get("decision_id")))',
     '                             None, _ref_decision(cur, cr.get("decision_id")))'),
    # contract_sync: primer autor o fallback ADR-010
    ('                              None, (autores[0] if autores else "ADR-010")))',
     '                              None, _ref_decision(cur, autores[0] if autores else "ADR-010")))'),
]
for o, n in PAIRS:
    assert t.count(o) == 1, (o[:60], t.count(o))
    t = t.replace(o, n, 1)
P.write_text(t, encoding='utf-8', newline='')
print('graph FK edits ok')

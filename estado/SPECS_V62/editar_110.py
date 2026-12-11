from pathlib import Path
MOTOR = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')


def edit(fname, pairs):
    p = MOTOR / fname
    t = p.read_text(encoding='utf-8')
    for o, n, esperado in pairs:
        assert t.count(o) == esperado, (fname, o[:70], t.count(o), esperado)
        t = t.replace(o, n)
    p.write_text(t, encoding='utf-8', newline='')
    print(fname, 'ok bytes', p.stat().st_size)


# A) sincronizar: generadores precargados una vez
edit('tgd_contract_scan.py', [
    ('''    filas = 0
    vivos = set()
    for ruta in archivos_motor(directorio):''',
     '''    filas = 0
    vivos = set()
    # F22-Q-V62 (1.10): generadores precargados (antes un SELECT por archivo).
    _gen_previo = {r[0]: r[1] for r in conn.execute(
        "SELECT ruta_archivo, generador FROM contracts")}
    for ruta in archivos_motor(directorio):''', 1),
    ('''        previa = conn.execute(
            "SELECT generador FROM contracts WHERE ruta_archivo=?",
            (c["ruta_archivo"],)).fetchone()
        if previa is not None and previa[0] == "capability_declare":''',
     '''        if _gen_previo.get(c["ruta_archivo"]) == "capability_declare":''', 1),
])

# B) arbiter: clasificar+divergentes con una sola fila/_comparar
p = MOTOR / 'tgd_pattern_arbiter.py'
t = p.read_text(encoding='utf-8')
anchor = '    return _comparar(op, otype, shape)[1]\n'
assert t.count(anchor) == 1
helper = anchor + '''

def clasificar_y_divergentes(op, patron_id, cur=None):
    """(veredicto, divergentes) con UNA fila y UN _comparar (F22-Q-V62 1.10):
    el hook del amend llamaba clasificar_op + divergentes_de (2 queries +
    2 comparaciones por op variante). Misma logica: la fila es la de
    clasificar (activa/de forma), que patron_de ya garantizo activa."""
    filas = _fila_de_cur(
        "SELECT operation_type, canonical_shape FROM system_patterns "
        "WHERE patron_id=? AND estado='active' AND pattern_type='operation' "
        "AND operation_type IS NOT NULL", (patron_id,), cur)
    if filas is None:
        return None, []
    otype, shape_s = filas
    try:
        shape = json.loads(shape_s) if shape_s else {}
    except ValueError:
        shape = {}
    no_leidos, divergentes, faltan = _comparar(op, otype, shape)
    if no_leidos:
        return "divergente", divergentes
    if divergentes or faltan:
        return "variante", divergentes
    return "conforme", divergentes
'''
t = t.replace(anchor, helper, 1)
p.write_text(t, encoding='utf-8', newline='')
print('tgd_pattern_arbiter.py ok bytes', p.stat().st_size)

# C) graph: sets precargados + esperadas compartidas
edit('tgd_graph.py', [
    ('''def _ref_decision(cur, did):
    """FK-segura: la ref solo si la decisión existe en ESTA base. Una base
    recién fundada (hijo) no hereda el historial ADR del taller de origen:
    sin esto, derivar_grafo aborta por FK al primer amend en base fresca."""
    if did and cur.execute("SELECT 1 FROM decisions WHERE id=?", (did,)).fetchone():
        return did
    return None''',
     '''def _ref_decision(cur, did, _set=None):
    """FK-segura: la ref solo si la decisión existe en ESTA base. Una base
    recién fundada (hijo) no hereda el historial ADR del taller de origen:
    sin esto, derivar_grafo aborta por FK al primer amend en base fresca.
    Con _set (precargado por derivar_grafo) es pertenencia en memoria."""
    if _set is not None:
        return did if did in _set else None
    if did and cur.execute("SELECT 1 FROM decisions WHERE id=?", (did,)).fetchone():
        return did
    return None''', 1),
    ('def _derivar_registro(cur):', 'def _derivar_registro(cur, _decids=None):', 1),
    ('_ref_decision(cur, "ADR-030")', '_ref_decision(cur, "ADR-030", _decids)', 3),
    ('_ref_decision(cur, "ADR-033")', '_ref_decision(cur, "ADR-033", _decids)', 3),
    ('def derivar_grafo(cur, spec):', 'def derivar_grafo(cur, spec, _out_esperadas=None):', 1),
    ('''    cs_id = cur.execute("SELECT MAX(id) FROM changesets").fetchone()[0] or 0
    # (1) criteria_insert''',
     '''    cs_id = cur.execute("SELECT MAX(id) FROM changesets").fetchone()[0] or 0
    # F22-Q-V62 (1.10): decisiones precargadas una vez para _ref_decision.
    _decids = {r[0] for r in cur.execute("SELECT id FROM decisions")}
    # (1) criteria_insert''', 1),
    ('None, _ref_decision(cur, cr.get("decision_id")))',
     'None, _ref_decision(cur, cr.get("decision_id"), _decids))', 1),
    ('''        for ruta, refs, conex in cur.execute(''',
     '''        _ents = {r[0] for r in cur.execute("SELECT id FROM entities")}
        for ruta, refs, conex in cur.execute(''', 1),
    ('            existe = cur.execute("SELECT 1 FROM entities WHERE id=?", (base,)).fetchone()',
     '            existe = base in _ents', 1),
    ('''                if cur.rowcount:
                    n_nodos += 1
            # aristas autoriza (refs) y usa (imports) — no-huérfano por''',
     '''                if cur.rowcount:
                    n_nodos += 1
                _ents.add(base)
            # aristas autoriza (refs) y usa (imports) — no-huérfano por''', 1),
    ('None, _ref_decision(cur, autores[0] if autores else "ADR-010"))',
     'None, _ref_decision(cur, autores[0] if autores else "ADR-010", _decids))', 1),
    ('                if not _ref_decision(cur, a):',
     '                if not _ref_decision(cur, a, _decids):', 1),
    ('''                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (base, imp, "usa"))''',
     '''                if _out_esperadas is not None:
                    _out_esperadas.add((base, imp))
                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (base, imp, "usa"))''', 1),
    ('    _n_reg, _a_reg, _h_reg = _derivar_registro(cur)',
     '    _n_reg, _a_reg, _h_reg = _derivar_registro(cur, _decids)', 1),
    ('def reparar_derivacion_usa(cur):', 'def reparar_derivacion_usa(cur, _esperadas=None):', 1),
    ('''    esperadas = set()
    for ruta, conex in cur.execute(
            "SELECT ruta_archivo, conexiones FROM contracts ORDER BY ruta_archivo").fetchall():
        base = ruta.split("/")[-1]
        for imp in (conex or "").split():
            esperadas.add((base, imp))''',
     '''    # F22-Q-V62 (1.10): si derivar_grafo ya calculo las esperadas en esta tx
    # se comparten (mismo conjunto); en solitario se recalcula como siempre.
    if _esperadas is None:
        esperadas = set()
        for ruta, conex in cur.execute(
                "SELECT ruta_archivo, conexiones FROM contracts ORDER BY ruta_archivo").fetchall():
            base = ruta.split("/")[-1]
            for imp in (conex or "").split():
                esperadas.add((base, imp))
    else:
        esperadas = _esperadas''', 1),
])

# D) amend: hook F16 combinado + cache patron_de + esperadas compartidas
edit('tgd_amend.py', [
    ('''            _exitos16, _props16 = set(), []''',
     '''            _exitos16, _props16 = set(), []
            _pid_cache16 = {}''', 1),
    ('''                _pid16 = _arb.patron_de(_u16[1], cur=cur)
                if _pid16 is None:
                    continue
                _v16 = _arb.clasificar_op(_u16[0], _pid16, cur=cur)
                if _v16 == "conforme":
                    _exitos16.add(_pid16)
                elif _v16 == "variante":
                    _dv16 = _arb.divergentes_de(_u16[0], _pid16, cur=cur)''',
     '''                if _u16[1] in _pid_cache16:
                    _pid16 = _pid_cache16[_u16[1]]
                else:
                    _pid16 = _arb.patron_de(_u16[1], cur=cur)
                    _pid_cache16[_u16[1]] = _pid16
                if _pid16 is None:
                    continue
                _v16, _dv16 = _arb.clasificar_y_divergentes(_u16[0], _pid16, cur=cur)
                if _v16 == "conforme":
                    _exitos16.add(_pid16)
                elif _v16 == "variante":''', 1),
    ('''        _nodos_g, _aristas_g, _hechos_g = tgd_graph.derivar_grafo(cur, spec)''',
     '''        _esp_usa16 = set()
        _nodos_g, _aristas_g, _hechos_g = tgd_graph.derivar_grafo(
            cur, spec, _out_esperadas=_esp_usa16)''', 1),
    ('''            _rep_g = tgd_graph.reparar_derivacion_usa(cur)''',
     '''            _rep_g = tgd_graph.reparar_derivacion_usa(cur, _esp_usa16)''', 1),
])
print('editar_110 ok')

from pathlib import Path
P = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\tgd_checkpoints.py')
t = P.read_text(encoding='utf-8')


def rep(old, new, n=1):
    global_t = t
    assert global_t.count(old) == n, (old[:70], global_t.count(old))
    return global_t.replace(old, new, n)


# --- 1) _validar_fila: canon una vez + cob/art/cuerpo precargados opcionales ---
old_vf = '''def _validar_fila(conn, fila):
    problemas = []
    bid = str(fila.get("block_id", "?"))
    if set(fila) != set(COLUMNAS_BLOQUE):
        return ["CHECKPOINT_SCHEMA_DRIFT:checkpoint_blocks"]
    try:
        cuerpo = _cargar_cuerpo(fila["cuerpo_json"])
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        return [f"CHECKPOINT_BODY_JSON_INVALIDO:{bid}:{exc}"]
    if fila["cuerpo_json"] != _canon(cuerpo):
        problemas.append("CHECKPOINT_BODY_NONCANONICAL:" + bid)'''
new_vf = '''def _validar_fila(conn, fila, _cob=None, _art=None, _cuerpo=None):
    # F22-Q-V62 (1.3): _cob/_art/_cuerpo precargados por verificar() (mismos
    # datos que _cobertura_db/_artefactos_db/_cargar_cuerpo; canon una vez).
    problemas = []
    bid = str(fila.get("block_id", "?"))
    if set(fila) != set(COLUMNAS_BLOQUE):
        return ["CHECKPOINT_SCHEMA_DRIFT:checkpoint_blocks"]
    if _cuerpo is None:
        try:
            cuerpo = _cargar_cuerpo(fila["cuerpo_json"])
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            return [f"CHECKPOINT_BODY_JSON_INVALIDO:{bid}:{exc}"]
        canon = _canon(cuerpo)
    else:
        cuerpo, _exc = _cuerpo
        if _exc is not None:
            return [f"CHECKPOINT_BODY_JSON_INVALIDO:{bid}:{_exc}"]
        canon = _canon(cuerpo)
    if fila["cuerpo_json"] != canon:
        problemas.append("CHECKPOINT_BODY_NONCANONICAL:" + bid)'''
assert t.count(old_vf) == 1
t = t.replace(old_vf, new_vf, 1)

old_hash = '''        esperado = hashlib.sha256(_canon(cuerpo).encode("utf-8")).hexdigest()'''
new_hash = '''        esperado = hashlib.sha256(canon.encode("utf-8")).hexdigest()'''
assert t.count(old_hash) == 1
t = t.replace(old_hash, new_hash, 1)

old_cob = '''        cobertura = sorted((_sin_id(x) for x in _cobertura_db(conn, bid)), key=_canon)'''
new_cob = '''        cobertura = sorted((_sin_id(x) for x in (_cob if _cob is not None else _cobertura_db(conn, bid))), key=_canon)'''
assert t.count(old_cob) == 1
t = t.replace(old_cob, new_cob, 1)

old_art = '''        artefactos = sorted((_sin_id(x) for x in _artefactos_db(conn, bid)), key=_canon)'''
new_art = '''        artefactos = sorted((_sin_id(x) for x in (_art if _art is not None else _artefactos_db(conn, bid))), key=_canon)'''
assert t.count(old_art) == 1
t = t.replace(old_art, new_art, 1)

# --- 2) helper de precarga + verificar_cadena con previo ---
old_vc_head = '''def verificar_cadena(conn):
    """Problemas de seq/prev_hash/cuerpo/columnas/hash/firma, en orden de seq."""
    if not _existe(conn, "checkpoint_blocks"):
        return ["CHECKPOINT_SCHEMA_AUSENTE:checkpoint_blocks"]
    problemas = []'''
new_vc_head = '''def _precargar_cp(conn):
    """Precarga unica para verificar() (F22-Q-V62 1.3): cobertura y artefactos
    agrupados por bloque, cuerpos parseados una vez (con su error), findings
    y rowids por scope. Mismos datos que las queries por-fila originales."""
    cob = {}
    for fila in conn.execute(
            "SELECT id,block_id,scope,key_from,key_to,sha256,n_items "
            "FROM checkpoint_coverage ORDER BY id"):
        d = dict(zip(("id", "block_id", "scope", "key_from", "key_to",
                      "sha256", "n_items"), fila))
        cob.setdefault(d["block_id"], []).append(d)
    art = {}
    for fila in conn.execute(
            "SELECT id,block_id,kind,source_path,snapshot_path,sha256,bytes,finding_id "
            "FROM checkpoint_artifacts ORDER BY id"):
        d = dict(zip(("id", "block_id", "kind", "source_path", "snapshot_path",
                      "sha256", "bytes", "finding_id"), fila))
        art.setdefault(d["block_id"], []).append(d)
    cuerpos = {}
    cuerpos_art = {}
    for bid, texto in conn.execute("SELECT block_id,cuerpo_json FROM checkpoint_blocks"):
        try:
            cuerpo = _cargar_cuerpo(texto)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            cuerpos[bid] = (None, str(exc))
        else:
            cuerpos[bid] = (cuerpo, None)
            cuerpos_art[bid] = cuerpo
    hay_findings = _existe(conn, "audit_findings")
    findings = ({r[0] for r in conn.execute("SELECT finding_id FROM audit_findings")}
                if hay_findings else set())
    rowids = {}
    for scope in SCOPES:
        if _existe(conn, scope):
            rowids[scope] = [int(r[0]) for r in conn.execute(
                f"SELECT rowid FROM {scope} ORDER BY rowid")]
    abiertas = ([int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions WHERE veredicto='EN_CURSO' ORDER BY rowid")]
        if _existe(conn, "audit_sessions") else [])
    sesiones_ids = ([int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions WHERE veredicto!='EN_CURSO' ORDER BY rowid")]
        if _existe(conn, "audit_sessions") else [])
    bloques_ids = ({r[0] for r in conn.execute("SELECT block_id FROM checkpoint_blocks")}
                   if _existe(conn, "checkpoint_blocks") else set())
    sesiones_todas = ([int(r[0]) for r in conn.execute(
        "SELECT rowid FROM audit_sessions ORDER BY rowid")]
        if _existe(conn, "audit_sessions") else [])
    return {"cob": cob, "art": art, "cuerpos": cuerpos, "cuerpos_art": cuerpos_art,
            "hay_findings": hay_findings, "findings": findings, "rowids": rowids,
            "abiertas": abiertas, "sesiones_ids": sesiones_ids,
            "sesiones_todas": sesiones_todas, "bloques_ids": bloques_ids}


def verificar_cadena(conn, _previo=None):
    """Problemas de seq/prev_hash/cuerpo/columnas/hash/firma, en orden de seq."""
    if not _existe(conn, "checkpoint_blocks"):
        return ["CHECKPOINT_SCHEMA_AUSENTE:checkpoint_blocks"]
    if _previo is None:
        _previo = _precargar_cp(conn)
    problemas = []'''
assert t.count(old_vc_head) == 1
t = t.replace(old_vc_head, new_vc_head, 1)

old_vf_call = '''        problemas.extend(_validar_fila(conn, fila))'''
new_vf_call = '''        problemas.extend(_validar_fila(
            conn, fila, _previo["cob"].get(bid, []), _previo["art"].get(bid, []),
            _previo["cuerpos"].get(bid, (None, "sin cuerpo precargado"))))'''
assert t.count(old_vf_call) == 1
t = t.replace(old_vf_call, new_vf_call, 1)

P.write_text(t, encoding='utf-8', newline='')
print('part 1 ok (precarga + cadena)')

from pathlib import Path
P = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\tgd_checkpoints.py')
t = P.read_text(encoding='utf-8')

if '\nimport bisect\n' not in t:
    assert '\nimport json\n' in t
    t = t.replace('\nimport json\n', '\nimport bisect\nimport json\n', 1)


def replace_between(start_marker, end_marker, new_text):
    global t
    i = t.index(start_marker)
    j = t.index(end_marker, i)
    t = t[:i] + new_text + t[j:]


NEW_COB = '''def verificar_cobertura(conn, _previo=None):
    # F22-Q-V62 (1.3): preloads por scope (rowids una carga + bisect, maximo
    # izado, abiertas por bisect, block_ids en set). Los appends duplicados
    # de GAP se conservan: verificar() deduplica al final como siempre.
    if not _esquema_completo(conn):
        return ["CHECKPOINT_SCHEMA_AUSENTE"]
    if _previo is None:
        _previo = _precargar_cp(conn)
    problemas = []
    filas = sorted((fila for lst in _previo["cob"].values() for fila in lst),
                   key=lambda x: x["id"])
    for fila in filas:
        if not _cobertura_valida(_sin_id(fila)):
            problemas.append("CHECKPOINT_COVERAGE_BODY_INVALIDO:id_" + str(fila["id"]))
        if fila["block_id"] not in _previo["bloques_ids"]:
            problemas.append("CHECKPOINT_COVERAGE_ORPHAN:" + str(fila["block_id"]))
    for scope in SCOPES:
        entradas = sorted((x for x in filas if x["scope"] == scope),
                          key=lambda x: (x["key_from"], x["key_to"], x["id"]))
        prev_to = 0
        for x in entradas:
            if x["key_from"] <= prev_to:
                problemas.append(f"CHECKPOINT_COVERAGE_OVERLAP:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            prev_to = max(prev_to, x["key_to"])
        if scope not in _previo["rowids"]:
            problemas.append("CHECKPOINT_SCOPE_AUSENTE:" + scope)
            continue
        ids_todos = _previo["rowids"][scope]
        max_rowid = ids_todos[-1] if ids_todos else 0
        abiertas_lista = _previo["abiertas"] if scope == "audit_sessions" else []
        for x in entradas:
            lo = bisect.bisect_left(ids_todos, x["key_from"])
            hi = bisect.bisect_right(ids_todos, x["key_to"])
            ids = ids_todos[lo:hi]
            if len(ids) != x["n_items"]:
                problemas.append(f"CHECKPOINT_COVERAGE_GAP:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if max_rowid < x["key_to"]:
                problemas.append(f"CHECKPOINT_COVERAGE_TRUNCATED:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if ids != list(range(x["key_from"], x["key_to"] + 1)):
                problemas.append(f"CHECKPOINT_COVERAGE_GAP:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if _hash_rango(conn, scope, x["key_from"], x["key_to"]) != x["sha256"]:
                problemas.append(f"CHECKPOINT_COVERAGE_HASH_MISMATCH:{scope}:"
                                 f"{x['key_from']}_{x['key_to']}")
            if scope == "audit_sessions":
                abiertas = (bisect.bisect_right(abiertas_lista, x["key_to"])
                            - bisect.bisect_left(abiertas_lista, x["key_from"]))
                if abiertas:
                    problemas.append(f"CHECKPOINT_SESSION_SEALED_OPEN:{scope}:"
                                     f"{x['key_from']}_{x['key_to']}")
        if scope in SCOPES_APPEND:
            intervalos = [(x["key_from"], x["key_to"]) for x in entradas]
            cubierto = max((x["key_to"] for x in entradas), default=0)
            for rowid in _no_cubiertos(ids_todos, intervalos):
                codigo = ("CHECKPOINT_TAIL_UNSEALED" if rowid > cubierto
                          else "CHECKPOINT_COVERAGE_GAP")
                problemas.append(f"{codigo}:{scope}:rowid_{rowid}")
        else:
            intervalos = [(x["key_from"], x["key_to"]) for x in entradas]
            for rowid in _no_cubiertos(_previo["sesiones_ids"], intervalos):
                problemas.append(f"CHECKPOINT_COVERAGE_GAP:audit_sessions:rowid_{rowid}")
    return problemas


'''
replace_between('def verificar_cobertura(conn):', 'def verificar_artefactos(conn', NEW_COB)

NEW_ART = '''def verificar_artefactos(conn, artifact_root=None, _previo=None):
    # F22-Q-V62 (1.3): cuerpos/findings precargados si vienen de verificar();
    # en solitario se precargan aqui una vez (antes: _existe + SELECT por
    # artefacto, y cuerpos re-parseados tambien en la cadena).
    if not _esquema_completo(conn):
        return ["CHECKPOINT_SCHEMA_AUSENTE"]
    problemas = []
    root = Path(artifact_root) if artifact_root is not None else _raiz_artefactos()
    if _previo is not None:
        cuerpos = _previo["cuerpos_art"]
        hay_findings = _previo["hay_findings"]
        findings_ids = _previo["findings"]
    else:
        cuerpos = {}
        for (bid, texto) in conn.execute("SELECT block_id,cuerpo_json FROM checkpoint_blocks"):
            try:
                cuerpos[bid] = _cargar_cuerpo(texto)
            except (TypeError, ValueError, json.JSONDecodeError):
                continue
        hay_findings = _existe(conn, "audit_findings")
        findings_ids = ({r[0] for r in conn.execute("SELECT finding_id FROM audit_findings")}
                        if hay_findings else set())
    actuales_por_bloque = {}
    cur = conn.execute("SELECT " + ",".join(COLUMNAS_ARTEFACTOS) +
                       " FROM checkpoint_artifacts ORDER BY id")
    for valores in cur.fetchall():
        fila = dict(zip(COLUMNAS_ARTEFACTOS, valores))
        bid = fila["block_id"]
        actuales_por_bloque.setdefault(bid, []).append(_sin_id(fila))
        if bid not in cuerpos:
            problemas.append("CHECKPOINT_ARTIFACT_ORPHAN:" + str(bid))
        if not _artefacto_valido(_sin_id(fila)):
            problemas.append("CHECKPOINT_ARTIFACT_BODY_INVALIDO:" + str(bid))
        problemas.extend(_problemas_archivo(_sin_id(fila), root))
        finding = fila.get("finding_id")
        if finding is not None and hay_findings:
            if finding not in findings_ids:
                problemas.append("EVIDENCE_FINDING_MISSING:" + str(finding))
    for bid, cuerpo in cuerpos.items():
        declarados = sorted(cuerpo.get("artefactos", []), key=_canon)
        actuales = sorted(actuales_por_bloque.get(bid, []), key=_canon)
        if declarados != actuales:
            problemas.append("CHECKPOINT_BODY_ARTIFACT_MISMATCH:" + str(bid))
        if cuerpo.get("kind") == "evidence" and not declarados:
            problemas.append("EVIDENCE_SNAPSHOT_MISSING:" + str(bid))
        if cuerpo.get("kind") != "evidence" and declarados:
            problemas.append("CHECKPOINT_ARTIFACT_KIND_INVALIDO:" + str(bid))
    return problemas


'''
replace_between('def verificar_artefactos(conn, artifact_root=None):', 'def verificar(conn, artifact_root=None, legacy_metadata=None):', NEW_ART)

NEW_VER = '''def verificar_sesiones(conn, legacy_metadata=None, _reporte=None):
    return (_reporte if _reporte is not None
            else estado_sesiones(conn, legacy_metadata))["problems"]


def _verificar_full(conn, artifact_root=None, legacy_metadata=None):
    """Problemas + reporte de sesiones calculado una sola vez (F22-Q-V62 1.3):
    verificar() y check() comparten precarga y estado_sesiones."""
    legacy_metadata = _legado_para_check(conn, legacy_metadata)
    if not _esquema_completo(conn):
        if _version(conn) < 15:
            return [], estado_sesiones(conn, legacy_metadata)
        return _problemas_esquema(conn), None
    previo = _precargar_cp(conn)
    problemas = []
    problemas.extend(_problemas_esquema(conn))
    problemas.extend(verificar_inventario_inmutable(conn))
    problemas.extend(verificar_cadena(conn, previo))
    reporte = estado_sesiones(conn, legacy_metadata)
    problemas.extend(verificar_sesiones(conn, legacy_metadata, _reporte=reporte))
    problemas.extend(verificar_cobertura(conn, previo))
    problemas.extend(verificar_artefactos(conn, artifact_root, previo))
    return list(dict.fromkeys(problemas)), reporte


def verificar(conn, artifact_root=None, legacy_metadata=None):
    """Lista completa de problemas; sin truncamiento que oculte veredictos."""
    return _verificar_full(conn, artifact_root, legacy_metadata)[0]


'''
# verificar_sesiones actual (wrapper de 2 lineas) + verificar: reemplazar ambos
i = t.index('def verificar_sesiones(conn, legacy_metadata=None):')
j = t.index('def check(cur, legacy_metadata=None):', i)
t = t[:i] + NEW_VER + t[j:]

OLD_CHECK_TAIL = '''    problemas = verificar(conn, legacy_metadata=legacy_metadata)
    if problemas:
        return False, " · ".join(problemas)
    reporte = estado_sesiones(conn, legacy_metadata)'''
NEW_CHECK_TAIL = '''    problemas, reporte = _verificar_full(conn, legacy_metadata=legacy_metadata)
    if problemas:
        return False, " · ".join(problemas)'''
assert t.count(OLD_CHECK_TAIL) == 1
t = t.replace(OLD_CHECK_TAIL, NEW_CHECK_TAIL, 1)

P.write_text(t, encoding='utf-8', newline='')
print('part 2 ok (cobertura/artefactos/verificar/check)')

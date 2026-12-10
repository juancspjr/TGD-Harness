from pathlib import Path
P = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\tgd_graph.py')
t = P.read_text(encoding='utf-8')
PAIRS = [
    ('''    cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                "VALUES (?,?,?)", ("ADR-030", "REGISTRO:DEUDAS", "autoriza"))
    if cur.rowcount:
        n_aristas += 1''',
     '''    if _ref_decision(cur, "ADR-030"):
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,?)", ("ADR-030", "REGISTRO:DEUDAS", "autoriza"))
        if cur.rowcount:
            n_aristas += 1'''),
    ('''    cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                "VALUES (?,?,?)", ("ADR-033", "REGISTRO:SSOT_META", "autoriza"))
    if cur.rowcount:
        n_aristas += 1''',
     '''    if _ref_decision(cur, "ADR-033"):
        cur.execute("INSERT OR IGNORE INTO dependencies (origen,destino,tipo_arista) "
                    "VALUES (?,?,?)", ("ADR-033", "REGISTRO:SSOT_META", "autoriza"))
        if cur.rowcount:
            n_aristas += 1'''),
    ('''            for a in fuentes:
                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (a, base, "autoriza"))''',
     '''            for a in fuentes:
                if not _ref_decision(cur, a):
                    continue
                cur.execute("INSERT OR IGNORE INTO dependencies "
                            "(origen, destino, tipo_arista) VALUES (?,?,?)",
                            (a, base, "autoriza"))'''),
]
for o, n in PAIRS:
    assert t.count(o) == 1, (o[:60], t.count(o))
    t = t.replace(o, n, 1)
P.write_text(t, encoding='utf-8', newline='')
print('graph edge guards ok')

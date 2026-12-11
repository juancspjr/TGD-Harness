from pathlib import Path
MOTOR = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')


def edit(fname, pairs):
    p = MOTOR / fname
    t = p.read_text(encoding='utf-8')
    for o, n, esperado in pairs:
        assert t.count(o) == esperado, (fname, o[:70], t.count(o), esperado)
        t = t.replace(o, n)
    p.write_text(t, encoding='utf-8', newline='')
    print(fname, 'ok, bytes', p.stat().st_size)


WITH_OPEN = '''        with open(os.path.join(C.BASE_DIR, fuente), encoding="utf-8") as f:
            arbol = _ast.parse(f.read())'''
CACHED = '''        arbol = _SCAN.arbol_cacheado(os.path.join(C.BASE_DIR, fuente))'''

edit('tgd_preflight.py', [
    ('import tgd_common as C', 'import tgd_common as C\nimport tgd_contract_scan as _SCAN', 1),
    ('''        ruta = os.path.join(C.BASE_DIR, fuente)
        with open(ruta, encoding="utf-8") as f:
            arbol = ast.parse(f.read())''',
     '''        ruta = os.path.join(C.BASE_DIR, fuente)
        arbol = _SCAN.arbol_cacheado(ruta)''', 1),
    (WITH_OPEN, CACHED, 2),
])

edit('tgd_diagnostic_check.py', [
    (WITH_OPEN,
     '''        import tgd_contract_scan as _SCAN
        arbol = _SCAN.arbol_cacheado(os.path.join(C.BASE_DIR, fuente))''', 2),
])

edit('tgd_pattern_arbiter.py', [
    ('    arbol = ast.parse(_leer_modulo(ruta))',
     '''    import tgd_contract_scan as _SCAN
    arbol = _SCAN.arbol_cacheado(ruta)''', 1),
])
print('editar_19 ok')

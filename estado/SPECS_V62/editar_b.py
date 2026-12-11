from pathlib import Path
MOTOR = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')

COMPILE_SNIPPET = '''    # F22-Q-V62 (B2): hash-pyc de esta copia (mismo mecanismo seguro que la
    # bateria principal: CHECKED_HASH; si falla, los subprocesos recompilan).
    subprocess.run([sys.executable, "-c",
                    "import py_compile; from pathlib import Path; "
                    "[py_compile.compile(str(p), invalidation_mode="
                    "py_compile.PycInvalidationMode.CHECKED_HASH, quiet=2) "
                    "for p in Path('01_Motor_SSoT').glob('*.py')]"],
                   cwd=os.path.join(d, "taller"), capture_output=True, text=True, timeout=300)
'''

HELPER = '''def _ejecutar_una(par):
    # F22-Q-V62 (B1): cada test de familia en su propio proceso (aisla
    # sys.modules/sys.path, que algunos tests manipulan en proceso).
    idx, (pid, desc, fn) = par
    try:
        ok, detalle = fn()
    except Exception as exc:
        ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
    return idx, {"id": pid, "ataque": desc, "observado": detalle, "conforme": bool(ok)}


'''

# --- f15 ---
p = MOTOR / 'tgd_battery_f15.py'
t = p.read_text(encoding='utf-8')
old_ret = '''    return d, os.path.join(d, "taller")'''
assert t.count(old_ret) == 1
t = t.replace(old_ret, COMPILE_SNIPPET + old_ret, 1)
old_loop = '''    resultados, conformes = [], 0
    for pid, desc, fn in PRUEBAS_P28:
        try:
            ok, detalle = fn()
        except Exception as exc:
            ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
        conformes += 1 if ok else 0
        resultados.append({"id": pid, "ataque": desc, "observado": detalle,
                           "conforme": bool(ok)})
        print(f"[{'CONFORME' if ok else 'FALLA'}] {pid} · {desc}", file=sys.stderr)
        print(f"          {detalle}", file=sys.stderr)'''
new_loop = '''    resultados = [None] * len(PRUEBAS_P28)
    from concurrent.futures import ProcessPoolExecutor as _PPE
    with _PPE(max_workers=3) as _ex:
        for _idx, _res in _ex.map(_ejecutar_una, enumerate(PRUEBAS_P28)):
            resultados[_idx] = _res
    conformes = sum(1 for r in resultados if r["conforme"])
    for r in resultados:
        print(f"[{'CONFORME' if r['conforme'] else 'FALLA'}] {r['id']} · {r['ataque']}", file=sys.stderr)
        print(f"          {r['observado']}", file=sys.stderr)'''
assert t.count(old_loop) == 1
t = t.replace(old_loop, new_loop, 1)
assert t.count('def main():') == 1
t = t.replace('def main():', HELPER + 'def main():', 1)
p.write_text(t, encoding='utf-8', newline='')
print('f15 ok bytes', p.stat().st_size)

# --- f16 ---
p = MOTOR / 'tgd_battery_f16.py'
t = p.read_text(encoding='utf-8')
assert t.count(old_ret) == 1
t = t.replace(old_ret, COMPILE_SNIPPET + old_ret, 1)
old_loop16 = '''    resultados, conformes = [], 0
    for pid, desc, fn in PRUEBAS_P29_P32:
        try:
            ok, detalle = fn()
        except Exception as exc:
            ok, detalle = False, f"error de la prueba ({type(exc).__name__}: {exc})"
        conformes += 1 if ok else 0
        resultados.append({"id": pid, "ataque": desc, "observado": detalle,
                           "conforme": bool(ok)})
        print(f"[{'CONFORME' if ok else 'FALLA'}] {pid} · {desc}", file=sys.stderr)
        print(f"          {detalle}", file=sys.stderr)'''
new_loop16 = '''    resultados = [None] * len(PRUEBAS_P29_P32)
    from concurrent.futures import ProcessPoolExecutor as _PPE
    with _PPE(max_workers=3) as _ex:
        for _idx, _res in _ex.map(_ejecutar_una, enumerate(PRUEBAS_P29_P32)):
            resultados[_idx] = _res
    conformes = sum(1 for r in resultados if r["conforme"])
    for r in resultados:
        print(f"[{'CONFORME' if r['conforme'] else 'FALLA'}] {r['id']} · {r['ataque']}", file=sys.stderr)
        print(f"          {r['observado']}", file=sys.stderr)'''
assert t.count(old_loop16) == 1, t.count(old_loop16)
t = t.replace(old_loop16, new_loop16, 1)
assert t.count('def main():') == 1
t = t.replace('def main():', HELPER + 'def main():', 1)
p.write_text(t, encoding='utf-8', newline='')
print('f16 ok bytes', p.stat().st_size)

# --- B3: scheduling LPT en el padre paralelo ---
p = MOTOR / 'tgd_battery_parallel.py'
t = p.read_text(encoding='utf-8')
old = '''        futs = [ex.submit(_worker, p) for p in otros_payloads]'''
new = '''        # F22-Q-V62 (B3): scheduling LPT — primero las caras segun el artefacto
        # previo (heuristica de orden, no asercion); el resultado se ordena por
        # idx al final igual que siempre.
        try:
            _prev = {q["id"]: q.get("segundos", 0) for q in json.load(open(
                os.path.join(B.RAIZ, "04_Evidencia_Correcciones", "tgd_logs_v7_5",
                             "11_pruebas_activas_v7_5.json"), encoding="utf-8-sig")).get("pruebas", [])}
        except Exception:
            _prev = {}
        otros_ordenados = sorted(otros_payloads, key=lambda p: -_prev.get(p[1], 0))
        futs = [ex.submit(_worker, p) for p in otros_ordenados]'''
assert t.count(old) == 1
t = t.replace(old, new, 1)
p.write_text(t, encoding='utf-8', newline='')
print('parallel ok bytes', p.stat().st_size)

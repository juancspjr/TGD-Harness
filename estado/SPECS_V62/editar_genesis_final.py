from pathlib import Path
P = Path(r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\instalador\nucleo\01_Motor_SSoT\tgd_activar_hijo.py')
t = P.read_text(encoding='utf-8')
marker = '# cierre de publicación V3 (F22-Q-V62): vistas + índice + manifiesto'
i = t.index(marker)
assert t.rstrip().endswith('sys.exit(0 if ok and neg_ok and pos_ok and arr_ok and h07_ok else 1)')
NEW_TAIL = '''# cierre de publicación V3 (F22-Q-V62), orden medido por sus consecuencias:
# 1) manifiesto PUBLICADO (--publicar: sin el flag tgd_manifest solo imprime
#    la ayuda y sale 0 — NEW-02 nacía roto porque nunca se publicaba);
# 2) entrega OBS-1 como ZIP real en el PADRE del proyecto (ahí lo busca
#    OBS-1: raíz/entregas del workspace), con el manifiesto publicado dentro;
# 3) dataset PREFLIGHT reconciliado a 0=0 CON reset de la secuencia
#    AUTOINCREMENT (borrar filas sin reset deja MAX(id) futuro descuadrado
#    del conteo jsonl para siempre: medido en el micro-test del hijo);
# 4) vistas + índice + manifiesto FINAL sobre el estado ya cerrado
#    (TGD_07 cuenta deliverables y el dataset: generarlos antes los deja
#    rancios — H01).
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_manifest.py --publicar")
print("[ACTIVAR] tgd_manifest.py:", ("ok" if code == 0 else out[-200:]))

import zipfile as _zipf
_zip_ruta = os.path.join(os.path.dirname(RAIZ), "V3_INSTALACION")
_EXCL_ZIP = {"venv_juez", "restore", "__pycache__", "node_modules"}
with _zipf.ZipFile(_zip_ruta, "w", _zipf.ZIP_DEFLATED) as _z:
    for _dirpath, _dirs, _files in os.walk(RAIZ):
        _dirs[:] = [d for d in _dirs if d not in _EXCL_ZIP]
        for _fn in _files:
            if _fn == "LLAVE_HIJO.txt" or _fn.endswith(".pyc"):
                continue
            _full = os.path.join(_dirpath, _fn)
            _rel = os.path.relpath(_full, RAIZ).replace(os.sep, "/")
            _z.write(_full, "taller/" + _rel)
conn = C.connect()
C.abrir_sesion_escritura(conn)
_gsh = C.state_hash(conn)
_cs = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
_zip_sha = C.file_sha256(_zip_ruta)
conn.execute("INSERT INTO deliverables (nombre, sha256, gsh, changeset_id) "
             "VALUES (?,?,?,?)", ("V3_INSTALACION", _zip_sha, _gsh, _cs))
conn.execute("UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'",
             (C.state_hash(conn),))
C.cerrar_sesion_escritura(conn)
C.checkpoint_cerrado(conn)
print("[ACTIVAR] entrega V3_INSTALACION registrada (ZIP) · GSH %s…" % _gsh[:16])

# dataset de intentos de la propia instalación: nace reconciliado (0 = 0,
# con secuencia reseteada). La evidencia de los intentos de génesis vive en
# este log de instalación; el dataset del hijo arranca limpio.
conn = C.connect()
C.abrir_sesion_escritura(conn)
conn.execute("DELETE FROM preflight_rejects")
conn.execute("DELETE FROM sqlite_sequence WHERE name='preflight_rejects'")
C.cerrar_sesion_escritura(conn)
_jl = os.path.join(RAIZ, "04_Evidencia_Correcciones", "preflight_rejected.jsonl")
if os.path.exists(_jl):
    open(_jl, "w", encoding="utf-8").close()
print("[ACTIVAR] dataset PREFLIGHT reconciliado (0=0 al nacer)")

# publicación final sobre el estado cerrado (vistas cuentan entrega y
# dataset: van DESPUÉS, con su manifiesto `--publicar`)
for _tool, _extra in (("tgd_generate_views.py", ""),
                      ("tgd_connections_index.py", ""),
                      ("tgd_manifest.py", " --publicar")):
    code, out = subprocess.getstatusoutput(
        sys.executable + " 01_Motor_SSoT/" + _tool + _extra)
    print("[ACTIVAR] %s:" % _tool, ("ok" if code == 0 else out[-200:]))

# micro-test de 5 minutos sobre el estado ya publicado
code, out = subprocess.getstatusoutput(
    sys.executable + " 01_Motor_SSoT/tgd_microtest_f11.py")
ok = '"ok": true' in out
print("[ACTIVAR] micro-test:", ("ok 9/9" if ok else out[-300:]))
sys.exit(0 if ok and neg_ok and pos_ok and arr_ok and h07_ok else 1)
'''
t2 = t[:i] + NEW_TAIL
P.write_text(t2, encoding='utf-8', newline='')
print('tail de genesis reemplazado')

# -*- coding: utf-8 -*-
"""O1/O2 · retirar la rama inerte + positiva de ventana + AUSENCIA/SUCIA re-corridas
+ el MISMO payload dispara H02 (expected==fired)."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "OB5"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
# el guard de OB4 + retiro de la rama inerte
P4 = R / "sandbox" / "OB4" / "01_Motor_SSoT" / "tgd_battery.py"
P = D / "01_Motor_SSoT" / "tgd_battery.py"
s = P4.read_text(encoding="utf-8")
OLD = '''    # LADO PUBLICACION ATRASADA: la cadena avanzo y el meta no (o al reves)
    if g_meta != g_cad:
        raise RuntimeError(f"PUBLICACION_ATRASADA: ssot_meta {g_meta[:16]} != cadena {g_cad[:16]} "
                           "— el estado publicado no es el de la cadena")'''
NEW = '''    # INVARIANTE (ADR-087): el modo de fallo "publicacion atrasada" NO EXISTE con el
    # ancla encadenada — el amend actualiza ssot_meta.GLOBAL_STATE_HASH y la fila de
    # changesets en la MISMA transaccion, y ssot_meta entra en el hash recalculado.
    # No se consulta el manifiesto: se firma en el cierre, DESPUES del amend, y
    # usarlo dispararia la guarda en la ventana legitima pre-publicacion."""
    _ = g_meta  # se conserva para el mensaje de BASE_SUCIA; no hay rama propia'''
assert OLD in s, "no se encontro la rama inerte"
s = s.replace(OLD, NEW, 1)
P.write_text(s, encoding="utf-8")
import py_compile
py_compile.compile(str(P), doraise=True)
print("rama inerte retirada | compila")
# MEDIR: el payload de base sucia -> H02 en el taller copiado
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import os
os.chdir(D)
import tgd_common as C
def sesion(f):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn); f(conn); C.cerrar_sesion_escritura(conn)
    finally:
        try: C.checkpoint_cerrado(conn)
        except Exception: pass
def val():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"],
                       cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in reversed((r.stdout or "").splitlines()):
        if line.strip().startswith("{"):
            try: return json.loads(line)
            except Exception: pass
    return {}
sesion(lambda c: c.execute("INSERT INTO stores (id, name, writer, description) "
                           "VALUES ('cap:mcp_grafos.py','x','P1','x')"))
d = val()
h02 = next((r for r in d.get("rojos", []) if r.get("code") == "H02"), None)
res = {"H02": {"expected": "ROJO", "fired": bool(h02), "detalle": (h02 or {}).get("detalle", "")[:200]},
       "rojos": [r.get("code") for r in d.get("rojos", [])]}
print(json.dumps(res, ensure_ascii=False, indent=1))
(R / "estado" / "O2_H02_NEGATIVA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

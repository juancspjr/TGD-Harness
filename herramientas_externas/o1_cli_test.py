# -*- coding: utf-8 -*-
"""O1 · dos lados + ausencia del CLI del manifiesto, en el sandbox O1O2."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

D = Path(sys.argv[1]).resolve()
MAN = D / "02_Base_Datos" / "STATE_MANIFEST.json"
PY = sys.executable
res = {}


def sha():
    return hashlib.sha256(MAN.read_bytes()).hexdigest() if MAN.is_file() else None


def run(args):
    r = subprocess.run([PY, "-B", "01_Motor_SSoT/tgd_manifest.py"] + args, cwd=str(D),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


# 0) publicar una vez en el sandbox para tener un estado VERDE de referencia
c, o = run(["--publicar"])
res["publicar_inicial"] = {"exit": c, "tail": o.splitlines()[-1][:100] if o else ""}

# 1) --help: exit 0, no escribe
h0 = sha(); c, o = run(["--help"]); h1 = sha()
res["help"] = {"exit": c, "sha_igual": h0 == h1, "uso": "usage:" in o.lower() or "opciones" in o.lower()}

# 2) sin argumentos: no publica
h0 = sha(); c, o = run([]); h1 = sha()
res["sin_args"] = {"exit": c, "sha_igual": h0 == h1, "no_firmo": "publicado y FIRMADO" not in o}

# 3) flag desconocido: exit 2, no escribe
h0 = sha(); c, o = run(["--inventado"]); h1 = sha()
res["flag_desconocido"] = {"exit": c, "sha_igual": h0 == h1}

# 4) mutuamente excluyentes
h0 = sha(); c, o = run(["--verificar", "--publicar"]); h1 = sha()
res["ambos"] = {"exit": c, "sha_igual": h0 == h1}

# 5) verificar sin drift: VERDE y bytes idénticos
h0 = sha(); c, o = run(["--verificar"]); h1 = sha()
res["verificar_verde"] = {"exit": c, "sha_igual": h0 == h1, "linea": o.splitlines()[-1][:120] if o else ""}

# 6) drift de estado: INSERT stores con sesion del motor -> ROJO con codigo, sin escribir
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
conn = C.connect()
try:
    C.abrir_sesion_escritura(conn)
    conn.execute("INSERT INTO stores (id, name, writer, description) "
                 "VALUES ('cap:o1_drift.py','x','P1','x')")
    C.cerrar_sesion_escritura(conn)
finally:
    try:
        C.checkpoint_cerrado(conn)
    except Exception:
        pass
h0 = sha(); c, o = run(["--verificar"]); h1 = sha()
res["verificar_drift"] = {"exit": c, "sha_igual": h0 == h1,
                          "codigo": "MANIFEST_STATE_MISMATCH" if "MANIFEST_STATE_MISMATCH" in o else o.splitlines()[-1][:120]}
# limpiar el drift en el sandbox (por la puerta del motor, es una copia)
conn = C.connect()
try:
    C.abrir_sesion_escritura(conn)
    conn.execute("DELETE FROM stores WHERE id='cap:o1_drift.py'")
    C.cerrar_sesion_escritura(conn)
finally:
    try:
        C.checkpoint_cerrado(conn)
    except Exception:
        pass
os.chdir(Path(r"C:\Users\juancarlos\TGD"))
os.remove(D / "02_Base_Datos" / "STATE_MANIFEST.json")
c, o = run(["--verificar"]); h_after = MAN.is_file()
res["ausencia"] = {"exit": c, "no_escribio": not h_after,
                   "codigo": "MANIFEST_MISSING" if "MANIFEST_MISSING" in o else o.splitlines()[-1][:120]}
print(json.dumps(res, ensure_ascii=False, indent=1))
Path(r"C:\Users\juancarlos\TGD\estado\O1_CLI_LADOS.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

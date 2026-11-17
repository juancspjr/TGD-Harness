# -*- coding: utf-8 -*-
"""O4 · sha del generador: positivo (sin editar) y negativo (herramienta editada sin registro)."""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
TOOL = R / "herramientas_externas" / "od_estado.py"
TMP = R / "sandbox" / "O4_GEN"
if TMP.exists():
    shutil.rmtree(TMP)
TMP.mkdir(parents=True)
sha_original = hashlib.sha256(TOOL.read_bytes()).hexdigest()
(TMP / "CHECKPOINT_VERAZ.json").write_text(json.dumps({
    "generador": {"ruta": "herramientas_externas/od_estado.py", "sha256": sha_original}},
    ensure_ascii=False, indent=1), encoding="utf-8")
# copia editada (un comentario) — sin volver a registrar
EDIT = R / "sandbox" / "od_estado_editado.py"
s = TOOL.read_text(encoding="utf-8") + "\n# edicion clandestina O4\n"
EDIT.write_text(s, encoding="utf-8")


def run(tool, args):
    r = subprocess.run([sys.executable, "-B", str(tool)] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


c1, o1 = run(TOOL, ["--verificar", "--estado-dir", str(TMP)])
c2, o2 = run(EDIT, ["--verificar", "--estado-dir", str(TMP)])
res = {
    "positivo_sin_editar": {"exit": c1, "salida": o1[:300]},
    "negativo_editado": {"exit": c2, "salida": o2[:300],
                         "codigo": "GENERADOR_NO_REGISTRADO" if "GENERADOR_NO_REGISTRADO" in o2 else None},
    "sha_original": sha_original, "sha_editado": hashlib.sha256(EDIT.read_bytes()).hexdigest(),
}
print(json.dumps(res, ensure_ascii=False, indent=1))
(R / "estado" / "O4_GENERADOR.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                               encoding="utf-8")

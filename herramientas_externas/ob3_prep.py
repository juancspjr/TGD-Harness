# -*- coding: utf-8 -*-
"""O-B' · snapshot por corrida (fuente inmutable) + ancla al GSH DECLARADO del resguardo.
Dos lados: artefacto -> ROJO por suma; fresco -> el snapshot nace del estado vivo."""
import json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "OB3"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
P = D / "01_Motor_SSoT" / "tgd_battery.py"
s = P.read_text(encoding="utf-8")
# reemplaza el _copia actual por: snapshot por corrida + ancla al GSH declarado
i = s.find("def _copia():")
j = s.find("\n\ndef _aborta(", i)
assert i > 0 and j > i
NUEVO = '''_SNAP = []


def _gsh_recalculado(raiz):
    """state_hash RECALCULADO desde la base, en subproceso (no contamina sys.modules)."""
    r = subprocess.run([sys.executable, "-B", "-c",
                        "import sys; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C; "
                        "c = C.connect(readonly=True); print(C.state_hash(c))"],
                       cwd=raiz, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None
    out = (r.stdout or "").strip()
    return out.splitlines()[-1] if out else None


def _gsh_declarado():
    """Ancla EXTERNA: el GSH declarado por el ultimo resguardo (fuera de la BD)."""
    est = os.path.join(os.path.dirname(RAIZ), "estado")
    for nombre in ("CAP05_RESGUARDO.json", "LOTE2_RESGUARDO.json", "LOTE1_RESGUARDO.json"):
        p = os.path.join(est, nombre)
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as f:
                    d = json.load(f)
                if d.get("gsh_vivo"):
                    return d["gsh_vivo"]
            except (OSError, ValueError):
                continue
    return None


def _snapshot_raiz():
    if _SNAP:
        return _SNAP[0]
    d = tempfile.mkdtemp(prefix="tgd_snap_")
    dst = os.path.join(d, "taller")
    shutil.copytree(RAIZ, dst, ignore=_ignorar_copias)
    _snapshot_db(RAIZ, dst)
    g_snap = _gsh_recalculado(dst)
    g_decl = _gsh_declarado()
    if g_snap and g_decl and g_snap != g_decl:
        raise RuntimeError(
            f"FIXTURE_BASE_NO_ANCLADA: el estado de la base ({g_snap[:16]}) != GSH declarado en el "
            f"resguardo ({g_decl[:16]}) — base sucia o publicacion atrasada")
    _SNAP.append(dst)
    return dst


def _copia():
    base = _snapshot_raiz()
    tmp = tempfile.mkdtemp(prefix="tgd_adversarial_")
    copia = os.path.join(tmp, "TGD_Audit_Package")
    shutil.copytree(base, copia, ignore=_ignorar_copias)
    g0, g1 = _gsh_db(base), _gsh_db(copia)
    if g0 and g1 and g0 != g1:
        raise RuntimeError(f"FIXTURE_BASE_INCONSISTENTE: la copia nace con GSH {g1[:16]} != base {g0[:16]}")
    return tmp, copia'''
P.write_text(s[:i] + NUEVO + s[j:], encoding="utf-8")
print("_copia reescrita con snapshot por corrida | bytes:", P.stat().st_size)
r = subprocess.run([sys.executable, "-B", "-c",
                    "import sys,os; sys.path.insert(0,'01_Motor_SSoT'); import tgd_battery as B; "
                    "a=B._copia()[1]; b=B._copia()[1]; print('DOS COPIAS OK', a!=b)"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
print((r.stdout or "").strip()[:300], (r.stderr or "")[-300:])

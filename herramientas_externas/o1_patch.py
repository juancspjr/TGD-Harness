# -*- coding: utf-8 -*-
"""O1 · fixtures con --json: reportan el codigo de cada ROJO (no un conteo).
Uso: python o1_patch.py <raiz> [--apply]"""
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1]).resolve()
APPLY = "--apply" in sys.argv[2:]
SOLO = next((a for a in sys.argv[2:] if not a.startswith("--")), None)

HELPER = '''def _rojos(salida):
    """O1: codigos de cada ROJO del payload --json de tgd_validate (linea final)."""
    import json as _j
    for l in reversed((salida or "").splitlines()):
        s = l.strip()
        if s.startswith("{"):
            try:
                d = _j.loads(s)
            except ValueError:
                continue
            return [str(r.get("code")) for r in d.get("rojos", []) if isinstance(r, dict)]
    return []


'''

PATCHES = {
    "tgd_battery_f8.py": {
        "helper_before": "def _linea(salida):",
        "validate": ('"tgd_validate.py")],', '"tgd_validate.py"), "--json"],', 1),
        "insert": ("        paso3 = (rv[0] == 0",
                   "        rojos6 = _rojos(rvalida[1])\n        paso3 = (rv[0] == 0"),
        "detail": ("f\"{'VERDE total con NEW-06 VERDE' if paso3 else 'ROJO: ' + _linea(rvalida[1])}; \"",
                   "f\"{'VERDE total con NEW-06 VERDE' if paso3 else 'ROJO: ' + _linea(rvalida[1])}; rojos={rojos6}; \""),
    },
    "tgd_battery_f10.py": {
        "helper_before": "def _linea(salida):",
        "validate": ('"tgd_validate.py")],', '"tgd_validate.py"), "--json"],', 2),
        "insert": ("        ok = h02_verde and sin_stale and verde_total",
                   "        rojos7 = _rojos(r_val2[1])\n        ok = h02_verde and sin_stale and verde_total"),
        "detail": ("f\"{'VERDE total' if verde_total else _linea(r_val2[1])} \"",
                   "f\"{'VERDE total' if verde_total else _linea(r_val2[1])} rojos={rojos7} \""),
    },
    "tgd_battery_f11b.py": {
        "helper_before": "def _verde_total(salida):",
        "validate": ('"tgd_validate.py")],', '"tgd_validate.py"), "--json"],', 3),
        "insert": ("        ok = (cpre == 0 and spre.get(\"estado\") == \"APROBADO\"",
                   "        rojos25 = _rojos(vs)\n        ok = (cpre == 0 and spre.get(\"estado\") == \"APROBADO\""),
        "detail": ("f\"{'VERDE total' if _verde_total(vs) else '(cifra: ' + str(vs.split('VERDICTO:')[-1][:20]) + ')'} \"",
                   "f\"{'VERDE total' if _verde_total(vs) else '(cifra: ' + str(vs.split('VEREDICTO:')[-1][:20]) + ')'} rojos={rojos25} \""),
    },
    "tgd_battery_f11d.py": {
        "helper_before": "def _verde_total(salida):",
        "validate": ('"tgd_validate.py")],', '"tgd_validate.py"), "--json"],', 1),
        "insert": ("        ok = (c_pre == 0 and c_jev == 0",
                   "        rojos27 = _rojos(s_val)\n        ok = (c_pre == 0 and c_jev == 0"),
        "detail": ("f\"{'VERDE total' if _verde_total(s_val) else s_val[-40:]} — el \"",
                   "f\"{'VERDE total' if _verde_total(s_val) else s_val[-40:]} rojos={rojos27} — el \""),
    },
}

for nombre, p in PATCHES.items():
    if SOLO and SOLO not in nombre:
        continue
    f = RAIZ / "01_Motor_SSoT" / nombre
    s = f.read_text(encoding="utf-8")
    if "_rojos" in s:
        print(nombre, "ya parcheado")
        continue
    anchor = p["helper_before"]
    assert anchor in s, (nombre, "helper anchor")
    s = s.replace(anchor, HELPER + anchor, 1)
    old, new, n = p["validate"]
    assert s.count(old) >= n, (nombre, "validate", s.count(old), n)
    s = s.replace(old, new, n)
    oi, ni = p["insert"]
    assert oi in s, (nombre, "insert anchor")
    s = s.replace(oi, ni, 1)
    od, nd = p["detail"]
    assert od in s, (nombre, "detail anchor")
    s = s.replace(od, nd, 1)
    if APPLY:
        f.write_text(s, encoding="utf-8")
    print(nombre, "ESCRITO" if APPLY else "pendiente", len(s), "B")

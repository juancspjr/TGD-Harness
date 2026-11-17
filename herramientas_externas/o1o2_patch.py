# -*- coding: utf-8 -*-
"""O1+O2 · parche: --verificar read-only / --publicar explícito / sin-args no escribe
+ ruta del escritor f16 a evidencia viva + lector memoria + llamadores con --publicar.
Uso: python o1o2_patch.py <raiz_taller> [--apply]"""
import hashlib, re, sys
from pathlib import Path

RAIZ = Path(sys.argv[1]).resolve()
APPLY = "--apply" in sys.argv[2:]
MOTOR = RAIZ / "01_Motor_SSoT"
HERR = RAIZ / "06_Herramientas_Auditor"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def edit(rel, pares, counts=None):
    p = RAIZ / rel
    s = p.read_text(encoding="utf-8")
    orig = s
    for old, new in pares:
        n = s.count(old)
        if n == 0:
            raise SystemExit(f"NO MATCH en {rel}: {old[:70]!r}")
        s = s.replace(old, new)
    if s != orig:
        if APPLY:
            p.write_text(s, encoding="utf-8")
        print(f"{rel}: {'ESCRITO' if APPLY else 'pendiente'} · {len(orig)} -> {len(s)} B · "
              f"sha {sha(p)[:16] if APPLY else '(sin escribir)'}")
    else:
        print(f"{rel}: sin cambios")


# ── 1) tgd_manifest.py ───────────────────────────────────────────────────────
man = RAIZ / "01_Motor_SSoT" / "tgd_manifest.py"
s = man.read_text(encoding="utf-8")
if "def _verificar()" not in s:
    s = s.replace("import datetime\n", "import argparse\nimport datetime\n", 1)
    s = s.replace("def main():\n    conn = C.connect(readonly=True)",
                  "def _publicar():\n    conn = C.connect(readonly=True)", 1)
    OLD_END = '''    print(f"   firma HMAC-SHA256                   : {manifiesto['firma']['digest'][:16]}…")


if __name__ == "__main__":
    main()'''
    NEW_END = '''    print(f"   firma HMAC-SHA256                   : {manifiesto['firma']['digest'][:16]}…")


def _verificar():
    """Verifica la firma HMAC y TODAS las anclas SIN escribir un byte (O1).
    Delega en el juez (check_new02): misma verdad, sin duplicar la lógica."""
    conn = C.connect(readonly=True)
    try:
        import tgd_checks_v2 as V
        ok, detalle = V.check_new02(conn.cursor())
    finally:
        C.cerrar_lector(conn)
    print(f"[MANIFEST] {'VERDE' if ok else 'ROJO'}: {detalle}")
    return 0 if ok else 1


def main():
    """--verificar (solo lectura) | --publicar (escritura explícita).
    Sin argumentos NO publica: imprime el uso y sale 0. Un flag desconocido
    aborta en argparse (exit 2) sin tocar el manifiesto (O1)."""
    ap = argparse.ArgumentParser(
        description="STATE_MANIFEST.json: verificar (solo lectura) o publicar y firmar.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--verificar", action="store_true",
                   help="verifica la firma HMAC y las anclas SIN escribir")
    g.add_argument("--publicar", action="store_true",
                   help="publica y FIRMA el manifiesto (escritura explícita)")
    args = ap.parse_args()
    if args.verificar:
        return _verificar()
    if args.publicar:
        return _publicar()
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())'''
    if OLD_END not in s:
        raise SystemExit("tgd_manifest.py: no se encontró el cierre esperado")
    s = s.replace(OLD_END, NEW_END, 1)
    s = s.replace('"python3 01_Motor_SSoT/tgd_manifest.py            → re-publica y RE-FIRMA',
                  '"python3 01_Motor_SSoT/tgd_manifest.py --publicar  → re-publica y RE-FIRMA; '
                  '--verificar comprueba sin escribir', 1)
    if APPLY:
        man.write_text(s, encoding="utf-8")
    print(f"tgd_manifest.py: {'ESCRITO' if APPLY else 'pendiente'} · {len(s)} B")
else:
    print("tgd_manifest.py: ya parcheado")

# ── 2) f16 escribe en evidencia VIVA; memoria lee la misma ruta ─────────────
edit("01_Motor_SSoT/tgd_battery_f16.py", [(
    '        os.makedirs(os.path.join(RAIZ, "04_Evidencia_Correcciones"), exist_ok=True)\n'
    '        with open(os.path.join(RAIZ, "04_Evidencia_Correcciones", "p29_f16_bateria.log"),',
    '        # O2: la salida de medición va a la evidencia VIVA (excluida del ancla),\n'
    '        # no al set estable: correr la batería no puede romper NEW-02.\n'
    '        _dir_viva = os.path.join(RAIZ, "04_Evidencia_Correcciones", "tgd_logs_v7_5")\n'
    '        os.makedirs(_dir_viva, exist_ok=True)\n'
    '        with open(os.path.join(_dir_viva, "p29_f16_bateria.log"),')])
edit("01_Motor_SSoT/tgd_memory.py", [(
    '    ruta = os.path.join(os.path.dirname(C.DB_PATH), "..",\n'
    '                        "04_Evidencia_Correcciones", "p29_f16_bateria.log")',
    '    ruta = os.path.join(os.path.dirname(C.DB_PATH), "..",\n'
    '                        "04_Evidencia_Correcciones", "tgd_logs_v7_5",\n'
    '                        "p29_f16_bateria.log")')])

# ── 3) llamadores: el publicador exige --publicar explícito ─────────────────
REG_A = re.compile(r'(os\.path\.join\("01_Motor_SSoT", "tgd_manifest\.py"\))\]')
REG_B = re.compile(r'("01_Motor_SSoT/tgd_manifest\.py")\]')
REG_C = re.compile(r'(os\.path\.join\(MOTOR, "tgd_manifest\.py"\))\]')
ESPERADO = {
    "01_Motor_SSoT/tgd_battery.py": ("A", 2),
    "01_Motor_SSoT/tgd_battery_f8.py": ("A", 1),
    "01_Motor_SSoT/tgd_battery_f10.py": ("A", 4),
    "01_Motor_SSoT/tgd_battery_f11b.py": ("A", 1),
    "01_Motor_SSoT/tgd_battery_f11d.py": ("A", 1),
    "01_Motor_SSoT/tgd_microtest_f11.py": ("A", 2),
    "01_Motor_SSoT/tgd_battery_f16.py": ("B", 1),
    "01_Motor_SSoT/tgd_evolve.py": ("B", 1),
    "01_Motor_SSoT/tgd_sanitize.py": ("B", 1),
    "06_Herramientas_Auditor/tgd_cierre_sesion.py": ("B", 1),
    "01_Motor_SSoT/tgd_orchestrator.py": ("C", 2),
}
for rel, (tipo, n) in ESPERADO.items():
    p = RAIZ / rel
    s = p.read_text(encoding="utf-8")
    reg = {"A": REG_A, "B": REG_B, "C": REG_C}[tipo]
    s2 = reg.sub(r'\1, "--publicar"]', s)
    hechas = len(reg.findall(s))
    if hechas != n:
        raise SystemExit(f"{rel}: esperaba {n} llamadas, encontré {hechas}")
    if s2 != s:
        if APPLY:
            p.write_text(s2, encoding="utf-8")
        print(f"{rel}: {hechas} llamada(s) + --publicar · "
              f"{'ESCRITO' if APPLY else 'pendiente'}")
    else:
        print(f"{rel}: ya parcheado")

# ── 4) tgd_package.py: el publicador del paquete pasa el flag ───────────────
edit("01_Motor_SSoT/tgd_package.py", [(
    '        for script in paso:\n'
    '            code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", script)])',
    '        for script in paso:\n'
    '            argv = [sys.executable, os.path.join("01_Motor_SSoT", script)]\n'
    '            if script == "tgd_manifest.py":\n'
    '                argv.append("--publicar")\n'
    '            code, out = correr(argv)')])

# ── 5) documentación viva: el comando verdadero ─────────────────────────────
edit("01_Motor_SSoT/tgd_generate_views.py", [(
    'python3 tgd_manifest.py        # publica y FIRMA STATE_MANIFEST.json (HMAC, ADR-015)',
    'python3 tgd_manifest.py --publicar  # publica y FIRMA STATE_MANIFEST.json (HMAC, ADR-015); '
    '--verificar comprueba sin escribir')])

print("PARCHE COMPLETO" if APPLY else "SIMULACIÓN COMPLETA (sin escribir)")

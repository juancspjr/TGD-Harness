# -*- coding: utf-8 -*-
"""V01 · B02: verifica UTF-8 limpio de los logs del lote (sin ejecutar nada del core)."""
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
files = [
 R / "taller" / "04_Evidencia_Correcciones" / "BATTERY_V86_LOTE.log",
 R / "sandbox" / "V86_test" / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log",
]
for f in files:
    b = f.read_bytes()
    print("---", f.relative_to(R), "| bytes:", len(b))
    print("  BOM:", b[:3] == b"\xef\xbb\xbf", "| null bytes:", b.count(b"\x00"))
    try:
        t = b.decode("utf-8")
        print("  utf-8: OK | U+FFFD:", t.count("\ufffd"))
        print("  muestra:", t.splitlines()[3][:100] if len(t.splitlines()) > 3 else "")
    except UnicodeDecodeError as e:
        print("  utf-8: FALLA", e)

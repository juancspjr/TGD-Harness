# -*- coding: utf-8 -*-
"""O6/D5 · P26.10: el sha esperado se toma de los BYTES del archivo (CRLF en Windows),
no de la cadena con \\n. La aserción (el snapshot conserva el sha exacto) no cambia."""
from pathlib import Path

p = Path(r"C:\Users\juancarlos\TGD\sandbox\O6\01_Motor_SSoT\tgd_battery_f11c.py")
s = p.read_text(encoding="utf-8")
OLD_A = '''        with open(objetivo, "w", encoding="utf-8") as f:
            f.write(contenido)
        c_sol, s_sol = _solicitar(copia, comando="borrar grafo prueba")'''
NEW_A = '''        with open(objetivo, "w", encoding="utf-8") as f:
            f.write(contenido)
        # D5 (Windows): el archivo se escribe en modo texto (CRLF); el sha
        # esperado es el de sus BYTES reales, no el de la cadena con \\n.
        import hashlib as _h
        sha_real = _h.sha256(open(objetivo, "rb").read()).hexdigest()
        c_sol, s_sol = _solicitar(copia, comando="borrar grafo prueba")'''
OLD_B = '''        import hashlib as _h
        sha_real = _h.sha256(contenido.encode()).hexdigest()'''
NEW_B = ''''''
for o, n in ((OLD_A, NEW_A), (OLD_B, NEW_B)):
    if o not in s:
        raise SystemExit("no se encontró el bloque P26.10 esperado")
    s = s.replace(o, n, 1)
p.write_text(s, encoding="utf-8")
print("P26.10 portabilizado")

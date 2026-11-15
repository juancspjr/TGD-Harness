# -*- coding: utf-8 -*-
"""R0/P25.23 · mecanica exacta: el split usa 'VERDICTO:' (sin E) y la salida dice 'VEREDICTO:'."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
t = (R / "estado" / "BAT_0B_VALIDATES.txt").read_text(encoding="utf-8", errors="ignore")
cuerpo = t.split("=== RUN ")[3].partition("===\n")[2]
print("salida contiene 'VEREDICTO:' :", "VEREDICTO:" in cuerpo)
print("salida contiene 'VERDICTO:'  :", "VERDICTO:" in cuerpo)
print("codigo del test:", "vs.split('VERDICTO:')[-1][:20]")
print("con el token del codigo (sin E) :", repr(cuerpo.split("VERDICTO:")[-1][:20]))
print("con el token correcto (VEREDICTO):", repr(cuerpo.split("VEREDICTO:")[-1][:20]))
print("primera linea de la salida     :", repr(cuerpo.splitlines()[0][:40]))
res = {"token_codigo": "VERDICTO:", "token_salida": "VEREDICTO:",
       "split_codigo": cuerpo.split("VERDICTO:")[-1][:20],
       "split_correcto": cuerpo.split("VEREDICTO:")[-1][:20],
       "mecanica": ("el token del split omite la E: no hay coincidencia, [-1] es la salida ENTERA y [:20] "
                    "toma la cabecera '====...' — no es un parser que 'lee mal el conteo', es un split que "
                    "nunca parte y muestra el encabezado; el veredicto real si estaba en la salida"),
       "consecuencia": "el diagnostico oculto que validate SI habia emitido veredicto; el aserto _verde_total (regex correcta) no se ve afectado"}
(R / "estado" / "BAT_JSON_P25_23.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

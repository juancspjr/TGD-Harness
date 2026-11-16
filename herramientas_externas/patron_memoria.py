# -*- coding: utf-8 -*-
"""Anexo a memoria: el patrón 'causa reportada != mecanismo que dispara' con sus 3 casos medidos."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "patron: causa != mecanismo")
import hashlib
casos = [("R0/ADV", "el changeset del test declara motor sin proof", "el instrumento mutado (tgd_validate.py)"),
         ("P25.23", "el parser lee mal el conteo", "split con token sin E que nunca parte"),
         ("J2", "ROJO sin rojos[] detectado", "el invariante aritmetico SUMA"),
         ("P26.2", "defecto del broker (token 0)", "prerequisito del fixture ausente: H-B confirmada (token EMITIDO)")]
det = json.dumps(casos, ensure_ascii=False)
A.registrar_hallazgo(sid, "PATRON-CAUSA-NO-ES-MECANISMO", "hallazgo",
    "Patron: causa reportada != mecanismo que dispara (4 casos medidos en la sesion)",
    "toda negativa/ROJO debe registrar expected_code y fired_code; si difieren, el diagnostico no esta armado",
    "4 casos: " + det, hashlib.sha256(det.encode()).hexdigest(), "REPRODUCIDO",
    despues={"regla": "R4 identidad del disparo", "caso_actual": "OBJ0 H-B confirmada con token EMITIDO"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("hallazgo registrado con 4 casos")

# -*- coding: utf-8 -*-
"""V86 · registra el hallazgo TEST que cita el changeset del lote (check 51).
Uso: python -B v86_audit_test.py <target_dir> <changeset_id> <log_name>
"""
import sys, hashlib, os
from pathlib import Path

target = Path(sys.argv[1]).resolve()
cid = int(sys.argv[2])
log_name = sys.argv[3]
os.chdir(target)
sys.path.insert(0, str(target / "01_Motor_SSoT"))
import tgd_audit as A

log_path = target / "04_Evidencia_Correcciones" / log_name
h = hashlib.sha256(log_path.read_bytes()).hexdigest()
sid = A.abrir_sesion(22, "auditor", "agente-propietario",
                     "F22-Q-V8.5 r3 lote P01-P10 (sandbox P11 VERDE)")
A.registrar_hallazgo(
    sid, f"TEST-F22-Q-V8.5-CS{cid}", "test",
    objetivo=(f"Bateria V86_LOTE (log {log_name} [CONFORME]) cubre el changeset "
              f"#{cid}: lote P01-P10 (contract_sync 44 + router sin crash + "
              "PATTERN_CONFORMANCE fail-closed + tarjeta veraz + journal fresco)."),
    hipotesis="la bateria adversarial del motor pasa con los 9 archivos del lote",
    comando="python -B -c \"import tgd_battery as B; B.pruebas_activas()\"",
    salida_hash=h, resultado="REPRODUCIDO",
    antes={"log": log_name}, veredicto="REPRODUCIDO")
A.cerrar_sesion(sid, "VERDE")
print(f"TEST-F22-Q-V8.5-CS{cid} registrado · sesion {sid} · sha_log {h[:16]}…")

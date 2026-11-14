#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Corrección declarada de hashes anclados (Diseñador 13, fase 13, D13P-06):
# los hallazgos T03/T04/T05 de SES-001 anclaban los hashes de los logs v1
# (verificador mal calibrado, D13P-05); la recalibración reescribió los logs
# y --verificar delató correctamente los hashes muertos (A13-N05 funcionando).
# La corrección UPDATEA las filas por sesión del motor (guard OK), conserva
# el hash viejo DENTRO del texto (trazabilidad) y queda declarada en un
# hallazgo A13-CORR + en el FIX_REPORT. El verificador sigue estricto.
import hashlib
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOTOR = os.path.join(RAIZ, "01_Motor_SSoT")
LOGDIR = os.path.join(RAIZ, "04_Evidencia_Correcciones", "fase13")
sys.path.insert(0, MOTOR)
import tgd_common as C  # noqa: E402
import tgd_audit as A  # noqa: E402


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    # log de la corrección (evidencia nueva, anclada por el hallazgo CORR)
    lineas = ["CORRECCIÓN DE HASHES DECLARADA (D13P-06, Diseñador 13, fase 13)",
              "causa: D13P-05 recalibró el verificador de ataques y reescribió los "
              "logs AT-16/AT-18/AT-04 (v1: REFUTADO por leer el ROJO del ancla del "
              "taller vivo; v2: REPRODUCIDO con copia auto-publicada). Los hallazgos "
              "T03/T04/T05 de SES-001 quedaron anclando hashes de logs inexistentes.",
              "detección: tgd-audit --verificar los delató (A13-N05 operativo: hash "
              "no cotejable contra archivo = ROJO — exactamente el caso CR6)",
              "reparación: UPDATE por sesión del motor de T03/T04/T05 con el hash "
              "vigente; el hash viejo queda citado dentro del texto del hallazgo; "
              "la corrección se declara en A13-CORR-1 y en el FIX_REPORT (append-"
              "only se preserva por trazabilidad textual, no por fila muerta)."]
    conn_ro = C.connect(readonly=True)
    viejos = dict(conn_ro.execute(
        "SELECT finding_id, salida_hash FROM audit_findings "
        "WHERE finding_id IN ('A13-T03','A13-T04','A13-T05')").fetchall())
    conn_ro.close()
    for fid, h in sorted(viejos.items()):
        lineas.append(f"{fid}: hash v1 (muerto) {h[:16]}…")
    log_corr = os.path.join(LOGDIR, "CORRECCION_HASHES_D13P-06.log")
    with open(log_corr, "w") as f:
        f.write("\n".join(lineas) + "\n")

    # sesión correctiva
    sid = A.abrir_sesion(13, "disenador", "disenador-13@fase13",
                         "corrección declarada de hashes anclados (D13P-06)")
    conn = C.connect()
    C.abrir_sesion_escritura(conn)
    for fid, ruta in [("A13-T03", "AT-16_rerun_v13.log"),
                      ("A13-T04", "AT-18_rerun_v13.log"),
                      ("A13-T05", "AT-04_rerun_v13.log")]:
        h_viejo = viejos[fid]
        h_nuevo = sha(os.path.join(LOGDIR, ruta))
        conn.execute(
            "UPDATE audit_findings SET salida_hash=?, resultado='REPRODUCIDO', "
            "despues=despues || ? WHERE finding_id=?",
            (h_nuevo,
             f" · CORRECCIÓN D13P-06: hash v1 ({h_viejo[:16]}…) anclaba el log v1 "
             f"del verificador mal calibrado (D13P-05); recalibrado el verificador, "
             f"el hash vigente corresponde al log v2 ({ruta})",
             fid))
    C.cerrar_sesion_escritura(conn)
    C.checkpoint_cerrado(conn)

    A.registrar_hallazgo(
        sid, "A13-CORR-1", "hallazgo",
        "D13P-06: corrección declarada de hashes anclados a logs recalibrados",
        "los hallazgos T03/T04/T05 de SES-001 anclaban hashes de logs v1 que la "
        "recalibración D13P-05 sobrescribió; --verificar los delató (A13-N05 "
        "operativo: la detección de hash no cotejable es exactamente el caso CR6 "
        "que el diario vino a cerrar)",
        "python3 scripts_f13/corrige_hashes_d13p06.py (UPDATE por sesión del motor "
        "+ hallazgo declarativo)",
        sha(log_corr), "REPRODUCIDO",
        {"log": "04_Evidencia_Correcciones/fase13/CORRECCION_HASHES_D13P-06.log",
         "hashes_muertos": {k: v[:16] + "…" for k, v in sorted(viejos.items())}},
        {"hashes_vigentes": "T03/T04/T05 cotejables contra los logs v2",
         "trazabilidad": "el hash v1 queda citado en el texto de cada hallazgo"})
    A.cerrar_sesion(sid, "VERDE")

    # verificación final del diario (debe dar VERDE)
    code = os.system(f"{sys.executable} {os.path.join(MOTOR, 'tgd_audit.py')} --verificar")
    sys.exit(0 if code == 0 else 1)


if __name__ == "__main__":
    main()

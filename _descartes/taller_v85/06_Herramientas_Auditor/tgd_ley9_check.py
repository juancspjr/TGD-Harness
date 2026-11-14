
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tgd_ley9_check.py — valida las 9 etapas L1..L9 del patrón de mayor éxito.
Herramienta de auditoría (ADR-053): lee el expediente JSON de una fase
{etapa: evidencia} y emite por etapa OK/ROJO con código estable."""
import json
import sys

ETAPAS = {
 "L1_DIAGNOSTICO": ("read_only True Y hipotesis previa (campo 'hipotesis')"
                     " presentes", "LEY9_L1_SIN_PARTE0"),
 "L2_ALTERNATIVAS": (">=2 hipótesis con descarte medido en "
                      "'descartes' (lista >=2 con 'medido')", "LEY9_L2_MONOHIPOTESIS"),
 "L3_SANDBOX2": ("dos copias frescas del durable ('copias' == 2) Y diff "
                  "original intacto ('original_intacto' True)", "LEY9_L3_ORIGINAL_TOCADO"),
 "L4_CAMINO_FELIZ": ("positiva ejecutada ('positiva_ok' True)", "LEY9_L4_POSITIVA_FALLA"),
 "L5_ATAQUES_MULTIAREA": ("al menos 1 ataque por área de las 7 "
                          "('areas_cubiertas' == 7)", "LEY9_L5_AREA_DESCUBIERTA"),
 "L6_PARADA_MEDIDA": ("residual < 0.02 ('residual' < 0.02) Y piso "
                       "determinista completo ('piso_completo' True)", "LEY9_L6_PARADA_PREMATURA"),
 "L7_EJECUTOR_DETERMINISTA": ("GSH del original == GSH del sandbox "
                               "('gsh_igual' True)", "LEY9_L7_GSH_DIVERGENTE"),
 "L8_ALTO_ALCANCE": ("prueba del COMPONENTE COMPLETO ('componente_completo'"
                      " True) — no solo la spec", "LEY9_L8_SOLO_SPEC"),
 "L9_CONTINUIDAD": ("checkpoint reanudable ('checkpoint' True) Y plan "
                     "versionado ('plan_versionado' True)", "LEY9_L9_SIN_CONTINUIDAD"),
}


def validar(expediente):
    hallazgos = []
    for etapa, (regla, code) in ETAPAS.items():
        ev = expediente.get(etapa, {})
        ok = True
        if etapa == "L1_DIAGNOSTICO":
            ok = ev.get("read_only") is True and bool(ev.get("hipotesis"))
        elif etapa == "L2_ALTERNATIVAS":
            ds = ev.get("descartes", [])
            ok = len(ds) >= 2 and all(d.get("medido") for d in ds)
        elif etapa == "L3_SANDBOX2":
            ok = ev.get("copias") == 2 and ev.get("original_intacto") is True
        elif etapa == "L4_CAMINO_FELIZ":
            ok = ev.get("positiva_ok") is True
        elif etapa == "L5_ATAQUES_MULTIAREA":
            ok = len(ev.get("areas_cubiertas", [])) >= 7
        elif etapa == "L6_PARADA_MEDIDA":
            ok = (ev.get("residual", 1.0) < 0.02
                  and ev.get("piso_completo") is True)
        elif etapa == "L7_EJECUTOR_DETERMINISTA":
            ok = ev.get("gsh_igual") is True
        elif etapa == "L8_ALTO_ALCANCE":
            ok = ev.get("componente_completo") is True
        elif etapa == "L9_CONTINUIDAD":
            ok = ev.get("checkpoint") is True and ev.get("plan_versionado") is True
        if not ok:
            hallazgos.append({"etapa": etapa, "code": code,
                              "regla": regla})
    return hallazgos


if __name__ == "__main__":
    exp = json.load(open(sys.argv[1], encoding="utf-8"))
    h = validar(exp)
    if h:
        print("ROJO")
        for x in h:
            print(" -", x["etapa"], x["code"])
        sys.exit(1)
    print("VERDE: 9/9 etapas conformes")
    sys.exit(0)

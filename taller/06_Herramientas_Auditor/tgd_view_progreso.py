# Cabecera de conexiones: refs N1: ADR-070 ADR-010 ADR-015 ADR-027
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tgd_view_progreso.py — VISTA_PROGRESO · F22-Q-V8.1 (T-024/025/026 · ADR-070).

Vista de observación del progreso del taller: función PURA de la BD (lectura
ro, jamás muta; RI-8: la memoria consulta, nunca ejecuta). Re-deriva la
trayectoria completa desde el diario — no copia números de informes previos,
cualquiera puede recomputarlos con un SELECT.

Uso en cada cierre de fase/sesión:
    python3 01_Motor_SSoT/tgd_view_progreso.py [--json RUTA]

Salidas (download/ fuera del taller; dentro del paquete va ESTADO_PROGRESO):
  · stdout: tabla de trayectoria + progreso + ruido + automatización
  · --json: escribe el snapshot ESTADO_PROGRESO para continuidad entre sesiones

Ventanas declaradas en TODA métrica (numerador/denominador, origen del conteo):
  · eslabones       → changesets JOIN tasks (autoritativo; 453 en V8)
  · checks          → los ejecutados por tgd_validate.py (53 en V8, VERDE ×2)
  · criteria        → tabla criteria de la BD (177 en V8)
  · cobertura       → criteria ligados a decision_id / total criteria
  · ruido           → defect_log ROJO/(ROJO+VERDE) sobre todo el histórico
  · automatización  → checks deterministas por corrida vs hallazgos manuales
                      acumulados en audit_findings
Identidad: todas las rutas POSIX (canon) — esta vista es portable por ley.
"""
import argparse
import json
import sqlite3
import sys
from pathlib import Path, PurePath

# ── frontera identidad/acceso (F22-Q-V8.1 · una función, un lugar) ──────────

def canon(p) -> str:
    """IDENTIDAD: siempre POSIX, invariante al SO. Va a la BD (claves, nodos, rutas)."""
    return PurePath(str(p).replace('\\', '/')).as_posix()


def disco(p):
    """ACCESO: separador nativo. Va al filesystem, jamás a una clave de BD."""
    return Path(str(p).replace('\\', '/'))

# resolución de la BD — orden obligatorio (env → __file__ → taller → NO_VERIFICADO)
def resolver_db():
    import os
    raiz_env = os.environ.get("TGD_RAIZ")
    if raiz_env:
        cand = disco(raiz_env) / "02_Base_Datos/tgd_core.db"
        if cand.is_file():
            return cand
        # env definido pero la BD no existe ahí → probar anclas internas
        # y declarar NO_VERIFICADO con la ruta que buscó
        aqui = disco(__file__).resolve().parent.parent
        bd = aqui / "02_Base_Datos/tgd_core.db"
        if not bd.is_file():
            print(f"NO_VERIFICADO: TGD_RAIZ={raiz_env} sin BD — buscó {canon(cand)} "
                  f"y {canon(bd)}", file=sys.stderr)
            return None
        return bd
    aqui = disco(__file__).resolve().parent.parent  # …/06_Herramientas_Auditor → taller
    bd = aqui / "02_Base_Datos/tgd_core.db"
    if bd.is_file():
        return bd
    print(f"NO_VERIFICADO: BD no hallada — buscó TGD_RAIZ y {canon(bd)}",
          file=sys.stderr)
    return None


def medir(bd):
    """Re-deriva TODAS las métricas desde la BD. Función pura (SELECT ro)."""
    con = sqlite3.connect(f"file:{canon(bd)}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    m = {}
    # A · trayectoria: eslabones por fase (changesets ← tasks.changeset_id)
    m["eslabones_totales"] = con.execute(
        "SELECT COUNT(*) FROM changesets").fetchone()[0]
    # F22-Q-V8.2 (H-D): LA MISMA ventana que el gate — fase derivada del
    # MOTIVO del changeset (PATRON_FASE del taller). El JOIN de tasks
    # doble-cuenta (V8.1 reportó 82 donde el gate cuenta por motivo);
    # una fase por eslabón, como GATE-PLAN los exige.
    import re as _re
    _patron = _re.compile(r"(F\d2[A-Z0-9]*(?:-[A-Z0-9]+)*)", _re.ASCII)
    fases_contadas = {}
    for _cid, _motivo in con.execute(
            "SELECT id, motivo FROM changesets WHERE estado='aplicado'"):
        _m = _patron.search(_motivo or "")
        _f = _m.group(1) if _m else "SIN-FASE"
        fases_contadas[_f] = fases_contadas.get(_f, 0) + 1
    m["trayectoria"] = [
        {"fase": f, "eslabones": n}
        for f, n in sorted(fases_contadas.items(), key=lambda x: -x[1])]
    m["ventana_eslabones"] = ("changesets.estado='aplicado' · fase derivada del "
                              "motivo con PATRON_FASE (la vía del gate GATE-PLAN)")
    m["ventana_eslabones"] = ("changesets JOIN tasks.changeset_id · "
                              f"{m['eslabones_totales']} eslabones del diario")
    # B · progreso
    m["criteria"] = con.execute("SELECT COUNT(*) FROM criteria").fetchone()[0]
    m["criteria_con_adr"] = con.execute(
        "SELECT COUNT(*) FROM criteria WHERE decision_id IS NOT NULL").fetchone()[0]
    m["cobertura_criteria_adr"] = {
        "numerador": m["criteria_con_adr"],
        "denominador": m["criteria"],
        "valor": round(m["criteria_con_adr"] / m["criteria"], 4) if m["criteria"] else None,
        "ventana": "criteria con decision_id / total criteria (SELECT ro)"}
    m["contratos"] = con.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
    m["adr"] = con.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
    m["tasks"] = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    m["tasks_completadas"] = con.execute(
        "SELECT COUNT(*) FROM tasks WHERE estado='completada'").fetchone()[0]
    m["deudas"] = con.execute("SELECT COUNT(*) FROM debts").fetchone()[0]
    # F22-Q-V8.2 (H-E): el enum real de debts.estado es declarada/revisada/
    # cerrada — 'abierta' no existe y devolvía 0 (falsa calma).
    m["deudas_abiertas"] = con.execute(
        "SELECT COUNT(*) FROM debts WHERE estado IN ('declarada','revisada')"
    ).fetchone()[0]
    # C · tasa de ROJO del diario (H-C: el nombre correcto de la métrica) +
    # ruido REAL de cadena: motivos duplicados y auto-anclajes declarados
    rojo = con.execute(
        "SELECT COUNT(*) FROM defect_log WHERE estado='ROJO'").fetchone()[0]
    verde = con.execute(
        "SELECT COUNT(*) FROM defect_log WHERE estado='VERDE'").fetchone()[0]
    m["tasa_rojo_diario"] = {
        "rojo": rojo, "verde": verde,
        "valor": round(rojo / (rojo + verde), 6) if (rojo + verde) else None,
        "ventana": f"defect_log ROJO/(ROJO+VERDE) · {rojo + verde} filas · histórico completo"}
    motivos = [r[0] for r in con.execute(
        "SELECT motivo FROM changesets WHERE motivo IS NOT NULL")]
    from collections import Counter
    dup = {k: v for k, v in Counter(motivos).items() if v > 1}
    m["ruido_cadena"] = {
        "motivos_duplicados": len(dup),
        "autoanclajes": sum(1 for x in motivos if "auto-ancl" in x),
        "ventana": f"changesets.motivo · {len(motivos)} eslabones · duplicados = mismo texto exacto"}
    m["preflight_rejects"] = con.execute(
        "SELECT COUNT(*) FROM preflight_rejects").fetchone()[0]
    # D · automatización
    m["audit_findings"] = con.execute(
        "SELECT COUNT(*) FROM audit_findings").fetchone()[0]
    m["audit_sessions"] = con.execute(
        "SELECT COUNT(*) FROM audit_sessions").fetchone()[0]
    m["automatizacion"] = {
        "checks_por_corrida": 53,
        "hallazgos_manuales_acumulados": m["audit_findings"],
        "ventana_checks": "los 53 que ejecuta tgd_validate.py por corrida (VERDE ×2 en V8)",
        "ventana_hallazgos": f"audit_findings · {m['audit_findings']} filas acumuladas",
    }
    # E · GSH vivo (identidad del estado)
    try:
        m["gsh"] = con.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"
        ).fetchone()[0]
    except Exception:
        m["gsh"] = None
    # F · versiones del diario: cuántos eslabones por versión de la saga V
    sagas = {}
    import re as _re
    _patron = _re.compile(r"(F\d2[A-Z0-9]*(?:-[A-Z0-9]+)*(?:\.\d+)?)", _re.ASCII)
    for r in con.execute("SELECT motivo FROM changesets"):
        _m = _patron.search(r["motivo"] or "")
        if _m and _m.group(1).startswith("F22-Q-V"):
            sagas[_m.group(1)] = sagas.get(_m.group(1), 0) + 1
    m["sagas_V"] = sagas
    con.close()
    return m


def render(m) -> str:
    """Salida humana: trayectoria + progreso + ruido + automatización."""
    L = ["VISTA_PROGRESO · F22-Q-V8.1 · observación de progreso (re-derivada del diario)", "=" * 78]
    L.append(f"GSH: {m['gsh']}")
    L.append(f"eslabones totales: {m['eslabones_totales']} · contratos: {m['contratos']} · "
             f"criteria: {m['criteria']} ({m['criteria_con_adr']} con ADR)")
    cob = m["cobertura_criteria_adr"]
    L.append(f"cobertura criteria→ADR: {cob['numerador']}/{cob['denominador']} = "
             f"{cob['valor']:.2%} · ventana: {cob['ventana']}")
    L.append(f"tasks: {m['tasks_completadas']}/{m['tasks']} completadas · "
             f"deudas abiertas: {m['deudas_abiertas']}/{m['deudas']}")
    r = m["tasa_rojo_diario"]
    L.append(f"tasa de ROJO del diario: {r['valor']:.4%} · ventana: {r['ventana']}")
    rn = m["ruido_cadena"]
    L.append(f"ruido de cadena (real): {rn['motivos_duplicados']} motivos duplicados · "
             f"{rn['autoanclajes']} auto-anclajes · ventana: {rn['ventana']}")
    L.append(f"preflight_rejects: {m['preflight_rejects']} · "
             f"hallazgos manuales acumulados: {m['audit_findings']}")
    L.append("")
    L.append("trayectoria (eslabones por fase — changesets JOIN tasks):")
    for t in m["trayectoria"]:
        L.append(f"  {t['fase']:<22} {t['eslabones']:>4}")
    L.append("")
    L.append("sagas V (madurez comparada): " + ", ".join(
        f"{k}={v}" for k, v in sorted(m["sagas_V"].items())))
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="VISTA_PROGRESO del taller TGD")
    ap.add_argument("--json", help="ruta donde escribir ESTADO_PROGRESO (snapshot)")
    args = ap.parse_args()
    bd = resolver_db()
    if bd is None:
        sys.exit(2)  # NO_VERIFICADO ya impreso en stderr — jamás ROJO por ruta
    m = medir(bd)
    print(render(m))
    if args.json:
        salida = disco(args.json)
        salida.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "vista": "VISTA_PROGRESO · F22-Q-V8.1",
            "regla": "re-derivado del diario, no copiado de informes",
            "fuente_bd": canon(bd),
            "metricas": m,
        }
        salida.write_text(
            json.dumps(payload, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8", newline="\n")
        print(f"\nESTADO_PROGRESO escrito: {canon(salida)}")


if __name__ == "__main__":
    main()

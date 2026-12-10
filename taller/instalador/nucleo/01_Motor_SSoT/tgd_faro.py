#!/usr/bin/env python3
# Autoriza: ADR-142, ADR-143, ADR-144
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (lectura);
# filesystem -> estado/ (mapa, gate, paquete) y tgd_ciclo.py (autonomía).
"""tgd_faro.py — el faro compuesto: índices derivados, base medida y cuello.

Cada índice lleva fórmula, fuente, base histórica (de MAPA_AB_616/CHECKPOINT),
valor actual, meta 1.0 y anti-trampa. El compuesto es el MÍNIMO del set, no el
promedio: el eslabón más débil fija el nivel. No escribe nada.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import tgd_common as C
import tgd_sustrato_adapter as SA
import tgd_capability_registry as REG
import tgd_logref as L
import tgd_n6 as N6M
import tgd_panel_check as P
import tgd_exceptions as EX

RAIZ = Path(__file__).resolve().parents[2]
ESTADO = RAIZ / "estado"
BASE_MAP = ESTADO / "MAPA_AB_616.json"


def _leer(p):
    try:
        return json.loads(SA.leer_texto(p))
    except (OSError, ValueError):
        return {}


def _validate_vivo():
    """Validador can?nico en modo read-only; el faro nunca lo sustituye."""
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                        "--json", "--sin-diario"], cwd=str(RAIZ / "taller"),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in reversed((r.stdout or "").splitlines()):
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                pass
    return {"veredicto": "NO_VERIFICADO", "rojos": []}


def _num(s, pat):
    m = re.search(pat, str(s or ""))
    return int(m.group(1)) if m else None


def _base616():
    d = _leer(BASE_MAP).get("panel", {})
    return {"leyes": _par(d.get("criterios", ""), r"(\d+)/(\d+)"),
            "capacidades": _par(d.get("capacidades", ""), r"piso (\d+)/(\d+)"),
            "evidencia": _par(d.get("auditoria", ""), r"(\d+) con log de (\d+)"),
            "juez": _par(d.get("gate", ""), r"18/(\d+)"),
            "interconexion": (22, 23)}


def _par(s, pat):
    m = re.search(pat, str(s or ""))
    if not m:
        return None
    g = m.groups()
    return (int(g[0]), int(g[1])) if len(g) == 2 else (int(g[0]), 61)


def _ratio(par):
    return round(par[0] / par[1], 4) if par and par[1] else None


def _fases_runner():
    """Autonomía por FASES: lee FASES_RUNNER de tgd_ciclo.py y exige que cada
    fase declarada tenga su CALL-SITE ejecutado en bucle().
    Un marker sin función no cuenta; sin marker, 0/7. No es una constante."""
    p = RAIZ / "taller" / "01_Motor_SSoT" / "tgd_ciclo.py"
    try:
        txt = SA.leer_texto(p)
    except OSError:
        return (0, 0)
    m = re.search(r"FASES_RUNNER\s*=\s*\(([^)]*)\)", txt)
    if not m:
        return (0, 0)
    fases = re.findall(r"['\"](F[0-6])['\"]", m.group(1))
    guard = {"F0": "def abrir(", "F1": "def diagnosticar_f1(",
             "F2": "def planificar_f2(", "F3": "def atacar_f3(",
             "F4": "def aplicar_f4(", "F5": "def sellar_f5(",
             "F6": "def cerrar("}
    # F22-Q-V10 (#734): EXECUTED, no solo declarado. Exigir call-site dentro
    # de bucle(): un marker con def sin llamada NO cuenta como fase ejecutada.
    try:
        import ast as _ast
        arbol = _ast.parse(txt)
        llamadas = set()
        for nodo in _ast.walk(arbol):
            if isinstance(nodo, _ast.FunctionDef) and nodo.name == "bucle":
                for sub in _ast.walk(nodo):
                    if isinstance(sub, _ast.Call) and isinstance(sub.func, _ast.Name):
                        llamadas.add(sub.func.id)
    except (SyntaxError, TypeError):
        llamadas = set()
    valid = [f for f in fases if f in guard and guard[f] in txt
             and guard[f][4:].split("(")[0] in llamadas]
    return (len(valid), len(fases)) if fases else (0, 0)


def _techo(cur):
    """Techos del registro firmado: firma v?lida, vigencia y m?trica."""
    try:
        return [d for d in EX.listar(cur) if d.get("firma_valida") and d.get("vigente")
                and d.get("metrica")]
    except Exception:
        return []


def derivar(cur=None):
    propio = cur is None
    if propio:
        conn = C.connect(readonly=True)
        cur = conn.cursor()
    try:
        tot = cur.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL").fetchone()[0]
        eje = cur.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL AND contraejemplo_estado='EJECUTADO'").fetchone()[0]
        caps = cur.execute("SELECT COUNT(*) FROM capabilities WHERE COALESCE(estado,'')!='RETIRADA'").fetchone()[0]
        comp = cur.execute("SELECT COUNT(*) FROM capabilities WHERE estado='COMPLETA'").fetchone()[0]
        fn = cur.execute("SELECT COUNT(*) FROM capabilities WHERE funcional='VERDE' AND COALESCE(estado,'')!='RETIRADA'").fetchone()[0]
        nn = cur.execute(
            "SELECT COUNT(*) FROM capabilities c WHERE COALESCE(c.estado,'')!='RETIRADA' AND EXISTS ("
            "  SELECT 1 FROM capability_criteria cc WHERE cc.capability_id=c.id) AND NOT EXISTS ("
            "  SELECT 1 FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code "
            "  WHERE cc.capability_id=c.id AND cr.superseded_by IS NULL AND NOT " + REG.COBERTURA + ")"
        ).fetchone()[0]
        con_crit = cur.execute("SELECT COUNT(DISTINCT cc.capability_id) FROM capability_criteria cc JOIN capabilities c ON c.id=cc.capability_id WHERE COALESCE(c.estado,'')!='RETIRADA'").fetchone()[0]
        con = cur.execute(
            "SELECT COUNT(*) FROM criteria c WHERE c.superseded_by IS NULL AND EXISTS ("
            "SELECT 1 FROM capability_criteria cc WHERE cc.criterion_code=c.code)").fetchone()[0]
        links = cur.execute("SELECT COUNT(*) FROM capability_criteria cc JOIN capabilities c ON c.id=cc.capability_id JOIN criteria cr ON cr.code=cc.criterion_code WHERE cr.superseded_by IS NULL AND COALESCE(c.estado,'')!='RETIRADA'").fetchone()[0]
        lej = cur.execute("SELECT COUNT(*) FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code JOIN capabilities c ON c.id=cc.capability_id WHERE cr.superseded_by IS NULL AND cr.contraejemplo_estado='EJECUTADO' AND COALESCE(c.estado,'')!='RETIRADA'").fetchone()[0]
        af = cur.execute("SELECT COUNT(*) FROM audit_findings").fetchone()[0]
        afel = cur.execute("SELECT COUNT(*) FROM audit_findings WHERE json_extract(antes,'$.log') "
                           "IS NOT NULL").fetchone()[0]
        gsh = cur.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        enforcement = P.check_62(cur)[0]
        sup = L.derivar()
        techos = list(_techo(cur))
        try:
            excepciones = EX.listar(cur)
        except Exception:
            excepciones = []
    finally:
        if propio:
            C.cerrar_lector(conn)
    _gates = sorted(ESTADO.glob("GATE_CHECKS_*.json"),
                key=lambda p: int("".join(ch for ch in p.stem if ch.isdigit()) or 0))
    gate = _leer(_gates[-1]) if _gates else _leer(ESTADO / "GATE_CHECKS_629.json")
    gate_actual = gate.get("gsh") == gsh
    pkg = SA.leer_texto(ESTADO / "PACKAGE_FINAL.out") \
        if (ESTADO / "PACKAGE_FINAL.out").is_file() else ""
    mb = re.search(r"BATER[IÍ]A: (\d+)/(\d+) conformes", pkg)
    aserc = (int(mb.group(1)), int(mb.group(2))) if mb else (0, 1)
    # Autonomía por FASES (no por salida): se deriva de FASES_RUNNER y de las
    # funciones que el runner ejecuta; F2-F5 siguen en el paso y no cuentan.
    autonomia = _fases_runner()
    b = _base616()
    techo_ev = next((t for t in techos if t.get("metrica") == "evidencia_estricta"), None)
    idx = {
        "leyes": {"formula": "criteria EJECUTADO / total", "fuente": "criteria",
                  "base": _ratio(b["leyes"]), "actual": _ratio((eje, tot)), "meta": 1.0,
                  "anti_trampa": "marcar EJECUTADO sin proof"},
        "capacidades": {"formula": "capabilities con N/N criterios EJECUTADO / total",
                        "fuente": "capabilities+capability_criteria+criteria",
                        "base": "NUEVO N/N (#648; serie previa por estado COMPLETA, incomparable)",
                        "actual": _ratio((nn, caps)), "meta": 1.0,
                        "anti_trampa": "declarar COMPLETA con criterios sin ejecutar"},
        "cobertura": {"formula": "enlaces con criterio EJECUTADO / enlaces", "fuente": "capability_criteria",
                      "base": "NUEVO (links desde #622)", "actual": _ratio((lej, links)), "meta": 1.0,
                      "anti_trampa": "podar enlaces para subir el ratio"},
        "funcion": {"formula": "capabilities funcional=VERDE / total", "fuente": "capabilities.funcional",
                    "base": "NUEVO (#665; el campo funcional ya existía, el índice no)",
                    "actual": _ratio((fn, caps)), "meta": 1.0,
                    "anti_trampa": "marcar VERDE sin prueba funcional o contar PARCIAL/CANARY como completo"},
        "juez": {"formula": "gate cumplimiento / checks", "fuente": "GATE_CHECKS",
                 "base": _ratio(b["juez"]),
                 "actual": _ratio((int(gate.get("cumplimiento", 0)),
                                   int(gate.get("n", 1)))) if gate_actual else 0.0,
                 "meta": 1.0, "estado": "ACTUAL" if gate_actual else "HISTORICO_SIN_GSH",
                 "gsh_archivo": gate.get("gsh"),
                 "anti_trampa": "bajar la clasificaci?n a declaraci?n o reutilizar un GATE_CHECKS de otro GSH"},
        "aserciones": {"formula": "battery conformes / total", "fuente": "PACKAGE_FINAL.out",
                       "base": 1.0, "actual": _ratio(aserc), "meta": 1.0,
                       "anti_trampa": "declarar métrica lo que no puede fallar"},
        "evidencia_estricta": {"formula": "findings con antes.log / total", "fuente": "audit_findings",
                               "base": _ratio(b["evidencia"]), "actual": _ratio((afel, af)), "meta": 1.0,
                               "techo": techo_ev, "anti_trampa": "contar prosa como log"},
        "trazabilidad": {"formula": "suplemento B3 con archivo+sha / candidatos", "fuente": "tgd_logref",
                         "base": "NUEVO (#637)", "actual": _ratio((sup["valid"], sup["n"])) if sup["n"] else 0.0,
                         "meta": 1.0, "techo": next((t for t in techos if t.get("metrica") == "trazabilidad"), None),
                          "anti_trampa": "declarar sin archivo o sha; contar prosa"},
        "enforcement": {"formula": "check 62 PANEL-SSOT verde", "fuente": "tgd_panel_check",
                        "base": "NUEVO (#628)", "actual": 1.0 if enforcement else 0.0, "meta": 1.0,
                        "anti_trampa": "desactivar el check o el mapa"},
        "autonomia": {"formula": "FASES_RUNNER con call-site ejecutado en tgd_ciclo.bucle / 7", "fuente": "tgd_ciclo.py (AST: llamadas dentro de bucle)",
                      "base": "NUEVO (#665); fórmula de fases derivada #667 (serie previa booleana, incomparable)",
                      "actual": _ratio(autonomia), "meta": 1.0,
                   "anti_trampa": "contar def sin call-site o F1-F5 del chat como runner"},
        "interconexion": {"formula": "capabilities con >=1 criterio / total", "fuente": "capability_criteria",
                          "base": _ratio(b["interconexion"]), "actual": _ratio((con_crit, caps)), "meta": 1.0,
                          "anti_trampa": "capacidad sin criterio contada como enlazada"},
        "interconexion_criterios": {"formula": "criteria con fila en capability_criteria / total",
                                    "fuente": "capability_criteria+criteria", "base": "NUEVO (#106)",
                                    "actual": _ratio((con, tot)), "meta": 1.0,
                                    "anti_trampa": "enlace vacio sin check"},
    }
    valores = {k: v["actual"] for k, v in idx.items()
               if isinstance(v["actual"], (int, float))
               and not (v.get("techo") and v["techo"].get("vigente"))}
    cuello = min(valores, key=valores.get)
    v = _validate_vivo()
    mg = re.search(r"GSH_CERTIFICADO:\s*([0-9a-f]{64})", pkg)
    gsh_bateria = mg.group(1) if mg else None
    vencidas = [t for t in excepciones if not t.get("vigente")]
    invalidas = [t for t in excepciones if not t.get("firma_valida")]
    motivos = []
    if v.get("veredicto") != "VERDE":
        motivos.append("VALIDATE_NO_VERDE")
    if v.get("gsh") != gsh or v.get("toctou", True):
        motivos.append("VALIDATE_GSH_O_TOCTOU")
    if gsh_bateria != gsh:
        motivos.append("BATERIA_OTRO_GSH")
    if not gate_actual:
        motivos.append("JUEZ_HISTORICO")
    if vencidas:
        motivos.append("EXCEPCION_VENCIDA")
    if invalidas:
        motivos.append("EXCEPCION_FIRMA_INVALIDA")
    publicable = not motivos
    conn_n6 = C.connect(readonly=True)
    try:
        n6 = N6M.evaluar(conn_n6.cursor())
    finally:
        C.cerrar_lector(conn_n6)
    return {"gsh": gsh,
            "indices": idx, "compuesto": valores[cuello], "compuesto_publico": valores[cuello] if publicable else None,
            "publicable": publicable, "estado_publico": "VERDE" if publicable else "ROJO",
            "hard_gate": {"motivos": motivos, "validate_gsh": v.get("gsh"),
                          "bateria_gsh": gsh_bateria, "juez_gsh": gate.get("gsh"),
                          "excepciones_vencidas": vencidas,
                          "excepciones_invalidas": invalidas},
            "cuello": cuello, "techo": techo_ev,
            "termino": {"n6": n6["n6"], "suficiencia": n6["suficiencia"],
                        "nota": n6["nota"], "dominios": n6["dominios"]},
            "nota": "compuesto = MIN(indices live; techos declarados excluidos); "
                    f"autonomia por fases = {autonomia[0]}/{autonomia[1]} "
                    "(call-sites ejecutados en tgd_ciclo.bucle; #734)"}


def resumir(d):
    """Proyección token-aware: conserva denominadores implícitos en cada valor
    actual, todos los índices y las razones del hard-gate; no inventa ni omite
    veredictos. Si el payload no tiene índices, falla cerrado."""
    if not isinstance(d, dict) or not isinstance(d.get("indices"), dict):
        raise ValueError("FARO_RESUMEN_SIN_INDICES")
    indices = d["indices"]
    techos = sorted({v["techo"]["id"] for v in indices.values()
                     if isinstance(v, dict) and isinstance(v.get("techo"), dict)
                     and v["techo"].get("id")})
    return {"gsh": d.get("gsh"), "compuesto": d.get("compuesto"),
            "compuesto_publico": d.get("compuesto_publico"),
            "publicable": d.get("publicable"), "estado_publico": d.get("estado_publico"),
            "cuello": d.get("cuello"),
            "indices": {k: v.get("actual") if isinstance(v, dict) else None
                        for k, v in indices.items()},
            "techos": techos, "hard_gate": d.get("hard_gate"),
            "termino": d.get("termino")}


def main():
    import argparse
    ap = argparse.ArgumentParser(description="faro compuesto (índices derivados)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--resumen", action="store_true",
                    help="emite sólo valores actuales, techos y hard-gate")
    a = ap.parse_args()
    d = derivar()
    print(json.dumps(resumir(d) if a.resumen else d, ensure_ascii=False,
                     indent=None if a.resumen else 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

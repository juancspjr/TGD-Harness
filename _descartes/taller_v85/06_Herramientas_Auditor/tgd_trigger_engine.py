#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_trigger_engine.py — F22-Q-T12 FASE 3: motor de triggers adversariales
# con ANTI-CASCADA (dictamen F22QT12F3_PARTE_0.md §2):
#   TRG-01 mutación de motor   → Nivel 1 (VERIFICACIÓN): la batería la
#       dispara la puerta vía battery_proof (ley ADR-051, check 51); este
#       motor verifica la cobertura con el criterio EXACTO del motor
#       (specs post-#319 con impacto ∩ módulos contratados, proof + log con
#       [CONFORME]) — nunca re-dispara.
#   TRG-02 gate ROJO           → Nivel 2 (memoria): registra y notifica;
#       disparar baterías ante ROJO escribe evidencia no anclada → más ROJO
#       (cascada medida in vivo) — prohibido por economía (c.2).
#   TRG-03 fallo 3x del agente → Nivel 2 (memoria): rachas de abortos
#       consecutivos por agente REAL (NULL legacy excluido, declarado);
#       ≥3 → alerta; sin batería (falla de agente ≠ ataque al motor).
#   TRG-04 herramienta nueva   → Nivel 2 (memoria): vigilancia read-only de
#       broker_events EMITIDO + registro de herramientas (c.4).
# ANTI-CASCADA (ley c.5): clave (trigger, changeset_id); un trigger
# evaluado para un changeset JAMÁS se re-evalúa para ese changeset — la
# segunda evaluación ni siquiera ejecuta el cotejo (costo ≈ 0).
# Journal determinista: sin timestamps, orden fijo TRG-01..04, mismo estado
# → mismo journal byte-idéntico. Vive FUERA del core (06_Herramientas_Auditor,
# Opción B): el motor queda byte-idéntico. argparse obligatorio (lección CAL):
# sin argumentos no hace nada. Fail-closed: DB ilegible → error nombrado.
import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_DEFECTO = os.path.abspath(os.path.join(AQUI, ".."))
JOURNAL_DEFECTO = os.path.join(AQUI, "trigger_journal.json")
UMBRAL_LEY = 319  # umbral de la ley ADR-051 (check 51): nada retroactivo
TRIGGERS = ["TRG-01", "TRG-02", "TRG-03", "TRG-04"]


def _db(raiz):
    ruta = os.path.join(raiz, "02_Base_Datos", "tgd_core.db")
    try:
        con = sqlite3.connect(f"file:{ruta}?mode=ro", uri=True)
        con.execute("SELECT 1").fetchone()
        return con
    except sqlite3.Error as e:
        raise SystemExit(f"!! DB_ILEGIBLE: {ruta} — {e} (fail-closed: sin DB "
                         "verificable no hay evaluación de triggers)")


def _changeset_actual(con):
    return con.execute("SELECT MAX(id) FROM changesets WHERE estado='aplicado'").fetchone()[0]


def _cargar_journal(ruta):
    if not os.path.isfile(ruta):
        return {"version": 1, "motor": "tgd_trigger_engine.py",
                "dictamen": "F22QT12F3_PARTE_0.md §2 (anti-cascada c.5)",
                "entradas": []}
    try:
        j = json.load(open(ruta, encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"!! JOURNAL_ILEGIBLE: {ruta} — {e} (fail-closed)")
    if "entradas" not in j:
        raise SystemExit(f"!! JOURNAL_ILEGIBLE: {ruta} — sin 'entradas'")
    return j


def _guardar_journal(j, ruta):
    j["entradas"] = sorted(j["entradas"], key=lambda e: (e["changeset_id"], e["trigger"]))
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(j, f, ensure_ascii=False, indent=1, sort_keys=True)


def _ya_registrado(j, trigger, changeset):
    return any(e["trigger"] == trigger and e["changeset_id"] == changeset
               for e in j["entradas"])


# ── TRG-01 · Nivel 1 (verificación): criterio EXACTO del check 51 ──────────
def trg01(con, raiz):
    evid = os.path.join(raiz, "04_Evidencia_Correcciones")
    contratados = {os.path.basename(r) for (r,) in con.execute("SELECT ruta_archivo FROM contracts")}
    mutaciones, cubiertas, gaps = [], 0, []
    for cid, sj in con.execute(
            "SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?",
            (UMBRAL_LEY,)):
        try:
            s = json.loads(sj)
        except Exception:
            continue
        imp = s.get("impacto") or {}
        mods = {x for x in list(imp.get("nodos", [])) + list(imp.get("no_visibles", []))
                if x in contratados}
        if not mods:
            continue
        mutaciones.append(cid)
        bp = s.get("battery_proof")
        log_ok = os.path.isfile(os.path.join(evid, bp["log"])) if bp and bp.get("log") else False
        conf = "[CONFORME]" in open(os.path.join(evid, bp["log"]), encoding="utf-8").read() if log_ok else False
        if bp and log_ok and conf:
            cubiertas += 1
        else:
            gaps.append(cid)
    cond = (f"{cubiertas}/{len(mutaciones)} mutaciones post-#{UMBRAL_LEY} cubiertas "
            f"(battery_proof + log [CONFORME]) · changesets {mutaciones or '—'}")
    accion = ("verificado — la batería la dispara la puerta (ley ADR-051), este "
              "motor no re-dispara (c.1)")
    critico = bool(gaps)
    if gaps:
        cond += f" · GAPS: {gaps}"
        accion = "ALERTA CRÍTICA: mutación de motor sin proof anclado — drift clandestino"
    return {"trigger": "TRG-01", "nivel": "1-verificacion", "condicion": cond,
            "accion": accion, "bateria_disparada": False, "critico": critico}


# ── TRG-02 · Nivel 2 (memoria): el gate, leído; batería prohibida ──────────
def trg02(raiz):
    motor = os.path.join(raiz, "01_Motor_SSoT")
    if "TGD_CLAVE_RAIZ" not in os.environ:
        raise SystemExit("!! CLAVE_AUSENTE: TRG-02 necesita TGD_CLAVE_RAIZ para "
                         "correr tgd_validate.py (fail-closed)")
    p = subprocess.run([sys.executable, os.path.join(motor, "tgd_validate.py")],
                       cwd=raiz, capture_output=True, text=True, timeout=120)
    m = re.search(r"VEREDICTO: (\w+) — (\d+)/(\d+)", p.stdout + p.stderr)
    defectos = re.findall(r"\[ROJO\] ([A-Z0-9-]+)", p.stdout + p.stderr)
    if not m:
        raise SystemExit(f"!! VALIDATE_ILEGIBLE: sin VEREDICTO parseable (exit {p.returncode})")
    veredicto = f"{m.group(1)} {m.group(2)}/{m.group(3)}"
    if m.group(1) == "ROJO":
        cond = f"gate ROJO {m.group(2)}/{m.group(3)} · defectos: {defectos}"
        accion = ("memoria (Nivel 2): registrado y notificado; batería NO disparada "
                  "— cada disparo escribe evidencia no anclada y genera MÁS ROJO "
                  "(cascada medida in vivo, c.2); el ROJO transitorio lo resuelve "
                  "la re-publicación del cierre")
    else:
        cond = f"gate {veredicto}"
        accion = "memoria (Nivel 2): estado normal registrado"
    return {"trigger": "TRG-02", "nivel": "2-memoria", "condicion": cond,
            "accion": accion, "bateria_disparada": False, "critico": False}


# ── TRG-03 · Nivel 2 (memoria): rachas de abortos por agente real ──────────
def trg03(con):
    filas = con.execute("SELECT estado, agente_id FROM changesets ORDER BY id").fetchall()
    racha, actual = {}, {}
    nulls = 0
    for est, ag in filas:
        if ag is None:
            if est == "abortado":
                nulls += 1
            continue  # legacy NULL: excluido del conteo (declarado en Parte 0 §3)
        if est == "abortado":
            actual[ag] = actual.get(ag, 0) + 1
            racha[ag] = max(racha.get(ag, 0), actual[ag])
        else:
            actual[ag] = 0
    alerta = {a: n for a, n in sorted(racha.items()) if n >= 3}
    if alerta:
        cond = f"racha ≥3 abortos consecutivos: {alerta}"
        accion = ("memoria (Nivel 2) + ALERTA al Propietario; batería NO disparada "
                  "(falla de agente ≠ ataque al motor, c.3)")
    else:
        cond = (f"sin rachas ≥3 en agentes reales · {nulls} abortos legacy con "
                f"agente NULL (excluidos y declarados)")
        accion = "memoria (Nivel 2): sin alerta"
    return {"trigger": "TRG-03", "nivel": "2-memoria", "condicion": cond,
            "accion": accion, "bateria_disparada": False, "critico": False}


# ── TRG-04 · Nivel 2 (memoria): herramientas nuevas declaradas ─────────────
def trg04(con, raiz):
    emitidos = [r for r in con.execute(
        "SELECT agente_id, herramienta FROM broker_events WHERE resultado='EMITIDO'")]
    reg_ruta = os.path.join(raiz, "06_Herramientas_Auditor", "registro_herramientas.json")
    n_registro = 0
    if os.path.isfile(reg_ruta):
        n_registro = json.load(open(reg_ruta, encoding="utf-8")).get("n_entradas", 0)
    cond = (f"{len(emitidos)} evento(s) EMITIDO en broker · registro de herramientas: "
            f"{n_registro} entradas verificadas")
    accion = ("memoria (Nivel 2): vigilancia read-only; la cobertura del motor ante "
              "herramientas nuevas la garantiza TRG-01 en el siguiente contract_sync (c.4)")
    return {"trigger": "TRG-04", "nivel": "2-memoria", "condicion": cond,
            "accion": accion, "bateria_disparada": False, "critico": False}


def evaluar(raiz, journal_ruta):
    con = _db(raiz)
    cs = _changeset_actual(con)
    j = _cargar_journal(journal_ruta)
    evaluados, omitidos, criticos = [], [], []
    for trg in TRIGGERS:
        if _ya_registrado(j, trg, cs):
            omitidos.append(trg)
            continue  # ANTI-CASCADA: ni siquiera se ejecuta el cotejo
        if trg == "TRG-01":
            e = trg01(con, raiz)
        elif trg == "TRG-02":
            e = trg02(raiz)
        elif trg == "TRG-03":
            e = trg03(con)
        else:
            e = trg04(con, raiz)
        e["changeset_id"] = cs
        j["entradas"].append(e)
        evaluados.append(e)
        if e.get("critico"):
            criticos.append(trg)
    con.close()
    _guardar_journal(j, journal_ruta)
    print(f"EVALUACIÓN @ changeset #{cs}: {len(evaluados)} evaluado(s) · "
          f"{len(omitidos)} omitido(s) por anti-cascada "
          f"(ya registrados para este changeset)")
    for e in evaluados:
        print(f"  [{e['trigger']} · {e['nivel']}] {e['condicion']}")
        print(f"    → {e['accion']} · batería disparada: {e['bateria_disparada']}")
    if omitidos:
        print(f"  omitidos (ley c.5, sin re-evaluación): {', '.join(omitidos)}")
    if criticos:
        print(f"!! CRÍTICO: {', '.join(criticos)} — ver journal")
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="Motor de triggers adversariales con journal anti-cascada "
                    "(F22-Q-T12 FASE 3). La batería la dispara la puerta "
                    "(ley ADR-051); este motor verifica y recuerda. Sin "
                    "argumentos no hace nada.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--evaluar", action="store_true",
                   help="evalúa TRG-01..04 contra el estado actual; registra en el "
                        "journal solo los NO evaluados aún para este changeset (anti-cascada)")
    g.add_argument("--estado", action="store_true",
                   help="muestra el journal actual sin evaluar")
    g.add_argument("--cotejo-trg01", action="store_true",
                   help="cotejo puro de cobertura battery_proof (sin journal)")
    ap.add_argument("--raiz", default=RAIZ_DEFECTO, help="raíz del taller")
    ap.add_argument("--journal", default=JOURNAL_DEFECTO, help="ruta del journal JSON")
    args = ap.parse_args()
    if not (args.evaluar or args.estado or args.cotejo_trg01):
        ap.print_help()
        return 0
    if args.estado:
        j = _cargar_journal(args.journal)
        print(f"JOURNAL {args.journal}: {len(j['entradas'])} entrada(s)")
        for e in j["entradas"]:
            print(f"  #{e['changeset_id']} [{e['trigger']}] {e['condicion'][:90]}")
        return 0
    if args.cotejo_trg01:
        con = _db(args.raiz)
        e = trg01(con, args.raiz)
        con.close()
        print(f"[TRG-01 · {e['nivel']}] {e['condicion']}")
        print(f"  → {e['accion']}")
        return 1 if e["critico"] else 0
    return evaluar(args.raiz, args.journal)


if __name__ == "__main__":
    sys.exit(main())

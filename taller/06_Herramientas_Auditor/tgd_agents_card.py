#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_agents_card.py — F22-Q-V8.5 r2 (T-02/T-03/T-04..T-07, ADR-072).
# Genera y verifica la tarjeta AGENTS.md en 3 bloques (invariante /
# derivado / dominio). El bloque DERIVADO es una vista de la BD: función
# pura read-only, A==B entre corridas. Los checks (stale/nucleo/dominio/
# entrega) viven aquí como subcomandos — herramientas de auditoría, NO
# motor (precedente #338/#339, ancla ADR-053).
# RI-8: esta tarjeta CONSULTA, no ejecuta.
import argparse
import ast
import hashlib
import json
import os
import re
import sqlite3
import sys

MARCAS = {
    "inv": ("<!-- BLOQUE_INVARIANTE_BEGIN", "BLOQUE_INVARIANTE_END -->"),
    "der": ("<!-- BLOQUE_DERIVADO_BEGIN", "BLOQUE_DERIVADO_END -->"),
    "dom": ("<!-- BLOQUE_DOMINIO_BEGIN", "BLOQUE_DOMINIO_END -->"),
}
SCHEMA_DOMINIO = "AGENTS_DOMINIO_V1"
CODIGO = {
    "stale": "AGENTS_STALE",
    "nucleo": "AGENTS_NUCLEO_DRIFT",
    "dominio": "AGENTS_DOMINIO_SCHEMA",
    "entrega": "ENTREGA_NO_SUBIDA",
}


def _db(raiz):
    p = os.path.join(raiz, "02_Base_Datos", "tgd_core.db")
    if not os.path.isfile(p):
        raise SystemExit(f"AGENTS_CARD: sin BD en {p} — no es un taller")
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def _bloque(texto, k):
    ini, fin = f"{MARCAS[k][0]}", f"{MARCAS[k][1]}"
    m = re.search(re.escape(ini) + r"(.*?)" + re.escape(fin), texto, re.S)
    if not m:
        return None
    # el contenido incluye la línea de atributos del marcador BEGIN
    return m.group(0)


def bloque_invariante_texto():
    """El bloque que NO cambia sin enmienda (T-09: 9 prohibiciones)."""
    return (
        "<!-- BLOQUE_INVARIANTE_BEGIN · sha256:<ancla> · enmienda:ADR-072 -->\n"
        "# Ley del taller TGD — lo que no cambia sin enmienda\n\n"
        "## Las 9 prohibiciones\n\n"
        "1. SQL directo sobre tablas gobernadas — todo por `tgd_amend.py`.\n"
        "2. Fabricar el artefacto que un check busca.\n"
        "3. Amnistiar un ROJO.\n"
        "4. Ruta absoluta de máquina en entregables.\n"
        "5. Reintento ciego ×3 del mismo code+spec.\n"
        "6. `null` como VERDE.\n"
        "7. VERDE sin denominador.\n"
        "8. Normalizar un score fuera de rango para que pase.\n"
        "9. **Llamar «entrega» a una copia en el filesystem del sandbox.**\n"
        "   Entrega = recibo externo verificable: identificador de archivo\n"
        "   devuelto por la plataforma de subida o ruta de descarga\n"
        "   visible, con sha256. Sin recibo → NO_VERIFICADO, jamás VERDE;\n"
        "   un campo `subida` escrito por el propio agente es evidencia\n"
        "   autorreferencial → ROJO ENTREGA_AUTOCERTIFICADA (ADR-050 §3).\n"
        "   `upload/` y `download/` son resguardo interno, no entrega.\n\n"
        "## Las 7 puertas (G0–G6)\n\n"
        "G0 medir → G1 sandbox² → G2 plan → G3 implementar POR LA PUERTA\n"
        "(tgd_preflight → tgd_amend --expect-hash) → G4 re-verificar →\n"
        "G5 aborto-leído-como-spec → G6 certeza. Tres cotas de dependencia\n"
        "por tarea: superior/inferior/horizontal. Escalera de 3 intentos.\n"
        "Taxonomía ROJO D1–D5 (código/ley/medición/límite/entorno).\n\n"
        "## Regla de parada (enmienda del Propietario)\n\n"
        "ε = 0.02 · JEV con 2 criterios (benigna PRIMERA), piso confidence\n"
        "0.60; con 3+ criterios → `JEV_SCORE_EJE_NO_BINARIO` (rechazo, jamás\n"
        "normalización). Oráculo caído → `NO_VERIFICADO` + fallback\n"
        "determinista: Chao1 `f1=0` AND mutation score 100%.\n\n"
        "## RI-8\n\n"
        "La tarjeta CONSULTA, no ejecuta.\n"
        "<!-- BLOQUE_INVARIANTE_END -->"
    )


def bloque_derivado_texto(raiz):
    """El bloque que se REGENERAR en cada cierre (C2) desde la BD —
    read-only, A==B. T-03."""
    con = _db(raiz)
    try:
        gsh = con.execute(
            "SELECT state_hash_after FROM changesets ORDER BY id DESC "
            "LIMIT 1").fetchone()[0]
        n_cs = con.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
        ap = con.execute(
            "SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"
        ).fetchone()[0]
        ab = con.execute(
            "SELECT COUNT(*) FROM changesets WHERE estado='abortado'"
        ).fetchone()[0]
        crit = con.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL").fetchone()[0]
        crit_sup = con.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NOT NULL").fetchone()[0]
        con_tr = con.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        # checks del gate: conteo VIVO del registro (base CHECKS + appends
        # en tgd_validate.py + listas CHECKS_CAP/CHECKS_ADV), parseado por
        # AST sin ejecutar el motor. Nada hardcodeado: la tarjeta anterior
        # decia 54 mientras el gate real ya sumaba 72.
        def _n_lista(ruta, nombre):
            try:
                arbol = ast.parse(open(ruta, encoding="utf-8").read())
            except Exception:
                return 0
            for nodo in arbol.body:
                if isinstance(nodo, ast.Assign) and isinstance(nodo.value, ast.List):
                    if any(isinstance(t, ast.Name) and t.id == nombre for t in nodo.targets):
                        return len(nodo.value.elts)
            return 0
        _motor = os.path.join(raiz, "01_Motor_SSoT")
        _n_checks = _n_lista(os.path.join(_motor, "tgd_validate.py"), "CHECKS")
        try:
            _arbol_v = ast.parse(open(os.path.join(_motor, "tgd_validate.py"), encoding="utf-8").read())
            _n_checks += sum(1 for nodo in _arbol_v.body
                             if isinstance(nodo, ast.Expr) and isinstance(nodo.value, ast.Call)
                             and isinstance(nodo.value.func, ast.Attribute)
                             and nodo.value.func.attr == "append"
                             and isinstance(nodo.value.func.value, ast.Name)
                             and nodo.value.func.value.id == "CHECKS")
        except Exception:
            pass
        _n_checks += _n_lista(os.path.join(_motor, "tgd_capability_check.py"), "CHECKS_CAP")
        _n_checks += _n_lista(os.path.join(_motor, "tgd_diagnostic_check.py"), "CHECKS_ADV")
        trig = con.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"
        ).fetchone()[0]
        debts_abiertas = con.execute(
            "SELECT COUNT(*) FROM debts WHERE estado NOT IN "
            "('cerrada','cancelada')").fetchone()[0]
        no_existe = con.execute(
            "SELECT COUNT(*) FROM tasks WHERE estado='pendiente'"
        ).fetchone()[0]
        # ops tipadas: derivadas de las specs aplicadas (json_each sobre
        # operations) — vocabulario cerrado del registro
        _ops = set()
        for _r in con.execute(
                "SELECT json_each.value FROM changeset_spec, "
                "json_each(json_extract(spec_json,'$.operations')) "
                "WHERE json_extract(json_each.value,'$.op') IS NOT NULL"):
            try:
                _op = json.loads(_r[0]).get("op") if _r[0] else None
            except Exception:
                continue
            if _op:
                _ops.add(_op)
        ops = sorted(_ops)
    finally:
        con.close()
    ts = "generado en el cierre (C2) — no editar a mano"
    return (
        f"<!-- BLOQUE_DERIVADO_BEGIN · generado:<C2> · gsh:{gsh[:16]}… -->\n"
        "# Estado vivo del taller — VISTA, no snapshot\n\n"
        f"- **GSH**: `{gsh}`\n"
        f"- **Eslabones**: {n_cs} ({ap} aplicados · {ab} abortados leídos\n"
        "  como spec)\n"
        f"- **Criterios**: {crit} ({crit_sup} superseded) · **Contratos AST**: {con_tr} · "
        f"**Checks del gate**: {_n_checks} · **Disparadores**: {trig}\n"
        f"- **Deudas abiertas**: {debts_abiertas} · **Tareas pendientes**: "
        f"{no_existe}\n"
        "- **Cobertura por check**: VERDE_PARCIAL por diseño — el check 54\n"
        "  examina 66 de ~601 archivos (ventana contratable, ADR-069)\n"
        f"- **Ops observadas en specs aplicadas** ({len(ops)}): {' '.join(ops)}\n"
        "- **Lo que NO existe (medido, no afirmado)**: instalador Windows\n"
        "  standalone fuera del durable (viaja en `instalador/` + zip\n"
        "  aparte), endpoint JEV real (región 401/403 — ver\n"
        "  JEV_CALIBRACION.json), extractores no-Python YA EXISTEN como\n"
        "  capabilities (json/md/csv stdlib, #499) con contratos en canary\n"
        "  esperando activación por la puerta.\n"
        "- Los 5 campos falsos de la tarjeta rancio se corrigen SOLO con la\n"
        "  regeneración — jamás a mano.\n"
        "<!-- BLOQUE_DERIVADO_END -->"
    )


def bloque_dominio_texto(raiz):
    """El bloque de dominio — schema AGENTS_DOMINIO_V1 (T-06)."""
    con = _db(raiz)
    try:
        extractores = [r[0] for r in con.execute(
            "SELECT id FROM elements WHERE formato_dominio='herramienta' "
            "AND estado='active' ORDER BY id")]
        n_py = con.execute(
            "SELECT COUNT(*) FROM contracts WHERE ruta_archivo LIKE "
            "'%.py'").fetchone()[0]
    finally:
        con.close()
    return (
        f"<!-- BLOQUE_DOMINIO_BEGIN · schema:{SCHEMA_DOMINIO} -->\n"
        "# Dominio del taller\n\n"
        "- **Nombre**: TGD — gobernanza de datos para talleres auditables\n"
        "  (SSoT SQLite + motor Python AST + ley por criterios fallables)\n"
        "- **Lenguajes/frameworks**: Python 3 (stdlib puro) · SQLite\n"
        "  (WAL) · Markdown de vistas · JSON de specs · PowerShell/sh para\n"
        "  el instalador\n"
        "- **Tipos de artefacto**: taller (durable zip) · BD SSoT\n"
        "  (tgd_core.db) · motor contratado por AST · specs por la puerta\n"
        "  · paquete de cierre · evidencias de batería · llaves de\n"
        "  rescate (hex64, canal separado)\n"
        "- **Criterios propios con runner declarado**:\n"
        "  - `AGENTS-STALE-C1/C2` → runner: tgd_agents_card.py --check\n"
        "    stale (GSH y contadores del bloque derivado vs BD)\n"
        "  - `AGENTS-NUCLEO-C3` → runner: tgd_agents_card.py --check\n"
        "    nucleo (sha256 del invariante vs ancla ADR-072)\n"
        "  - `AGENTS-DOMINIO-C4` → runner: tgd_agents_card.py --check\n"
        "    dominio (schema + runner por criterio)\n"
        f"- **Extractores activos**: {', '.join(extractores) or 'ninguno'}\n"
        f"  ({n_py} contratos Python; json/md/csv en canary)\n"
        "<!-- BLOQUE_DOMINIO_END -->"
    )


def generar_tarjeta(raiz, ancla_nucleo):
    """T-02: tarjeta completa = invariante + derivado + dominio. El sha
    del bloque invariante se ancla FUERA del bloque (footer), jamás dentro:
    un hash dentro de su propio bloque es auto-referencia (el bloque
    cambiaría al escribirlo — imposible de anclar)."""
    inv = bloque_invariante_texto()
    der = bloque_derivado_texto(raiz)
    dom = bloque_dominio_texto(raiz)
    return (
        "# AGENTS.md · Taller TGD · tarjeta de arranque (60 segundos)\n\n"
        "> Firmada por bloques: invariante (ley) · derivado (vista BD,\n"
        "> regenerada en C2) · dominio (schema). ADR-072 · RI-8.\n\n"
        + inv + "\n\n" + der + "\n\n" + dom + "\n\n"
        "## Comandos (todos ejecutados o marcados NO_VERIFICADO)\n\n"
        "- `python3 -B 01_Motor_SSoT/tgd_validate.py | tail -3` — raíz y GSH\n"
        "- `python3 -B 01_Motor_SSoT/tgd_deps.py <nodo|archivo>` — dependencias "
        "SUPERIORES/INFERIORES/HORIZONTALES **antes** de escribir la spec "
        "(SUPERIORES va entero en impacto.nodos, ADR-031)\n"
        "- `python3 -B 01_Motor_SSoT/tgd_encoding_check.py` — encoding del arbol "
        "(UTF-16/mojibake) **antes** de afirmar un verificado por texto\n"
        "- `python3 -B 01_Motor_SSoT/tgd_proceso.py <archivos>` — checklist "
        "obligatoria del proceso (**antes** de afirmar un cambio listo)\n"
        "- `python3 -B 01_Motor_SSoT/tgd_preflight.py <spec.json>` — preflight\n"
        "- `python3 -B 01_Motor_SSoT/tgd_amend.py <spec.json> "
        "--expect-hash <GSH>` — enmienda\n"
        "- `python3 -B 06_Herramientas_Auditor/tgd_cierre_sesion.py "
        "--fase <F> --resguardo upload/` — cierre (C2 regenera el bloque "
        "derivado)\n"
        "- `python3 -B 06_Herramientas_Auditor/tgd_agents_card.py "
        "--generar` — regenerar esta tarjeta (bloque derivado)\n\n"
        "> Fuente de verdad: la BD (`02_Base_Datos/tgd_core.db`), el motor\n"
        "> (`01_Motor_SSoT/`) y el MANIFEST ancla. sha256 del bloque\n"
        f"> invariante: `{ancla_nucleo}` (ssot_meta AGENTS_NUCLEO_ANCLA,\n"
        "> ADR-072 — cambiar el bloque sin enmienda = ROJO\n"
        "> AGENTS_NUCLEO_DRIFT).\n"
    )


# ════════════════ checks (T-04..T-07) ════════════════

def check_stale(raiz):
    """AGENTS_STALE: GSH del bloque derivado == GSH vivo; contadores == BD."""
    p = os.path.join(raiz, "AGENTS.md")
    if not os.path.isfile(p):
        return False, ["AGENTS_STALE: AGENTS.md ausente"]
    texto = open(p, encoding="utf-8").read()
    der = _bloque(texto, "der")
    if der is None:
        return False, ["AGENTS_STALE: sin BLOQUE_DERIVADO en AGENTS.md"]
    con = _db(raiz)
    try:
        gsh = con.execute(
            "SELECT state_hash_after FROM changesets ORDER BY id DESC "
            "LIMIT 1").fetchone()[0]
        n_cs = con.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
        crit = con.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL").fetchone()[0]
        con_tr = con.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
    finally:
        con.close()
    fallos = []
    if gsh[:16] not in der:
        fallos.append(
            f"AGENTS_STALE: GSH del bloque derivado ({der[:120]}…) ≠ vivo "
            f"{gsh[:16]}… — la tarjeta describe OTRO estado")
    for etiq, val, patron in (
            ("eslabones", n_cs, r"\*\*Eslabones\*\*: (\d+)"),
            ("criterios", crit, r"\*\*Criterios\*\*: (\d+)"),
            ("contratos", con_tr, r"\*\*Contratos AST\*\*: (\d+)")):
        m = re.search(patron, der)
        if not m or int(m.group(1)) != val:
            fallos.append(
                f"AGENTS_STALE: contador {etiq} del bloque derivado ≠ "
                f"SELECT COUNT(*) = {val}")
    return (not fallos), fallos


def check_nucleo(raiz, ancla):
    """AGENTS_NUCLEO_DRIFT: sha256 del bloque invariante == ancla."""
    p = os.path.join(raiz, "AGENTS.md")
    if not os.path.isfile(p):
        return False, ["AGENTS_NUCLEO_DRIFT: AGENTS.md ausente"]
    texto = open(p, encoding="utf-8").read()
    inv = _bloque(texto, "inv")
    if inv is None:
        return False, ["AGENTS_NUCLEO_DRIFT: sin BLOQUE_INVARIANTE"]
    sha = hashlib.sha256(inv.encode("utf-8")).hexdigest()
    fallos = [] if sha == ancla else [
        f"AGENTS_NUCLEO_DRIFT: sha256 del bloque invariante {sha[:16]}… ≠ "
        f"ancla {ancla[:16]}… — la ley cambió sin enmienda (ADR-015 §7)"]
    return (not fallos), fallos


def check_dominio(raiz):
    """AGENTS_DOMINIO_SCHEMA: el bloque dominio valida contra el schema —
    cada criterio propio con runner declarado, schema marcado."""
    p = os.path.join(raiz, "AGENTS.md")
    if not os.path.isfile(p):
        return False, ["AGENTS_DOMINIO_SCHEMA: AGENTS.md ausente"]
    texto = open(p, encoding="utf-8").read()
    dom = _bloque(texto, "dom")
    if dom is None:
        return False, ["AGENTS_DOMINIO_SCHEMA: sin BLOQUE_DOMINIO"]
    fallos = []
    if f"schema:{SCHEMA_DOMINIO}" not in dom:
        fallos.append(
            f"AGENTS_DOMINIO_SCHEMA: el marcador no declara schema:"
            f"{SCHEMA_DOMINIO}")
    # cada criterio AGENTS-*-C? declarado DEBE llevar runner declarado.
    # La etiqueta puede agrupar varios códigos (C1/C2) — se expande cada
    # código individual y se exige runner en la propia línea.
    declarados = set()
    for m in re.finditer(r"`(AGENTS-[A-Z0-9]+(?:-[A-Z0-9]+)+)`", dom):
        declarados.add(m.group(1))
    for m in re.finditer(r"`AGENTS-([A-Z0-9]+)-C(\d+)(?:/C(\d+)+)?`", dom):
        pref = m.group(1)
        c1 = m.group(2)
        c2 = m.group(3)
        declarados.add(f"AGENTS-{pref}-C{c1}")
        if c2:
            declarados.add(f"AGENTS-{pref}-C{c2}")
    for criterio in sorted(declarados):
        lineas = [l for l in dom.split("\n") if criterio in l]
        if lineas and "runner:" not in lineas[0] and "runner " not in lineas[0]:
            fallos.append(
                f"AGENTS_DOMINIO_SCHEMA: criterio {criterio} sin runner "
                "declarado — no es verificable (fallable)")
    # extractores activos: deben existir en elements
    con = _db(raiz)
    try:
        vivos = {r[0] for r in con.execute(
            "SELECT id FROM elements WHERE formato_dominio='herramienta' "
            "AND estado='active'")}
    finally:
        con.close()
    for m in re.finditer(r"`(CAP:[A-Z_0-9]+)`", dom):
        if m.group(1) not in vivos:
            fallos.append(
                f"AGENTS_DOMINIO_SCHEMA: extractor {m.group(1)} declarado "
                "en dominio pero NO activo en elements")
    return (not fallos), fallos


RECEIPT_VERIFIERS = {}


def registrar_verificador_recibo(fuente, verificador):
    """Registro de c?digo para herramientas nativas de plataforma.

    El JSON del agente nunca se registra a s? mismo. Un verificador debe
    consultar la plataforma/herramienta y devolver True solo con evidencia
    nativa verificable.
    """
    if fuente not in ("plataforma", "herramienta_de_subida") or not callable(verificador):
        raise ValueError("verificador de recibo inv?lido")
    RECEIPT_VERIFIERS[fuente] = verificador


def _aplicabilidad_entrega(d):
    """La ausencia de campo no equivale a no-aplicaci?n ni a VERDE."""
    if "entrega_aplicable" in d:
        valor = d["entrega_aplicable"]
        if not isinstance(valor, bool):
            return None, "ENTREGA_APLICABILIDAD_INVALIDA: entrega_aplicable debe ser booleano"
    elif "entrega" not in d:
        return None, ("ENTREGA_APLICABILIDAD_NO_DECLARADA: declare entrega=true/false "
                      "o entrega_aplicable=true/false; la ausencia no es VERDE")
    else:
        valor = d["entrega"]
        if valor is None:
            return None, "ENTREGA_APLICABILIDAD_INVALIDA: null no es VERDE ni no-aplicaci?n"
    if valor is False:
        motivo = str(d.get("motivo_no_aplicacion") or "").strip()
        if not motivo:
            return None, ("ENTREGA_NO_APLICABLE_SIN_MOTIVO: la no-aplicaci?n debe ser "
                          "expl?cita y tener motivo_no_aplicacion")
        return False, motivo
    return True, ""


def medir_entrega(raiz_cierre_json):
    """Mide aplicabilidad y recibos externos sin tratar la ausencia como VERDE.

    Devuelve estado, numerador/denominador y mensajes. El denominador es la
    lista real `entregas`; sin lista, una entrega declarada cuenta como 1.
    """
    try:
        d = json.loads(open(raiz_cierre_json, encoding="utf-8").read())
    except (OSError, ValueError) as exc:
        return {"estado": "NO_VERIFICADO", "numerador": 0, "denominador": None,
                "aplicacion": "NO_DERIVABLE",
                "mensajes": [f"ENTREGA_NO_SUBIDA: cierre ilegible: {exc}"]}
    if not isinstance(d, dict):
        return {"estado": "NO_VERIFICADO", "numerador": 0, "denominador": None,
                "aplicacion": "NO_DERIVABLE",
                "mensajes": ["ENTREGA_APLICABILIDAD_INVALIDA: el cierre debe ser objeto"]}
    aplicable, detalle = _aplicabilidad_entrega(d)
    if aplicable is False:
        return {"estado": "NO_APLICABLE", "numerador": 0, "denominador": 0,
                "aplicacion": "0/0", "mensajes": [
                    "ENTREGA_NO_APLICABLE: " + detalle + "; DENOMINADOR=0"]}
    if aplicable is None:
        return {"estado": "NO_VERIFICADO", "numerador": 0, "denominador": None,
                "aplicacion": "NO_DERIVABLE", "mensajes": [detalle]}

    if "entregas" in d:
        items = d["entregas"]
        if not isinstance(items, list) or not items or not all(isinstance(x, dict) for x in items):
            return {"estado": "NO_VERIFICADO", "numerador": 0, "denominador": 0,
                    "aplicacion": "0/0", "mensajes": [
                        "ENTREGA_DENOMINADOR_INVALIDO: entregas debe ser lista no vac?a de objetos"]}
    else:
        items = [d]
    verificadas = 0
    rojos = []
    no_verificados = []
    for indice, item in enumerate(items, 1):
        recibo = item.get("recibo_subida")
        externo_ok = (
            isinstance(recibo, dict)
            and recibo.get("fuente") in ("plataforma", "herramienta_de_subida")
            and bool(recibo.get("archivo_id") or recibo.get("ruta_descarga"))
            and bool(recibo.get("sha256_archivo"))
        )
        prefijo = f"entrega {indice}/{len(items)}"
        if item.get("subida") is not None and not externo_ok:
            rojos.append("ENTREGA_AUTOCERTIFICADA: " + prefijo +
                         " declara subida sin recibo externo verificable (ADR-050 ?3)")
            continue
        if not externo_ok:
            no_verificados.append("ENTREGA_NO_SUBIDA: " + prefijo +
                                  " sin recibo externo verificable; NO_VERIFICADO, no VERDE")
            continue
        verificador = RECEIPT_VERIFIERS.get(recibo.get("fuente"))
        if verificador is None:
            if item.get("subida") is not None:
                rojos.append("ENTREGA_AUTOCERTIFICADA: " + prefijo +
                             " sin verificador nativo registrado")
            else:
                no_verificados.append("ENTREGA_RECIBO_NO_NATIVO: " + prefijo)
            continue
        try:
            nativo_ok = verificador(recibo, item) is True
        except Exception as exc:
            no_verificados.append(f"ENTREGA_VERIFICADOR_FALLO: {prefijo}: {type(exc).__name__}")
            continue
        if nativo_ok is True:
            verificadas += 1
        else:
            no_verificados.append("ENTREGA_RECIBO_NO_VERIFICADO: " + prefijo)
    estado = "ROJO" if rojos else ("VERDE" if verificadas == len(items) else "NO_VERIFICADO")
    mensajes = rojos or no_verificados
    return {"estado": estado, "numerador": verificadas, "denominador": len(items),
            "aplicacion": f"{verificadas}/{len(items)}", "mensajes": mensajes}


def check_entrega(raiz_cierre_json):
    """Compatibilidad: True s?lo con todas las entregas verificadas.

    NO_APLICABLE y NO_VERIFICADO nunca se convierten en True. El detalle de
    aplicaci?n/denominador se publica con medir_entrega y por el CLI.
    """
    resultado = medir_entrega(raiz_cierre_json)
    if resultado["estado"] == "VERDE":
        return True, []
    if resultado["estado"] == "ROJO":
        return False, resultado["mensajes"]
    return None, resultado["mensajes"]


def _ancla_de_bd(raiz):
    con = _db(raiz)
    try:
        r = con.execute(
            "SELECT value FROM ssot_meta WHERE key='AGENTS_NUCLEO_ANCLA'"
        ).fetchone()
        return r[0] if r else None
    finally:
        con.close()


def main():
    ap = argparse.ArgumentParser(
        description="Tarjeta AGENTS.md en 3 bloques (ADR-072): genera y "
                    "verifica. Herramienta de auditoría, no motor.")
    ap.add_argument("--raiz", default=None)
    ap.add_argument("--generar", action="store_true",
                    help="regenerar AGENTS.md (bloques derivado+dominio)")
    ap.add_argument("--ancla", default=None,
                    help="sha256 del bloque invariante (en la BD: "
                         "AGENTS_NUCLEO_ANCLA)")
    ap.add_argument("--check", choices=["stale", "nucleo", "dominio",
                                        "entrega"])
    ap.add_argument("--cierre", default=None,
                    help="JSON de cierre para --check entrega")
    ap.add_argument("--salir", action="store_true",
                    help="exit 1 en ROJO (para el gate)")
    args = ap.parse_args()

    raiz = args.raiz or os.getcwd()
    if args.generar:
        ancla = args.ancla or _ancla_de_bd(raiz)
        if not ancla:
            raise SystemExit(
                "AGENTS_CARD: falta ancla del invariante — meta "
                "AGENTS_NUCLEO_ANCLA o --ancla")
        tarjeta = generar_tarjeta(raiz, ancla)
        with open(os.path.join(raiz, "AGENTS.md"), "w",
                  encoding="utf-8", newline="\n") as f:
            f.write(tarjeta)
        print(f"AGENTS.md regenerada ({len(tarjeta)} B) · ancla "
              f"{ancla[:16]}…")
        return
    if args.check:
        resultado_entrega = None
        if args.check == "stale":
            ok, fallos = check_stale(raiz)
        elif args.check == "nucleo":
            ancla = args.ancla or _ancla_de_bd(raiz) or ""
            ok, fallos = check_nucleo(raiz, ancla)
        elif args.check == "dominio":
            ok, fallos = check_dominio(raiz)
        else:
            if not args.cierre:
                raise SystemExit(
                    "ENTREGA_NO_SUBIDA: falta --cierre <json de cierre>")
            resultado_entrega = medir_entrega(args.cierre)
            ok, fallos = check_entrega(args.cierre)
        etiqueta = (resultado_entrega["estado"] if resultado_entrega
                    else ("NO_VERIFICADO" if ok is None else "ROJO"))
        for f in fallos:
            print(f"[{etiqueta}] {f}")
        if resultado_entrega:
            print(f"{resultado_entrega['estado']} ENTREGA: "
                  f"APLICACION={resultado_entrega['aplicacion']}; "
                  f"DENOMINADOR={resultado_entrega['denominador']}")
        elif ok is True:
            print(f"VERDE {args.check.upper()}: tarjeta conforme "
                  "(ADR-072)")
        elif ok is None:
            print(f"NO_VERIFICADO {args.check.upper()}: sin recibo "
                  "externo — jamás VERDE (r3)")
        if args.salir:
            # None (NO_VERIFICADO/NO_APLICABLE) no aborta el gate ni lo abre: exit 2
            sys.exit({True: 0, False: 1, None: 2}[ok])
        return
    ap.print_help()


if __name__ == "__main__":
    main()

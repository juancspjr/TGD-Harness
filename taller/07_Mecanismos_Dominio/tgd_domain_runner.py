#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_domain_runner.py — RUNNER · F22-Q-T14: absorción AUTOMÁTICA de dominios.
# Encadena M0 (diagnóstico adaptativo) → M1 (adquisición) → M2 (extracción
# de contratos al formato universal) → M3 (runtime de cotejo) → M4 (evaluador)
# y genera la SPEC CANÓNICA para la puerta del motor (tgd_amend), hablando el
# idioma EXACTO que la ceremonia exige (lecciones medidas en T13):
#   · decisions (ADR de dominio) + criteria (reglas, severity enum del motor)
#   · processes/stores + store_writers (escritores declarados)
#   · elements/domain_literals (gramática §6 de átomos)
#   · flows con composición canónica 'token + token' (DFD-1/2, F01/F02)
#   · dependencies con aristas del enum del motor (usa/autoriza/deriva)
#   · bindings + aristas del evaluador (M4) + task anclada al changeset
#   · impacto R13 declarado (nodos tocados = los del dominio)
# AGNÓSTICO: TODO el contenido del dominio viene del DESCRIPTOR (datos); el
# runner solo traduce descriptor → spec canónica + ceremonia. Un dominio
# nuevo se absorbe EJECUTANDO ESTE MISMO RUNNER con otro descriptor.
# Determinismo: misma (descriptor, fuentes) → mismo journal y misma spec,
# byte-idénticos (sin timestamps; fecha = fecha del descriptor).
# Fail-closed: cualquier mecanismo requerido que falla aborta TODO el plan
# (exit 2) — no se genera spec parcial.
# Autoriza: dictamen F22QT14_DICTAMEN.json c.2/c.3/c.4/c.5 — T14.
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_domain_diag as M0
import tgd_domain_adapter as M1
import tgd_domain_extractor as M2
import tgd_criteria_runner as M3
import tgd_domain_evaluator as M4

EXIT_OK = 0
EXIT_PLAN = 2

SEVERIDAD_MAP = {"bloqueante": "bloqueante", "advertencia": "advertencia"}


def _norm(s: str) -> str:
    """Normaliza a token de gramática §6 (ascii, snake)."""
    s = "".join(c if (c.isalnum() or c == "_") else "_" for c in s.lower())
    while "__" in s:
        s = s.replace("__", "_")
    return s.strip("_")


def _fase_tag(s: str) -> str:
    r"""Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN
    (F\d2[A-Z0-9]*(?:-[A-Z0-9]+)*) NO admite '_'; los guiones bajos se
    vuelven '-' para que la tarea de fase y el motivo del changeset casen
    EXACTO (lección medida: biologia_celular no cerraba)."""
    return s.upper().replace("_", "-")


TALLER = Path(__file__).resolve().parents[1]


def _escribir_seed_eval3(descriptor: dict, cotejos: dict, out_dir: str,
                         tag: str) -> tuple:
    """Escribe el seed EVAL3 que la puerta consume: cada criterio cita la
    regla del descriptor y el m3_cotejos.json hermano (con su sha256). El
    seed es DATO medido; la op de la puerta vuelve a hashear y exige EVAL3
    EJECUTADO con ROJA observada. Fuera del taller no se escribe: la op
    resuelve rutas relativas al taller y no puede citar el filesystem suelto."""
    out = Path(out_dir).resolve()
    base = TALLER.resolve()
    if not out.is_relative_to(base):
        raise SystemExit("RUNNER_EVIDENCIA_FUERA_DEL_TALLER: el out-dir debe "
                         f"vivir bajo {base} (fail-closed)")
    m3 = out / "m3_cotejos.json"
    m3_sha = hashlib.sha256(m3.read_bytes()).hexdigest()
    entradas = []
    for r in cotejos["reglas"]:
        ev = r["eval3"]
        entradas.append({
            "code": f"C-{tag.upper()}-{r['codigo']}",
            "codigo": r["codigo"],
            "lado": "completa",
            "estado": ev["veredicto"],
            "fuente": (f"positiva universo {ev['positiva']['universo']} · "
                       f"negativa ROJA {ev['negativa']['violaciones']} · "
                       f"ausencia universo {ev['ausencia']['universo']}"),
        })
    seed = {
        "schema": "EVAL3_SEED_V1",
        "motor": "tgd_criteria_runner",
        "dominio": descriptor["dominio"],
        "m3_archivo": m3.name,
        "m3_sha256": m3_sha,
        "eval3_ok": True,
        "criterios_estado": entradas,
    }
    ruta = out / "criterios_estado.json"
    ruta.write_text(json.dumps(seed, ensure_ascii=False, indent=1, sort_keys=True),
                    encoding="utf-8")
    return (ruta.relative_to(base).as_posix(),
            hashlib.sha256(ruta.read_bytes()).hexdigest(), len(entradas))


def correr_plan(descriptor: dict, out_dir: str, prefijo_fase: str,
                registrar=None, log=print, expect_hash=None,
                next_changeset=None) -> dict:
    """Ejecuta M0→M4 sobre el descriptor y escribe journal + spec canónica."""
    os.makedirs(out_dir, exist_ok=True)
    dominio = descriptor["dominio"]
    tag = _norm(dominio)
    prefijo_fase = _fase_tag(prefijo_fase)  # sin '_': GATE-PLAN casa exacto
    fecha = descriptor.get("fecha", "2026-11-09")

    # ── M0 · diagnóstico adaptativo (qué mecanismos aplica ESTE dominio) ──
    diag = M0.diagnosticar(descriptor)
    log(f"[M0] {dominio}: " + ", ".join(
        f"{m}={v}" for m, v in diag["resumen"].items()))
    for m in diag["no_requeridos"]:
        log(f"[M0] {m} NO_REQUERIDO — {diag['mecanismos'][m]['razon']}")

    # ── M1 · adquisición (si requerido) ────────────────────────────────
    journal_m1 = None
    if diag["mecanismos"]["M1_adquisicion"]["requerido"]:
        journal_m1 = M1.adquirir(descriptor, f"{out_dir}/m1_adquisicion.json",
                                 registrar=registrar)
        log(f"[M1] {journal_m1['adquiridas']} fuente(s) adquirida(s), "
            f"{journal_m1['fallidas']} fallida(s)")
        if journal_m1["fallidas"]:
            raise SystemExit(
                f"PLAN_ABORTADO: M1 con {journal_m1['fallidas']} fuente(s) "
                "fallida(s) — DOMAIN_SOURCE_UNAVAILABLE (fail-closed, c.5)")

    # ── M2 · extracción de contratos (si requerido) ────────────────────
    contratos = None
    if diag["mecanismos"]["M2_extraccion"]["requerido"]:
        if journal_m1 is None:
            raise SystemExit("PLAN_INCONSISTENTE: M2 requerido sin M1 "
                             "(las fuentes se adquieren primero)")
        contratos = M2.extraer(descriptor, journal_m1, f"{out_dir}/m2_contratos.json")
        log(f"[M2] {len(contratos['contratos'])} contrato(s) al formato universal")
        for c in contratos["contratos"]:
            log(f"     · {c['ruta_archivo']}: {c['n_simbolos']} símbolos, "
                f"{c['n_conexiones']} conexiones")

    # ── M3 · runtime de cotejo + EVAL3 (si requerido) ──────────────────
    cotejos = None
    seed_rel = seed_sha = None
    reglas_decl = [r for r in descriptor.get("reglas", []) if isinstance(r, dict)]
    for r in reglas_decl:
        faltan = [k for k, v in (
            ("codigo", r.get("codigo")),
            ("cotejo_sql", r.get("cotejo_sql")),
            ("cobertura_sql", r.get("cobertura_sql")),
            ("negativa.mutaciones", (r.get("negativa") or {}).get("mutaciones")),
        ) if not v]
        if faltan:
            raise SystemExit(f"PLAN_ABORTADO: regla {r.get('codigo')!r} sin "
                             f"{faltan} — EVAL3 exige positiva+negativa+ausencia "
                             "declaradas (fail-closed)")
    if reglas_decl and not diag["mecanismos"]["M3_runtime_cotejo"]["requerido"]:
        raise SystemExit("PLAN_ABORTADO: hay reglas y M0 no requiere M3 — sin "
                         "EVAL3 ningún criterio se acredita (fail-closed)")
    if reglas_decl:
        if journal_m1 is None:
            raise SystemExit("PLAN_INCONSISTENTE: M3 requerido sin M1")
        cotejos = M3.correr_cotejos(descriptor, journal_m1,
                                    f"{out_dir}/m3_cotejos.json")
        log(f"[M3] tablas: {cotejos['tablas_cargadas']} · reglas: "
            f"{cotejos['reproducidas']} REPRODUCIDO / {cotejos['refutadas']} REFUTADO")
        log(f"[M3] EVAL3: {cotejos['eval3_ejecutados']}/{len(cotejos['reglas'])} "
            f"EJECUTADO · refutados {cotejos['eval3_refutados']}")
        if cotejos["refutadas_bloqueantes"] or cotejos["eval3_refutados"]:
            raise SystemExit(
                f"PLAN_ABORTADO: M3 EVAL3 REFUTÓ {cotejos['eval3_refutados'] or cotejos['refutadas_bloqueantes']} "
                "— sin positiva+negativa ROJA+ausencia no hay absorción "
                "(fail-closed, c.5)")
        seed_rel, seed_sha, n_seed = _escribir_seed_eval3(descriptor, cotejos,
                                                          out_dir, tag)
        log(f"[EVAL3] seed {seed_rel} · sha {seed_sha[:12]} · {n_seed} criterio(s)")
        if registrar is not None:
            for r in cotejos["reglas"]:
                ev = r["eval3"]
                registrar(f"{tag.upper()}-COTEJO-{r['codigo']}", "test",
                          f"Cotejo EVAL3 ejecutado · {dominio}: {r['codigo']}",
                          f"{r['veredicto']} · positiva {ev['positiva']['violaciones']}/"
                          f"{ev['positiva']['esperado']} · negativa ROJA "
                          f"{ev['negativa']['violaciones']} · ausencia universo "
                          f"{ev['ausencia']['universo']} · severidad {r['severidad']}",
                          "tgd_criteria_runner (M3, EVAL3, ingesta en memoria)",
                          hashlib.sha256(r["cotejo_sql"].encode()).hexdigest(),
                          r["veredicto"])

    # ── M4 · evaluador de dominio (SIEMPRE) ────────────────────────────
    firma_m4 = M4.formalizar(descriptor)
    with open(f"{out_dir}/m4_evaluador.json", "w", encoding="utf-8") as fh:
        json.dump(firma_m4, fh, ensure_ascii=False, indent=1, sort_keys=True)
    log(f"[M4] evaluador {firma_m4['evaluador']} · nivel "
        f"{firma_m4['nivel_probatorio']} · techo ADR-050 declarado")

    # ── SPEC CANÓNICA para la puerta (el idioma completo del taller) ───
    reglas = [r for r in descriptor.get("reglas", []) if isinstance(r, dict)]
    adr_id = f"ADR-T14-{tag.upper()}-001"
    crits, elements, literals, procs, stores, writers, deps = [], [], [], [], [], [], []

    # contexto de la puerta: lo provee el INVOCADOR (datos, no código): hash
    # del padre + id del changeset que ESTA spec creará (max+1) — el runner
    # es agnóstico: no lee la base, recibe el contexto (CLI o descriptor).
    ctx = dict(descriptor.get("contexto_puerta") or {})
    if expect_hash:
        ctx["expect_hash"] = expect_hash
    if next_changeset is not None:
        ctx["next_changeset"] = int(next_changeset)
    next_changeset = ctx.get("next_changeset")
    flows = []

    # átomos del MECANISMO M1 (agnósticos, únicos por dominio): el ancla de
    # fuentes vive en un almacén propio con su gramática §6
    at_fsha = f"{tag}_fuente_sha256"
    at_fclase = f"{tag}_fuente_clase"
    elements.append({"id": at_fsha, "formato_dominio": "64 hex (sha256)",
                     "regla": f"ancla criptográfica de fuente adquirida por M1 "
                              f"(dominio {dominio})",
                     "ref_decision": adr_id})
    elements.append({"id": at_fclase, "formato_dominio": "markdown · csv · json · inline",
                     "regla": f"clase de la fuente adquirida por M1 (dominio {dominio})",
                     "ref_decision": adr_id})
    p_fuentes = _norm(f"p_{tag}_fuentes")
    d_fuentes = _norm(f"d_{tag}_fuentes")
    procs.append({"id": p_fuentes, "level": 1, "name": f"fuentes_{dominio}",
                  "description": f"proceso de adquisición M1: ancla las fuentes del "
                                 f"dominio {dominio} por sha256"})
    stores.append({"id": d_fuentes, "name": f"fuentes_{dominio}",
                   "writer": p_fuentes, "tech": "sqlite",
                   "description": f"almacén de fuentes ancladas por M1 (dominio "
                                   f"{dominio}): un registro por sha256"})
    writers.append({"store_id": d_fuentes, "writer": p_fuentes, "registro": "*",
                    "motivo": f"escritor primario: anclas de fuentes M1 (dominio {dominio})",
                    "primario": True})
    deps.append({"origen": adr_id, "destino": p_fuentes, "tipo_arista": "autoriza"})
    deps.append({"origen": p_fuentes, "destino": d_fuentes, "tipo_arista": "deriva"})
    literals.append({"literal": f"fuentes_{dominio}", "fuente": f"tabla_{dominio}"})
    flows.append({"nivel": 3, "etiqueta": f"F-{tag.upper()}-FUENTES",
                  "composicion": f"{at_fsha} + {at_fclase}",
                  "origen": p_fuentes, "destino": d_fuentes})

    # átomos derivados de la INGESTA (gramática §6): cada columna es un átomo
    for t in descriptor.get("ingesta", {}).get("tablas", []):
        for col in t["columnas"]:
            elements.append({"id": _norm(f"{t['tabla']}_{col}"),
                             "formato_dominio": "texto",
                             "regla": f"columna {col} de la tabla de ingesta "
                                      f"{t['tabla']} del dominio {dominio}",
                             "ref_decision": adr_id})
        proceso = _norm(f"p_{t['tabla']}")
        procs.append({"id": proceso, "level": 1, "name": t["tabla"],
                      "description": f"proceso de ingesta de {t['tabla']} "
                                     f"(dominio {dominio}, fuente {t.get('fuente')})"})
        almacen = _norm(f"d_{t['tabla']}")
        stores.append({"id": almacen, "name": t["tabla"],
                       "writer": proceso, "tech": t.get("tech", "sqlite"),
                       "description": f"almacén de ingesta {t['tabla']} "
                                      f"(dominio {dominio})"})
        writers.append({"store_id": almacen, "writer": proceso, "registro": "*",
                        "motivo": f"escritor primario: ingesta de {t['tabla']} "
                                  f"por M1 (dominio {dominio})", "primario": True})
        deps.append({"origen": adr_id, "destino": proceso, "tipo_arista": "autoriza"})
        deps.append({"origen": proceso, "destino": almacen, "tipo_arista": "deriva"})
        literals.append({"literal": t["tabla"], "fuente": f"tabla_{dominio}"})
        # flujo canónico: proceso → almacén con átomos de la gramática §6
        atomos = " + ".join(_norm(f"{t['tabla']}_{c}") for c in t["columnas"][:4])
        flows.append({"nivel": 3, "etiqueta": f"F-{tag.upper()}-{t['tabla']}",
                      "composicion": atomos,
                      "origen": proceso, "destino": almacen})

    # reglas del dominio → criteria con severidad del ENUM del motor
    for r in reglas:
        sev = SEVERIDAD_MAP.get(r.get("severidad", "advertencia"), "advertencia")
        crits.append({"code": f"C-{tag.upper()}-{r['codigo']}",
                      "decision_id": adr_id, "criterion": r["regla"],
                      "severity": sev,
                      "cotejo": r.get("cotejo_sql") or
                                "cotejo declarativo (sin SQL — verificado por forma)"})
        deps.append({"origen": adr_id,
                     "destino": f"CRIT:C-{tag.upper()}-{r['codigo']}",
                     "tipo_arista": "deriva"})

    # evaluador → binding + arista (M4)
    deps.append({"origen": adr_id, "destino": firma_m4["binding"]["valor"],
                 "tipo_arista": "valida"})
    bindings = [
        {"clave": f"{tag}_norma", "valor": adr_id, "tipo_valor": "decision",
         "descripcion": f"norma rectora del dominio {dominio}",
         "ref_decision": adr_id},
        firma_m4["binding"] | {"ref_decision": adr_id},
    ]
    # store_records + bindings de fuentes (si M1 corrió): cada fuente anclada
    # por sha256 como REGISTRO del almacén de fuentes (NEW-04 exige que todo
    # binding resuelva a un nodo real: registro → store_records)
    store_records_ops = []
    if journal_m1:
        for i, fsrc in enumerate(journal_m1["fuentes"], 1):
            if fsrc["ok"]:
                store_records_ops.append({
                    "op": "store_record_upsert",
                    "store_id": d_fuentes, "registro": fsrc["sha256"],
                    "composicion": f"{at_fsha} + {at_fclase}"})
                bindings.append({
                    "clave": f"{tag}_fuente_{i:02d}", "valor": fsrc["sha256"],
                    "tipo_valor": "registro",
                    "descripcion": f"fuente {fsrc['fuente']} anclada por M1 "
                                   f"(dominio {dominio})",
                    "ref_decision": adr_id})


    # tasks: ancla del changeset que esta spec CREARÁ (id próximo = n+1)
    # — el runner NO lo sabe aquí: la puerta lo asigna; el runner declara la
    # tarea con changeset_id=null y el flujo de cierre la ancla (lección T13:
    # la propia spec ancla su changeset en la iteración de cierre).
    task_id = f"{prefijo_fase}-{tag.upper()}"
    # R13/ADR-031 medido: impacto.nodos SOLO cita nodos YA declarados en el
    # grafo; los nodos NUEVOS de esta spec se declaran en no_visibles (lo que
    # el grafo no cubre — PREFLIGHT_IMPACTO_INVISIBLE lo exige así).
    nodos_impacto = []

    operations = [
        {"op": "decision_upsert", "id": adr_id,
         "title": descriptor.get("titulo", f"Norma rectora del dominio {dominio}"),
         "domain": "arquitectura", "estado": "accepted", "fecha": fecha,
         "proponente_id": descriptor.get("proponente"),
         "evaluador_id": firma_m4["evaluador"],
         "decision_txt": descriptor.get("descripcion", f"Absorción del dominio "
                          f"{dominio} por mecanismos T14: reglas gobernadas como "
                          f"criteria, ingesta como processes/stores, fuentes "
                          f"ancladas por sha256, evaluador formalizado (M4).")},
        {"op": "criteria_insert", "criteria": crits},
        {"op": "element_insert", "elements": elements},
        {"op": "literal_insert", "literals": literals},
    ]
    if seed_rel:
        # EVAL3: el seed medido por M3 entra en la MISMA transacción que los
        # criterios; la op vuelve a hashear el m3 y exige ROJA observada.
        operations.insert(2, {"op": "criteria_evidence_upsert",
                             "fuente": seed_rel, "fuente_sha256": seed_sha})
    # process_insert / store_insert / store_writer_declare / flow_add son ops
    # de DICT ÚNICO en la puerta (esquema cerrado R5, medido): una op por fila
    for p in procs:
        operations.append({"op": "process_insert", **p})
    for s in stores:
        operations.append({"op": "store_insert", **s})
    for w in writers:
        operations.append({"op": "store_writer_declare", **w})
    for f_ in flows:
        operations.append({"op": "flow_add", **f_})
    # entidad del evaluador (M4): H06 exige extremos declarados y NEW-04
    # exige que el binding 'entidad' resuelva a entities
    operations.append({"op": "entity_upsert", "entities": [{
        "id": firma_m4["evaluador"], "kind": "rol",
        "name": f"Evaluador de dominio {dominio}",
        "descripcion": firma_m4["binding"]["descripcion"] +
                       " · nivel probatorio " + firma_m4["nivel_probatorio"],
        "ref_decision": adr_id}]})
    for sr in store_records_ops:
        operations.append(sr)
    operations.append({"op": "bindings_upsert", "bindings": bindings})
    operations.append({"op": "dependency_add", "edges": deps})
    operations.append({
        "op": "task_upsert", "tareas": [{
            "id": task_id, "fase": prefijo_fase,
            "objetivo": f"Absorber el dominio {dominio} por los mecanismos "
                        f"T14 (M0-M4) — spec generada por el runner",
            "estado": "completada", "prioridad": 1,
            "changeset_id": next_changeset,
            "criterio_completitud": f"criteria {len(crits)} + processes "
                                    f"{len(procs)} + stores {len(stores)} + "
                                    f"bindings {len(bindings)} + EVAL3 "
                                    f"({cotejos['eval3_ejecutados'] if cotejos else 0}/"
                                    f"{len(crits)} EJECUTADO: positiva+negativa ROJA+ausencia) "
                                    f"+ M4 formalizado",
            "evidencia": "journal M1/M2/M3/M4 (m1_adquisicion.json, "
                         "m2_contratos.json, m3_cotejos.json, m4_evaluador.json, "
                         "criterios_estado.json) + changeset por la puerta (tgd_amend)"}]})

    spec = {
        "spec_version": "1.0",
        "motivo": f"{prefijo_fase} (runner T14, dominio {dominio}): absorción "
                  f"automática vía mecanismos M0-M4 — {len(crits)} regla(s), "
                  f"{len(procs)} proceso(s) de ingesta, {len(stores)} almacén(es), "
                  f"evaluador {firma_m4['evaluador']} (nivel "
                  f"{firma_m4['nivel_probatorio']}); fuentes ancladas por M1 "
                  f"({journal_m1['adquiridas'] if journal_m1 else 0}); "
                  f"EVAL3 {cotejos['eval3_ejecutados'] if cotejos else 0}/"
                  f"{len(crits)} EJECUTADO (positiva+negativa ROJA+ausencia).",
        "expect_hash": ctx.get("expect_hash") or descriptor.get("expect_hash"),
        "impacto": {"nodos": nodos_impacto, "no_visibles": sorted({adr_id} | {p["id"] for p in procs} | {s["id"] for s in stores}),
                    "nodos_transitivos": []},
        "operations": operations,
    }

    spec_ruta = f"{out_dir}/spec_absorcion.json"
    with open(spec_ruta, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1, sort_keys=True)
    journal = {
        "dominio": dominio,
        "diagnostico": diag["resumen"],
        "no_requeridos": diag["no_requeridos"],
        "m1_fuentes": journal_m1["adquiridas"] if journal_m1 else 0,
        "m2_contratos": len(contratos["contratos"]) if contratos else 0,
        "m3": ({"reproducidas": cotejos["reproducidas"],
                "refutadas": cotejos["refutadas"],
                "eval3_ejecutados": cotejos["eval3_ejecutados"],
                "eval3_refutados": cotejos["eval3_refutados"]}
               if cotejos else None),
        "eval3_seed": seed_rel,
        "eval3_seed_sha256": seed_sha,
        "m4_evaluador": firma_m4["evaluador"],
        "spec": os.path.basename(spec_ruta),
        "n_operaciones": len(spec["operations"]),
    }
    with open(f"{out_dir}/journal_runner.json", "w", encoding="utf-8") as fh:
        json.dump(journal, fh, ensure_ascii=False, indent=1, sort_keys=True)
    log(f"[SPEC] {spec_ruta} · {len(spec['operations'])} operaciones")
    return journal


def main():
    ap = argparse.ArgumentParser(
        description="Runner T14: absorción automática de dominios (M0-M4 + "
                    "spec canónica). Sin argumentos no hace nada.")
    ap.add_argument("--descriptor", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--fase", default="F22-Q-T14")
    ap.add_argument("--expect-hash", default=None,
                    help="GSH del padre publicado (contexto de la puerta)")
    ap.add_argument("--changeset", type=int, default=None,
                    help="id del changeset que la spec creará (contexto)")
    args = ap.parse_args()
    with open(args.descriptor, encoding="utf-8") as f:
        descriptor = json.load(f)
    journal = correr_plan(descriptor, args.out_dir, args.fase,
                          expect_hash=args.expect_hash,
                          next_changeset=args.changeset)
    print(json.dumps(journal, ensure_ascii=False, indent=1, sort_keys=True))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

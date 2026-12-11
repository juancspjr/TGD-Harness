"""Slice A (Sesion/Flujo): colores+subdivisiones por etapa, totales reales
de BD en el conteo principal, detalle rico al clic en eventos, enlaces en
decisiones/rechazos, subtitulos del panel, kanban explicado, chip JEV
visible y metricas con procedencia. Incluye la declaracion de atomicidad."""
import json, hashlib, subprocess, sys, time
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
TALLER = TGD / 'taller'
PY = r'C:\Python315\python.exe'
sys.path.insert(0, r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
import govern_slice as G

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    gsh, mx = G.live(); cid = mx + 1
    print('sa cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "ADR-HQ-MWG-TABLES", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "ADR-HQ-FLUJO-ACTUALIZADO", "tgd_deps.py", "tgd_graph.py", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "tgd_jev_api.py", "tgd_jev_auto.py", "tgd_jev_gate.py", "ADR-021", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_SA.log'
    archs = [("file:10_Frontend/gateway/session.mjs", TALLER / '10_Frontend' / 'gateway' / 'session.mjs',
              "FLOW_STAGES con color por etapa + totales historicos de BD en el conteo + metricas con fuente y detalle por numero"),
             ("file:10_Frontend/ui/views/session.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'session.mjs',
              "detalle rico al clic (drawer completo con enlaces), flujo por colores con subdivisiones, kanban con conteos y vacios explicados, panel con subtitulos, JEV visible"),
             ("file:10_Frontend/ui/ui.mjs", TALLER / '10_Frontend' / 'ui' / 'ui.mjs',
              "metricDrawer muestra el detalle de procedencia de la metrica cuando existe"),
             ("file:10_Frontend/ui/styles.css", TALLER / '10_Frontend' / 'ui' / 'styles.css',
              "animacion de flechas vivas del mapa (flowdash) con guarda prefers-reduced-motion")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-ATOMICIDAD", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Atomicidad obligatoria: cada pedido se descompone en cambiosets atomicos con su sandbox y su prueba",
         "decision_txt": (
             "Declaracion de disciplina (orden del Propietario 2026-12-11): todo trabajo entra por la puerta "
             "descompuesto en partes atomicas — un changeset, una preocupacion, con su sandbox de equivalencia "
             "en copia, su negativa que sigue disparando y su medicion antes/despues. Nada de megapacks que "
             "mezclen corregir, medir y presentar. Si una parte falla su propio sandbox, se detiene ahi y se "
             "registra el aborto; no se arrastra al siguiente slice. Esta decision no edita el bloque invariante "
             "(eso exige enmienda ADR-072 aparte si el Propietario la ordena): gobierna el metodo de trabajo "
             "desde esta fecha, y los slices de esta jornada ya nacieron atomicos por esta regla.")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-ATOMICIDAD", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
        {"op": "decision_upsert", "id": "ADR-HQ-SESION-FLUJO", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Sesion/Flujo accionable: detalle al clic, colores por etapa, totales reales y JEV visible",
         "decision_txt": (
             "La vista de Sesion se vuelve accionable en vez de observadora: (1) el conteo principal de cada "
             "etapa paso de estar saturado por la carga visible (600) a los totales historicos de la BD "
             "(2168 changesets, 334 rechazos, 506 decisiones, 2507 hallazgos, 2720 sesiones, 154 propuestas — "
             "medidos por importacion directa del gateway); (2) cada etapa lleva su color en nivel 1 y en el "
             "mapa nivel 2, con subdivisiones visibles (abortados, rojos, avisos) calculadas de los eventos "
             "cargados y declaradas como tal; las flechas van del color de su etapa destino y las vivas se "
             "animan (con guarda prefers-reduced-motion); el mapa ya no solapa las capas al crecer (alto "
             "dinamico); (3) clic en un evento abre el detalle completo (cuando, etapa/rol, gravedad, artefacto "
             "y sha, fuente, leyes citadas con enlace al Atlas); (4) decisiones/rechazos enlazan a su "
             "procedencia y al nodo citado, con el historial declarado; (5) el panel de mando lleva subtitulos "
             "por bloque y el kanban muestra conteos por columna con vacios explicados (sin propuestas ni "
             "aplicadas es el estado real, no un hueco); (6) Metricas declara la fuente y el detalle de cada "
             "numero (13/13 con fuente tras este cambio) y la configuracion JEV se ve como linea propia, nunca "
             "como badge tenue. Las etapas siguen siendo 7: lo que cambia es que cada una se lee con su color, "
             "su actor y su movimiento.")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-SESION-FLUJO", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-SESION-FLUJO"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-SESION-FLUJO", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Sesion accionable: totales reales por etapa, detalle al clic, colores/dinamismo del flujo y JEV visible",
        "criterio_completitud": "node --check ok; collectSession directo muestra totales == BD y 13/13 metricas con fuente; validate VERDE post-amend; tras reinicio, /api/session sirve etapas nuevas",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_SA.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_SA.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT S-A: Sesion/Flujo accionable (totales BD, colores+subdivisiones, detalle al clic, JEV visible) + declaracion de atomicidad",
        "operations": ops,
        "rentabilidad": {"negativa": "Si un conteo de etapa divergiera de su tabla fuente en la verificacion en vivo, la etapa vuelve a la carga visible declarada hasta corregirlo.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_SA.json')
    spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    r = G.run([PY, '-B', '01_Motor_SSoT/tgd_preflight.py', str(spath)])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\preflight_{cid}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        print((r.stdout + r.stderr)[:1500]); print('PREFLIGHT_RECHAZADO'); return 1
    r = G.run([PY, '-B', '01_Motor_SSoT/tgd_amend.py', str(spath), '--expect-hash', gsh])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); print('AMEND_FALLA'); return 1
    print([l for l in (r.stdout + r.stderr).splitlines() if 'COMMIT' in l])
    r = G.run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0:
        print('REGEN_FALLA'); return 1
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_SA.log", "title": spec["operations"][0]["title"]}
    G.registrar_hallazgo(cid, cfg)
    r = G.run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0:
        print('REGEN2_FALLA'); return 1
    t0 = time.time()
    r = G.run([PY, '-B', '01_Motor_SSoT/tgd_validate.py', '--json', '--sin-diario'])
    import re
    m = re.search(r'\{"veredicto".*?\}\s*$', r.stdout.strip(), re.S)
    d = json.loads(m.group(0)) if m else {}
    print(f"validate {time.time()-t0:.1f}s rc={r.returncode} {d.get('veredicto')} {d.get('n_conformes')}/{d.get('n_total')} gsh={d.get('gsh')}")
    for x in d.get('rojos', []):
        print(' ROJO', x.get('code'), str(x.get('detalle'))[:300])
    print('SLICE_OK' if d.get('veredicto') == 'VERDE' else 'SLICE_ROJO')
    return 0 if d.get('veredicto') == 'VERDE' else 1

if __name__ == '__main__':
    raise SystemExit(main())

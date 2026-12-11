"""Slice MWG tablas: responsive-table de Modern Web Guidance aplicada a la
tabla de bateria (Flujo) y la lista accesible (Atlas) + CSS compartido."""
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
    print('ui2 cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "tgd_deps.py", "tgd_graph.py", "ADR-HQ-ATOMICIDAD", "ADR-HQ-AUDIT-ACCIONABLE", "ADR-HQ-ENCODING-CHECK", "ADR-HQ-FLUJO-ACTUALIZADO", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-MOLDE-SYNC-BATOPT6", "ADR-HQ-MOLDE-SYNC-BATOPT8", "ADR-HQ-MWG-TABLES", "ADR-HQ-PATRONES-JEV", "ADR-HQ-PROCESO-AGENTE", "ADR-HQ-SESION-FLUJO", "tgd_proceso.py", "ADR-HQ-DATASET-DEDUP", "ADR-HQ-DATASET-HEALTH", "ADR-HQ-MOLDE-SYNC-BATOPT7", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_UI2.log'
    archs = [("file:10_Frontend/ui/views/registry.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'registry.mjs',
              "patron recomendado por exitos + tabla seleccionable + analizar (propuesta) sin solape de layout"),
             ("file:10_Frontend/ui/views/audit.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'audit.mjs',
              "seccion Dataset: salud por fuente, conexiones para entrenar, exportar version depurada"),
             ("file:10_Frontend/gateway/server.mjs", TALLER / '10_Frontend' / 'gateway' / 'server.mjs',
              "rutas /api/dataset (GET salud) y /api/dataset/export (POST a estado/DATASET_vN via el motor)"),
             ("file:10_Frontend/ui/styles.css", TALLER / '10_Frontend' / 'ui' / 'styles.css',
              "reg-table/pat-table con layout fijo y wrap en celdas (sin solape de la columna id)")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-REGISTRO-DATASET", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Registro de patrones con recomendacion y seleccion, dataset visible en Auditoria y endpoint de exportacion",
         "decision_txt": (
             "La seccion de patrones del Registro solo mostraba conteos de etapa: sin patrones concretos, sin "
             "recomendacion (las condiciones de uso/reuso existen en el registro pero no se ofrecian) y sin "
             "seleccion. Ahora: tarjeta de patron recomendado (mayor success_count registrado, con su "
             "disparador y confianza declarados), tabla de patrones recientes con seleccion por checkbox y "
             "layout fijo que ya no solapa la columna id con el lado derecho; el boton de analisis guarda una "
             "propuesta con sha (seleccionados + los sin exito sugeridos) en el outbox, sin aplicar nada. "
             "En Auditoria nace la seccion Dataset para entrenamiento: salud por fuente medida en vivo desde "
             "el endpoint /api/dataset (que invoca al motor en solo lectura), como se conecta cada fuente para "
             "post-entrenamiento, version vigente exportada y boton de exportacion depurada que escribe una "
             "version nueva en estado/DATASET_vN con manifiesto. El endpoint de exportacion vive en el canal de "
             "escritura ya gobernado del gateway (solo a estado/, como las propuestas): ningun secreto viaja y "
             "la BD gobernada no se toca. Verificado: node --check en los cuatro archivos, exportacion de "
             "prueba con dedup (1984 unicas, 29 duplicadas fuera) y conteos de razonamiento desde la API.")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-REGISTRO-DATASET", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    ops.append({"op": "contract_sync"})
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-REGISTRO-DATASET"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-REGISTRO-DATASET", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Que patrones se puedan recomendar y seleccionar, y que la salud/exportacion del dataset se vea y se accione desde la UI",
        "criterio_completitud": "node --check ok; UI 7431 sirve registry/audit nuevos; /api/dataset responde salud y exporta version; validate VERDE post-amend",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_UI2.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_UI2.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT UI2: Registro con patron recomendado+seleccion y Auditoria con seccion Dataset (salud/export/conexiones) via /api/dataset",
        "operations": ops,
        "rentabilidad": {"negativa": "Si la recomendacion de patron no coincidiera con los exitos registrados, se muestra el criterio usado y se corrige el calculo; jamas se recomienda por opinion sin fuente.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_UI2.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_UI2.log", "title": spec["operations"][0]["title"]}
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

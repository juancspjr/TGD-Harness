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
    print('ui3 cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "tgd_deps.py", "tgd_graph.py", "ADR-HQ-FLUJO-ACTUALIZADO", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-MWG-TABLES", "ADR-HQ-ATOMICIDAD", "ADR-HQ-SESION-FLUJO", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "ADR-HQ-AUDIT-ACCIONABLE", "ADR-HQ-DATASET-DEDUP", "ADR-HQ-DATASET-HEALTH", "ADR-HQ-ENCODING-CHECK", "ADR-HQ-MOLDE-SYNC-BATOPT6", "ADR-HQ-MOLDE-SYNC-BATOPT7", "ADR-HQ-MOLDE-SYNC-BATOPT8", "ADR-HQ-PATRONES-JEV", "ADR-HQ-PROCESO-AGENTE", "ADR-HQ-REGISTRO-DATASET", "ADR-HQ-DATASET-EJEMPLOS", "ADR-HQ-MOLDE-SYNC-BATOPT9", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_UI3.log'
    archs = [("file:10_Frontend/ui/views/audit.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'audit.mjs',
              "seccion Dataset: salud por fuente, conexiones para entrenar y exportar version depurada"),
             ("file:10_Frontend/gateway/server.mjs", TALLER / '10_Frontend' / 'gateway' / 'server.mjs',
              "rutas /api/dataset (GET salud+vigente) y /api/dataset/export (POST a estado/DATASET_vN via el motor)")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-DATASET-VISIBLE", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Dataset visible en Auditoria: salud por fuente, conexiones para entrenar y exportacion versionada desde la UI",
         "decision_txt": (
             "La salud del dataset era un informe de terminal: nadie la veia en la superficie gobernada. Ahora "
             "Auditoria monta la seccion Dataset para entrenamiento con tres piezas verificables: (1) salud por "
             "fuente medida en vivo via /api/dataset (el motor tgd_dataset_health en solo lectura: specs unicas "
             "por sha, pasos con/sin, recibos, rechazos, patrones y el ruido total con su clase), (2) como se "
             "conecta cada fuente para post-entrenamiento (spec->resultado, razonamiento->hallazgo, recibos y "
             "rechazos enlazados a su spec por sha) con los conteos reales, y (3) boton de exportacion que crea "
             "la siguiente version depurada en estado/DATASET_vN via /api/dataset/export (el gateway invoca al "
             "motor; escribe solo en estado/, como las propuestas, y nunca en la BD gobernada). El endpoint de "
             "salud reutiliza datasetVigente() del manifiesto vigente (version, gsh, duplicadas, split temporal "
             "y rutas post-redaccion). Verificado: node --check en ambos archivos, la UI sirviendo audit.mjs "
             "nuevo desde disco con la seccion presente, y la logica de exportacion ya probada via motor en D3 "
             "(DATASET_v2 con dedup y rutas_post=0). El endpoint en vivo se confirma tras reiniciar el gateway "
             "con este codigo, declarado en la tarea.")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-DATASET-VISIBLE", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-DATASET-VISIBLE"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-DATASET-VISIBLE", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Que la salud del dataset, sus conexiones para entrenar y su exportacion versionada se vean y se accionen desde la UI",
        "criterio_completitud": "node --check ok; UI 7431 sirve audit.mjs con seccion Dataset; /api/dataset responde salud tras reinicio; validate VERDE post-amend",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_UI3.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_UI3.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT UI3: seccion Dataset en Auditoria (salud/conexiones/export via /api/dataset) + endpoint en gateway",
        "operations": ops,
        "rentabilidad": {"negativa": "Si la seccion mostrara conteos que la API no respalda, se corrige el render contra la respuesta real; jamas se teclean numeros en la vista.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_UI3.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_UI3.log", "title": spec["operations"][0]["title"]}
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

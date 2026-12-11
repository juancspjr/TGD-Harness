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
    print('mwg cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "tgd_deps.py", "tgd_graph.py", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_MWG.log'
    archs = [("file:10_Frontend/ui/views/flow.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'flow.mjs',
              "tabla bateria: caption + region tabindex + scope=col (guia responsive-table MWG)"),
             ("file:10_Frontend/ui/views/atlas.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'atlas.mjs',
              "lista accesible: caption + region tabindex + scope=col en tabla envuelta"),
             ("file:10_Frontend/ui/styles.css", TALLER / '10_Frontend' / 'ui' / 'styles.css',
              "table-wrap container-type + thead sticky + caption (guia responsive-table MWG)")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-MWG-TABLES", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Tablas del frontend segun Modern Web Guidance (responsive-table): caption, region, scope y sticky",
         "decision_txt": (
             "La guia responsive-table de Modern Web Guidance (skill oficial de Chrome para agentes web, "
             "v1.0) exige fundacion semantica (table/thead/th con scope), contenedor region con tabindex y "
             "nombre accesible, caption, headers sticky y adaptacion por contenedor. Medido antes del cambio: "
             "la tabla de bateria de Flujo tenia thead pero sin caption, sin region tabindex y sin sticky; la "
             "lista accesible del Atlas tampoco tenia scope. Este slice aplica la guia a esas dos tablas y al "
             "CSS compartido (.table-wrap con container-type inline-size, thead sticky, caption con estilo), "
             "verificado con node --check, servidor sirviendo los archivos nuevos byte a byte y contraste "
             "antes/despues de las marcas de la guia. La guia se adopta como criterio de los slices frontend "
             "futuros (buscarla primero, como manda su skill), sin migrar el frontend vanilla actual a ningun "
             "framework: React/Astro/Svelte/Solid/Vue quedan evaluados para perfiles de hijo (ver "
             "FRONTEND_STACK_EVAL.md), no impuestos al taller.")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-MWG-TABLES", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-MWG-TABLES"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-MWG-TABLES", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Tablas de bateria y de nodos accesibles segun la guia responsive-table de Modern Web Guidance",
        "criterio_completitud": "node --check ok; servidor 7431 sirve los 3 archivos nuevos; contraste caption/scope/region/sticky presente; validate VERDE post-amend",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_MWG.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_MWG.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT MWG: tablas Flujo/Atlas segun guia responsive-table (caption, region tabindex, scope, sticky, container)",
        "operations": ops,
        "rentabilidad": {"negativa": "Si una tabla quedara menos legible con teclado/lector que antes, se revierte el atributo concreto con la evidencia de contraste.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_MWG.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_MWG.log", "title": spec["operations"][0]["title"]}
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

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
    print('honest cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MWG-TABLES", "tgd_deps.py", "tgd_graph.py", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_HONEST.log'
    archs = [("file:10_Frontend/gateway/catalog.mjs", TALLER / '10_Frontend' / 'gateway' / 'catalog.mjs',
              "CAP-02 derivado del conteo + artifact MAPA_AB vigente con sha real (criteria/debts igual)"),
             ("file:10_Frontend/ui/views/session.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'session.mjs',
              "sin check fabricado en cliente al abrir una metrica (drawer SIN CHECK honesto)"),
             ("file:10_Frontend/ui/views/audit.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'audit.mjs',
              "paginacion de propuestas (80/pagina con controles y total; antes slice(0,80) ocultaba 74)")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-HONESTIDAD-CHECKS", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Sin checks fabricados: CAP-02 derivado con artefacto real, Sesion sin check inventado y propuestas paginadas",
         "decision_txt": (
             "Tres fabricaciones de apariencia de check retiradas, medidas en el codigo vivo: "
             "(1) Sesion: al abrir una metrica el cliente fabricaba un objeto check con el id de la metrica "
             "como codigo y sha256 null; ahora abre el drawer sin check inventado (el propio drawer muestra "
             "SIN CHECK cuando no hay artefacto). (2) Catalogo CAP-02: el estado era green fijo con artifact "
             "null aunque el conteo era 22/23; ahora el estado se deriva del conteo (gap si no es N/N) y el "
             "artefacto es el MAPA_AB vigente con su sha real (mismo arreglo en criteria y debts, que citaban "
             "un MAPA_AB_1897 hardcoded). (3) La tabla de propuestas cortaba en 80 filas sin aviso dejando 74 "
             "invisibles de 154; ahora pagina de 80 en 80 con controles y total visible. Verificado por "
             "importacion directa del catalogo (capabilities 22/23 en gap con artifact MAPA_AB_2164 y sha real) "
             "y node --check en los tres archivos; el gateway en vivo tomara la logica nueva al reiniciarse "
             "(declarado, no se reinicia sin orden).")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-HONESTIDAD-CHECKS", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-HONESTIDAD-CHECKS"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-HONESTIDAD-CHECKS", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Ningun numero con apariencia de check sin artefacto; censo de propuestas visible completo paginado",
        "criterio_completitud": "node --check ok; catalogo importado muestra CAP-02 gap 22/23 con artifact+sha reales; validate VERDE post-amend (gateway en vivo tras reinicio del Propietario)",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_HONEST.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_HONEST.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT honestidad: sin checks fabricados (CAP-02 derivado, Sesion sin check inventado) + paginacion de propuestas 154",
        "operations": ops,
        "rentabilidad": {"negativa": "Si una metrica legitima con artefacto propio perdiera su check al quitar la fabricacion, se le ata su artefacto real en el gateway en vez del inventado en cliente.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_HONEST.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_HONEST.log", "title": spec["operations"][0]["title"]}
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

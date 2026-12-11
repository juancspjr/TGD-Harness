"""Slice Rust R1: tgd_go_extract.py (nuevo) + CAP:EXTRACTOR_GO_STDLIB en
probacion + caso P39. contract_sync ancla el contrato del modulo nuevo."""
import json, hashlib, subprocess, sys, time
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
TALLER = TGD / 'taller'
PY = r'C:\Python315\python.exe'
sys.path.insert(0, r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
import govern_slice as G

def main():
    gsh, mx = G.live(); cid = mx + 1
    print('go1 cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "tgd_deps.py", "tgd_graph.py", "tgd_battery_f11d.py", "PDR-003", "PDR-009", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_GO1.log'
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_GO1.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT Go G1: extractor tgd_go_extract (canary CAP:EXTRACTOR_GO_STDLIB) + caso P40; denominador 101->102",
        "operations": [
            {"op": "decision_upsert", "id": "ADR-HQ-GO-EXTRACTOR", "estado": "accepted",
             "domain": "arquitectura", "fecha": "2026-12-11",
             "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
             "title": "Extractor Go stdlib en canary: items/imports/hash de superficie para dominios no-Python",
             "decision_txt": (
                 "Nuevo modulo tgd_go_extract.py (stdlib puro, sin dependencias del motor): extrae items "
                 "fn/struct/enum/trait/type/union/const/static/impl/macro_rules/mod con su modulo, aristas use/mod "
                 "de la crate y un hash de superficie por archivo (kind:nombre@modulo) estable ante formato y "
                 "comentarios, analogo al hash AST de Python. Medido antes de gobernar: crate sintetica 13/13 "
                 "items y 4/4 use exactos con cargo check rc=0; archivo real itoa-1.0.19/src/lib.rs 15/15 "
                 "nombres coincidentes con regex independiente; el hash no se mueve con comentarios y si al "
                 "renombrar superficie. Limitaciones declaradas: macros opacos, ambas ramas cfg (sobre-aproxima, "
                 "lado seguro), sin expansion de proc-macros, v1 sin hash de cuerpo. La capacidad C13 ya "
                 "declaraba el hueco (0 TS/Rust; extractores en probacion): esta es la pieza de codigo que "
                 "faltaba, en canary y sin activacion de ancla .rs todavia (el anclaje por perfil de dominio "
                 "es el slice siguiente). Caso de bateria P39 permanente (denominador 100->101, re-claveo de "
                 "la cache de seleccion en tgd_testsel conforme a la regla S3).")},
            {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-GO-EXTRACTOR", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
            {"op": "capability_declare", "capabilities": [{
                "archivo": "tgd_go_extract.py", "name": "CAP:EXTRACTOR_GO_STDLIB",
                "descripcion": "Extractor estructural Go stdlib canary: items/imports + hash de superficie por archivo (sintetico 9/9, fixtures reales 16/17 vs grep); sin activacion de ancla de dominio aun.",
                "autoriza": "ADR-HQ-GO-EXTRACTOR"}]},
            {"op": "contract_sync"},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-GO-EXTRACTOR", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Gobernar el extractor Rust en canary con caso de bateria P40 permanente",
                "criterio_completitud": "P39 conforme en vivo (items exactos + hash estable/cambiante); contrato del modulo anclado; validate VERDE post-amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_GO1.log", "estado": "completada", "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": "Si el extractor dejara de ver la superficie de una crate real al activar el ancla, la capacidad vuelve a probacion con la evidencia del fallo; el canary no se presenta como cobertura.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_GO1.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_GO1.log", "title": spec["operations"][0]["title"]}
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

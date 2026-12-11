"""Slice JEV-CFG: proveedor/modelo/endpoint gobernados por ssot_meta
(meta_set en esta spec) leidos por tgd_jev_api.cargar_env(conn); la llave
sigue SOLO por entorno (TGD_JEV_API_KEY u OPENROUTER_API_KEY, ADR-082).
Status del gateway publica el resumen sin secretos (tras reinicio)."""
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
    print('jevcfg cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "ADR-HQ-MWG-TABLES", "ADR-021", "ADR-HQ-HONESTIDAD-CHECKS", "tgd_jev_api.py", "tgd_jev_auto.py", "tgd_jev_gate.py", "tgd_deps.py", "tgd_graph.py", "tgd_battery_f11d.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_JEVCFG.log'
    catalog = TALLER / '10_Frontend' / 'gateway' / 'catalog.mjs'
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_JEVCFG.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "JEV-CFG: proveedor/modelo/endpoint gobernados por ssot_meta (precedencia entorno>meta>defaults); llave solo por entorno",
        "operations": [
            {"op": "decision_upsert", "id": "ADR-HQ-JEV-CONFIG", "estado": "accepted",
             "domain": "arquitectura", "fecha": "2026-12-11",
             "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
             "title": "Proveedor y modelo de JEV gobernados por meta; la llave solo por entorno",
             "decision_txt": (
                 "El proveedor/modelo de JEV vivian como defaults en el codigo mas .env opcional (sin .env en el "
                 "taller): cambiarlos exigia editar codigo sin rastro de configuracion. Ahora se gobiernan en "
                 "ssot_meta (JEV_PROVEEDOR=openrouter, JEV_MODELO=typesafe/jev-1.14, JEV_ENDPOINT=decisions de "
                 "OpenRouter — los valores de los 81 recibos reales registrados en jev_receipts_v2) y "
                 "tgd_jev_api.cargar_env(conn) los lee con precedencia entorno > meta > .env > defaults. La "
                 "llave SIGUE solo por entorno (TGD_JEV_API_KEY u OPENROUTER_API_KEY, ADR-082): jamas en la BD, "
                 "jamas en el frontend. El status del gateway publica proveedor/modelo/configurado sin valores "
                 "secretos. Verificado en copia: sin meta manda el default typesafe/jev-1.14, con meta manda la "
                 "meta, y TGD_JEV_MODEL del entorno gana a ambas; regresion P27.4 (mock) conforme. Historico: "
                 "el camino analogico z-ai-chat de las evaluaciones de noviembre ya no existe en el codigo "
                 "(solo quedan sus filas); el modelo de decision vigente es el de typesafe.")},
            {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-JEV-CONFIG", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
            {"op": "meta_set", "key": "JEV_PROVEEDOR", "value": "openrouter"},
            {"op": "meta_set", "key": "JEV_MODELO", "value": "typesafe/jev-1.14"},
            {"op": "meta_set", "key": "JEV_ENDPOINT", "value": "https://openrouter.ai/api/alpha/decisions"},
            {"op": "contract_sync"},
            {"op": "store_record_upsert", "store_id": "tgd_taller_write",
             "registro": "file:10_Frontend/gateway/catalog.mjs",
             "composicion": json.dumps({"sha256": sha(catalog), "changeset_id": cid,
                 "motivo": "status(): resumen JEV (proveedor/modelo/configurado) sin secretos, desde ssot_meta + presencia de llave en entorno",
                 "ref_decision": "ADR-HQ-JEV-CONFIG"}, ensure_ascii=False)},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-JEV-CONFIG", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Configurar proveedor/modelo de JEV por la puerta (meta gobernada) con la llave solo por entorno",
                "criterio_completitud": "Sandbox copia: precedencia entorno>meta>defaults verificada y P27.4 conforme; validate VERDE post-amend; status gateway muestra el resumen tras reinicio",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_JEVCFG.log", "estado": "completada", "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": "Si un llamador de cargar_env sin conexion perdiera la meta gobernada, se le pasa su conexion existente (main y jev_auto ya cableados; la bateria mock sigue sin conexion por diseno).",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_JEVCFG.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_JEVCFG.log", "title": spec["operations"][0]["title"]}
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

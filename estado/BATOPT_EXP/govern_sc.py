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
    print('sc cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "tgd_deps.py", "tgd_graph.py", "ADR-HQ-FLUJO-ACTUALIZADO", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-MWG-TABLES", "ADR-HQ-ATOMICIDAD", "ADR-HQ-SESION-FLUJO", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "ADR-HQ-AUDIT-ACCIONABLE", "ADR-HQ-MOLDE-SYNC-BATOPT6", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_SC.log'
    archs = [("file:10_Frontend/gateway/catalog.mjs", TALLER / '10_Frontend' / 'gateway' / 'catalog.mjs',
              "metrica Patrones: conteo de formas del vault + estado desde el artefacto validate + sha del vault"),
             ("file:10_Frontend/ui/views/harness.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'harness.mjs',
              "seccion Modelo de decision (JEV): estado gobernado visible + selectores variable/proveedor/modelo que guardan propuesta (sin llave)")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-PATRONES-JEV", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Patrones visibles en Auditoria y configuracion JEV visible/accionable en Harness (sin secretos)",
         "decision_txt": (
             "Dos huecos de visibilidad cerrados con el mismo principio (lo que se afirma se ve, con artefacto): "
             "(1) Patrones: las formas F16 se vigilaban en cada validate pero no tenian elemento propio en pantalla; "
             "el catalogo ahora publica la metrica Patrones con el conteo de formas del vault (30), estado derivado "
             "del artefacto validate vigente (rojo solo si PATTERN rojea) y el sha real de TGD_Pattern_Vault.json. "
             "(2) Configuracion JEV en la vista Harness: seccion Modelo de decision que muestra lo gobernado "
             "(proveedor/modelo/endpoint/configurado desde /api/status, sin secretos) y permite preparar el cambio "
             "con selectores de variable de entorno (solo el NOMBRE, jamas el valor), proveedor y modelo "
             "(seleccion o texto libre, con sugerencias de los registros reales), guardando una PROPUESTA con sha "
             "en el outbox ? aplicar sigue exigiendo meta_set por la puerta (#2166). Verificado: node --check en "
             "ambos archivos, metrica Patrones por importacion directa del catalogo (30 formas, green, sha del "
             "vault) y la UI sirviendo el harness nuevo desde disco; el catalogo en vivo se actualiza al reiniciar "
             "el gateway (declarado en la tarea).")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-PATRONES-JEV", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-PATRONES-JEV"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-PATRONES-JEV", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Que patrones y la configuracion JEV se vean y se puedan preparar desde la UI, sin secretos y sin atajos",
        "criterio_completitud": "node --check ok; catalogo directo muestra Patrones con vault+sha; UI 7431 sirve harness nuevo con seccion JEV; validate VERDE post-amend",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_SC.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_SC.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT S-C: metrica Patrones visible en Auditoria (vault+sha) + seccion JEV en Harness (variable/proveedor/modelo sin secretos, guardado como propuesta)",
        "operations": ops,
        "rentabilidad": {"negativa": "Si la metrica Patrones no coincidiera con el conteo del vault o el estado con el artefacto validate, se corrige la derivacion en el acto; jamas se infla el conteo a mano.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_SC.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_SC.log", "title": spec["operations"][0]["title"]}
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

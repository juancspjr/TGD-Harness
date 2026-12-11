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
    print('flujo cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "tgd_deps.py", "tgd_graph.py", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-MWG-TABLES", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_FLUJO.log'
    archs = [("file:10_Frontend/gateway/session.mjs", TALLER / '10_Frontend' / 'gateway' / 'session.mjs',
              "FLOW_STAGES alineadas: tgd_deps pre-spec, JEV en decision, copia verificada, bateria telemetrica"),
             ("file:10_Frontend/ui/views/session.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'session.mjs',
              "chip JEV sin secretos en Metricas (proveedor/modelo/configurado desde /api/status)")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-FLUJO-ACTUALIZADO", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Etapas del flujo alineadas con la arquitectura vigente (tgd_deps, JEV, bateria telemetrica) + chip JEV en Sesion",
         "decision_txt": (
             "Las etapas del Flujo (nivel 1) y su proyeccion en Sesion describian el ciclo anterior a BATOPT: "
             "sin el paso de dependencias previo a la spec, sin JEV en la decision y con un check generico sin "
             "telemetria. Ahora los textos simples de etapa nombran el mecanismo real: preflight llega tras "
             "tgd_deps (la consulta obligatoria de la tarjeta), la decision se toma con JEV si esta configurado, "
             "el changeset se aplica sobre copia verificada y el check es la bateria con copias/subprocesos "
             "medidos. Ademas, la tarjeta de Metricas de Sesion muestra el estado JEV sin secretos "
             "(proveedor/modelo/configurado desde /api/status): el agente y la persona ven la misma "
             "configuracion gobernada (#2166) sin que ninguna llave viaje a la UI. Verificado: node --check "
             "en ambos archivos, la UI sirve el session.mjs nuevo desde disco y las etapas nuevas se sirven "
             "tras reiniciar el gateway (declarado).")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-FLUJO-ACTUALIZADO", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-FLUJO-ACTUALIZADO"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-FLUJO-ACTUALIZADO", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Que el Flujo de proceso (etapas y mapa) describa la arquitectura que hoy gobierna cada cambio",
        "criterio_completitud": "node --check ok; UI 7431 sirve session.mjs nuevo; validate VERDE post-amend; etapas nuevas visibles en /api/session tras reinicio",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_FLUJO.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_FLUJO.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT flujo: etapas nivel1/2 alineadas a la arquitectura vigente (tgd_deps/JEV/bateria telemetrica) + chip JEV en Sesion",
        "operations": ops,
        "rentabilidad": {"negativa": "Si una etapa describiera un mecanismo que el motor ya no ejecuta, su texto vuelve atras en el acto con la misma evidencia comparada.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_FLUJO.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_FLUJO.log", "title": spec["operations"][0]["title"]}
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

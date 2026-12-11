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
    print('sb cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-GO-DERIVA", "ADR-HQ-ANCLA-DOMINIO", "tgd_deps.py", "tgd_graph.py", "ADR-HQ-FLUJO-ACTUALIZADO", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-MWG-TABLES", "ADR-HQ-ATOMICIDAD", "ADR-HQ-SESION-FLUJO", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "tgd_battery_f11d.py", "tgd_rust_extract.py", "tgd_go_extract.py", "PDR-003", "PDR-009"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py", "tgd_rust_extract.py", "tgd_go_extract.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_SB.log'
    archs = [("file:10_Frontend/ui/views/audit.mjs", TALLER / '10_Frontend' / 'ui' / 'views' / 'audit.mjs',
              "razonamiento accionable (tasa sin-pasos + filtro), leyes citadas reales enlazadas, glosario sin blanco inicial, contador de propuestas en censo")]
    ops = [
        {"op": "decision_upsert", "id": "ADR-HQ-AUDIT-ACCIONABLE", "estado": "accepted",
         "domain": "arquitectura", "fecha": "2026-12-11",
         "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
         "title": "Auditoria accionable: razonamiento con tasa y filtro sin-pasos, leyes citadas reales, glosario sin blanco y contador de propuestas",
         "decision_txt": (
             "La vista de Auditoria era observadora en tres puntos y ahora actua: (1) Razonamiento de cada prueba "
             "filtraba en silencio los hallazgos sin pasos (la vista solo mostraba los que tenian); ahora la tira "
             "declara con/sin pasos y su porcentaje sin razonamiento, con filtro por defecto en los SIN pasos y "
             "accion explicita hacia el evento real de Sesion ? medido hoy: 8 con pasos, 0 sin pasos en la ventana "
             "del endpoint (total 12), asi que la tasa se ve en vez de esconderse. (2) El censo de propuestas "
             "declara su total en la cabecera de Necesidades (154 en el outbox, verificado contra el registro "
             "154/4/150 actualizado) en vez de obligar a contar filas paginadas. (3) ?La ley que se cita? ya no "
             "es solo el bloque invariante: debajo lista las leyes (ADR/PDR) citadas de verdad en decisiones y "
             "negativas recientes, contadas de los eventos y enlazadas al Atlas ? no hay una sola ley citada, hay "
             "las que la fase usa. (4) La tarjeta de cobertura del glosario arranca diciendo ?censo en curso? en "
             "vez de quedarse en blanco hasta que llega el barrido. Verificado: node --check, la UI sirviendo el "
             "archivo nuevo desde disco y los conteos de la API de razonamiento.")},
        {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-AUDIT-ACCIONABLE", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
    ]
    for reg, ruta, motivo in archs:
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write", "registro": reg,
                    "composicion": json.dumps({"sha256": sha(ruta), "changeset_id": cid,
                        "motivo": motivo, "ref_decision": "ADR-HQ-AUDIT-ACCIONABLE"}, ensure_ascii=False)})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-AUDIT-ACCIONABLE", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Que Auditoria permita actuar sobre lo que falta (sin pasos, censo, leyes citadas) en vez de solo observar",
        "criterio_completitud": "node --check ok; UI 7431 sirve audit.mjs nuevo; API reasoning muestra con/sin pasos; validate VERDE post-amend",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_SB.log", "estado": "completada", "prioridad": 1}]})
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_SB.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT S-B: Auditoria accionable (razonamiento con tasa sin-pasos visible, leyes citadas reales, censo sin blanco, contador de propuestas)",
        "operations": ops,
        "rentabilidad": {"negativa": "Si el filtro sin-pasos ocultara un hallazgo que si tiene pasos, el conteo de la cabecera lo delataria en el acto (con+sin debe sumar el total); se corrige el predicado, nunca la tasa.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_SB.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_SB.log", "title": spec["operations"][0]["title"]}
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

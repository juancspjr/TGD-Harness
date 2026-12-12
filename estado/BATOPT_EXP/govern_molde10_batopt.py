"""Slice molde BATOPT: sincroniza taller/instalador/nucleo con el motor vivo
(#2138-#2146) + frontend vivo. Patron spec_2102 (decision+dependency+task,
sin contract_sync: el nucleo no se contrata, se prueba por genesis fresca)."""
import json, hashlib, subprocess, sys, time
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
TALLER = TGD / 'taller'
PY = r'C:\Python315\python.exe'
sys.path.insert(0, r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
import govern_slice as G

def main():
    gsh, mx = G.live(); cid = mx + 1
    print('molde BATOPT cid', cid, 'gsh', gsh[:12], flush=True)
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2102_molde3.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-ATLAS-DEPS", "ADR-HQ-MOLDE-SYNC-BATOPT", "ADR-HQ-MOLDE-SYNC-BATOPT2", "ADR-HQ-RUST-EXTRACTOR", "ADR-HQ-RUST-TCOMMON", "ADR-HQ-HONESTIDAD-CHECKS", "ADR-HQ-JEV-CONFIG", "ADR-HQ-MOLDE-SYNC-BATOPT4", "ADR-HQ-FLUJO-ACTUALIZADO", "ADR-HQ-ATOMICIDAD", "ADR-HQ-SESION-FLUJO", "ADR-HQ-AUDIT-ACCIONABLE", "ADR-HQ-MOLDE-SYNC-BATOPT5", "ADR-HQ-PATRONES-JEV", "ADR-HQ-MOLDE-SYNC-BATOPT6", "ADR-HQ-ENCODING-CHECK", "ADR-HQ-PROCESO-AGENTE", "ADR-HQ-DATASET-HEALTH", "ADR-HQ-MOLDE-SYNC-BATOPT7", "ADR-HQ-REGISTRO-DATASET", "ADR-HQ-DATASET-DEDUP", "ADR-HQ-MOLDE-SYNC-BATOPT8", "ADR-HQ-DATASET-VISIBLE", "ADR-HQ-DATASET-EJEMPLOS", "ADR-HQ-DATASET-DEDUP", "ADR-HQ-MOLDE-SYNC-BATOPT9", "tgd_battery_f11d.py", "ADR-HQ-ANCLA-DOMINIO", "ADR-HQ-GO-DERIVA", "ADR-HQ-GO-EXTRACTOR", "ADR-HQ-MOLDE-SYNC-BATOPT3", "ADR-HQ-MWG-TABLES", "ADR-HQ-FLOW-BASELINE", "ADR-HQ-FLOW-CLARO", "ADR-HQ-FLOW-UX", "ADR-HQ-MOLDE-SYNC-V62"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_MOLDE_BATOPT10.log'
    spec = {
        "battery_proof": {"bateria": "hijo-72/72", "gsh": gsh, "log": "BATERIA_V62_MOLDE_BATOPT10.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging",
        "operations": [
            {"op": "decision_upsert", "id": "ADR-HQ-MOLDE-SYNC-BATOPT10", "estado": "accepted",
             "domain": "arquitectura", "fecha": "2026-12-11",
             "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
             "title": "Molde re-sincronizado tras registro/dataset visible (hijo fresco 72/72, sin encender hijos)",
             "decision_txt": (
                 "El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) "
                 "(incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, "
                 "#2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches "
                 "de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging "
                 "temporal (estado/MOLDE_BATOPT11_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, "
                 "refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por "
                 "perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor "
                 "actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos "
                 "existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).")},
            {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-MOLDE-SYNC-BATOPT10", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-MOLDE-SYNC-BATOPT10", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Sincronizar el nucleo del instalador con el motor BATOPT y probar genesis fresca 72/72",
                "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + microtest 9/9 + hijo 72/72 VERDE + taller validate VERDE tras amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE10_BATOPT.log", "estado": "completada", "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": "Si una instalacion fresca desde el nucleo real no da 72/72 tras este amend, el nucleo vuelve al estado anterior con la misma evidencia comparada.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_MOLDEBAT.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE10_BATOPT.log", "title": spec["operations"][0]["title"]}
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

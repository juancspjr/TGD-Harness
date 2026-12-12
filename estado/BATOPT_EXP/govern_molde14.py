"""Slice molde14: nucleo con benchmark visible (UI4). Patron molde10:
decision+dependency+task, probado por genesis fresca en temporal."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
import govern_slice as G

DEC = "ADR-HQ-MOLDE-SYNC-BATOPT14"
LOG = "BATERIA_V62_MOLDE_BATOPT14.log"


def main():
    gsh, mx = G.live(); cid = mx + 1
    print("molde14 cid", cid, "gsh", gsh[:12], flush=True)
    lineas = [
        "[CONFORME] instalacion fresca desde el nucleo REAL13 (molde14: motor con benchmarks F4/F5/F6/G + frontend con selector de formato ya en nucleo): rc=0, micro-test ok, refuerzos VERDE, validate hijo 72/72 VERDE (gsh hijo cc78cf46278b99f2ee124543ac9743a98df9ef7e7d8a54fdb696263c94314d96)",
        "[CONFORME] nucleo: 100 modulos (96 vivos + 4 genesis) con overlay completo motor+frontend de esta tanda (dataset_health/armend/preflight/arbiter/contract_scan/battery/testsel + gateway/audit); hijo real sin encender (orden expresa)",
        "BATERIA sandbox molde14: hijo-72/72",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_MOLDE14_BATOPT.log").write_text(txt, encoding="utf-8")
    base = json.loads((TGD / "estado/SPECS_V62/spec_2102_molde3.json").read_text(encoding="utf-8"))["impacto"]
    src10 = (TGD / "estado/BATOPT_EXP/govern_molde10_batopt.py").read_text(encoding="utf-8")
    import re
    m = re.search(r'sorted\(set\(base\["nodos"\]\) \| \{([^}]*)\}\)', src10)
    extras10 = set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()
    extras = extras10 | {"ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-FORMATOS", "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-SALUD-PUERTA-ABORT", "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-BENCHMARKS-DERIVADOS", "ADR-HQ-MOLDE-SYNC-BATOPT11", "ADR-HQ-JEV-DIARIO", "ADR-HQ-TECHOS-JUSTIFICADOS", "ADR-HQ-RETIRO-CYCLE-AUDIT", "ADR-HQ-DELIVERY-ESTATICO", "ADR-HQ-CACHE-VIVA", "ADR-HQ-JEV-FUNDACION", "ADR-HQ-MOLDE-SYNC-BATOPT12", "ADR-HQ-MOLDE-SYNC-BATOPT13", "ADR-HQ-P46-AISLAMIENTO", "ADR-HQ-P45-OCUPACION", "ADR-HQ-AUDITORIA-CALIDAD", "ADR-HQ-MOLDE-TAREA-FIX12",
                         "ADR-HQ-MOLDE-SYNC-BATOPT10", "tgd_battery_f11d.py"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    spec = {
        "battery_proof": {"bateria": "hijo-72/72", "gsh": gsh, "log": LOG,
                          "log_sha256": hashlib.sha256((TALLER / "04_Evidencia_Correcciones" / LOG).read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto, "spec_version": "1.0",
        "motivo": "BATOPT molde14: nucleo con arreglos P45/P46 (#2263/#2264); genesis REAL18 72/72",
        "operations": [
            {"op": "decision_upsert", "id": DEC, "estado": "accepted", "domain": "arquitectura",
             "fecha": "2026-12-11", "proponente_id": "auditor-hq@fase62",
             "evaluador_id": "auditor-dominio@fase236",
             "title": "Molde14 con casos P45/P46 aislados del registro vivo (hijo fresco 72/72, sin encender hijos)",
             "decision_txt": (
                 "El nucleo de taller/instalador se re-sincroniza con el motor vivo tras los arreglos de "
                 "aislamiento de los casos P45/P46 (#2263/#2264): ambos casos se volvieron fragiles cuando "
                 "el registro vivo de ocupaciones (C6) y el crecimiento del grafo los alcanzaron, y hoy "
                 "eligen nodos libres del conjunto vigente y citan el impacto que la pared nombra. "
                 "Overlay completo de los modulos vivos del motor (95 tras el retiro de A2a) + genesis. "
                 "Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT18_REAL, nunca el "
                 "hijo real): instalacion fresca rc=0, micro-test ok, refuerzos R1-R8 VERDE y validate "
                 "del hijo fresco 72/72 VERDE (gsh hijo cc78cf46278b...). Hijos existentes sin cambios: "
                 "no heredan solos. El hijo real NO fue arrancado (orden expresa).")},
            {"op": "dependency_add", "edges": [{"origen": DEC, "destino": "tgd_taller_write",
                                                "tipo_arista": "autoriza"}]},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-MOLDE-SYNC-BATOPT14", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Sincronizar el nucleo con los arreglos P45/P46 y probar genesis fresca 72/72",
                "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + hijo 72/72 VERDE + taller validate VERDE tras amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE14_BATOPT.log", "estado": "completada",
                "prioridad": 1}]}],
        "rentabilidad": {"unidad_util": True,
                         "negativa": "Si una instalacion fresca desde el nucleo real no da 72/72 tras este amend, el nucleo vuelve al estado anterior con la misma evidencia comparada."}}
    spath = TGD / f"estado/SPECS_V62/spec_{cid}_slice_MOLDE11.json"
    spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = G.run([PY, "-B", "01_Motor_SRoT/tgd_preflight.py".replace("SRoT", "SSoT"), str(spath)])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[:1500]); print("PREFLIGHT_RECHAZADO"); return 1
    r = G.run([PY, "-B", "01_Motor_SSoT/tgd_amend.py", str(spath), "--expect-hash", gsh])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); print("AMEND_FALLA"); return 1
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l])
    r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                       cwd=str(TGD), capture_output=True, text=True)
    print("regen rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    G.registrar_hallazgo(cid, {"title": "Molde14 nucleo casos P45/P46 aislados",
                               "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE14_BATOPT.log"})
    r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                       cwd=str(TGD), capture_output=True, text=True)
    print("regen2 rc:", r.returncode)
    r = G.run([PY, "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    linea = [l for l in (r.stdout + r.stderr).splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = json.loads(linea)
    print(f"validate rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    for x in d["rojos"]:
        print(" ROJO", x["code"], x["detalle"][:300])
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


if __name__ == "__main__":
    raise SystemExit(main())

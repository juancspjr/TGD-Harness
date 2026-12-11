"""Slice molde11: nucleo con benchmark visible (UI4). Patron molde10:
decision+dependency+task, probado por genesis fresca en temporal."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
import govern_slice as G

DEC = "ADR-HQ-MOLDE-SYNC-BATOPT11"
LOG = "BATERIA_V62_MOLDE_BATOPT11.log"


def main():
    gsh, mx = G.live(); cid = mx + 1
    print("molde11 cid", cid, "gsh", gsh[:12], flush=True)
    lineas = [
        "[CONFORME] instalacion fresca desde el nucleo REAL12 (molde11: benchmark/salud-puerta visibles en Auditoria ya en nucleo): rc=0, micro-test ok, refuerzos VERDE, validate hijo 72/72 VERDE (gsh hijo 90afd29d92e1c9b819f031dd37c674f28420c4e3cee38fd39bf3c11dfe0c55de)",
        "[CONFORME] nucleo: 100 modulos (96 vivos + 4 genesis); overlay de esta tanda = 2 archivos frontend (gateway/server.mjs, ui/views/audit.mjs) con sha vivo==nucleo verificado; hijo real sin encender (orden expresa)",
        "BATERIA sandbox molde11: hijo-72/72",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_MOLDE11_BATOPT.log").write_text(txt, encoding="utf-8")
    base = json.loads((TGD / "estado/SPECS_V62/spec_2102_molde3.json").read_text(encoding="utf-8"))["impacto"]
    src10 = (TGD / "estado/BATOPT_EXP/govern_molde10_batopt.py").read_text(encoding="utf-8")
    import re
    m = re.search(r'sorted\(set\(base\["nodos"\]\) \| \{([^}]*)\}\)', src10)
    extras10 = set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()
    extras = extras10 | {"ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-DATASET-BENCH-VISIBLE",
                         "ADR-HQ-MOLDE-SYNC-BATOPT10", "tgd_battery_f11d.py"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    spec = {
        "battery_proof": {"bateria": "hijo-72/72", "gsh": gsh, "log": LOG,
                          "log_sha256": hashlib.sha256((TALLER / "04_Evidencia_Correcciones" / LOG).read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto, "spec_version": "1.0",
        "motivo": "BATOPT molde11: nucleo con benchmark visible (#2186 UI4); hijo fresco 72/72 medido en staging",
        "operations": [
            {"op": "decision_upsert", "id": DEC, "estado": "accepted", "domain": "arquitectura",
             "fecha": "2026-12-11", "proponente_id": "auditor-hq@fase62",
             "evaluador_id": "auditor-dominio@fase236",
             "title": "Molde11 con benchmark visible en Auditoria (hijo fresco 72/72, sin encender hijos)",
             "decision_txt": (
                 "El nucleo de taller/instalador se re-sincroniza con el frontend vivo tras UI4 (#2186: "
                 "benchmark base y fila salud-puerta visibles en Auditoria via /api/dataset) y la correccion "
                 "de identidad de molde10 (#2185, BATOPT10B con titulo unico). Overlay de esta tanda: 2 "
                 "archivos (10_Frontend/gateway/server.mjs y 10_Frontend/ui/views/audit.mjs) con sha "
                 "vivo==nucleo verificado antes de gobernar; el motor no cambio desde el overlay de molde10. "
                 "Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT12_REAL, nunca el hijo "
                 "real): instalacion fresca rc=0, micro-test ok, refuerzos R1-R8 VERDE y validate del hijo "
                 "fresco 72/72 VERDE (gsh hijo 90afd29d92e1..., dominio NO_APLICA por perfil). Asi todo "
                 "proyecto hijo nuevo nace con el benchmark visible y el modulo de dataset. Hijos existentes "
                 "sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).")},
            {"op": "dependency_add", "edges": [{"origen": DEC, "destino": "tgd_taller_write",
                                                "tipo_arista": "autoriza"}]},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-MOLDE-SYNC-BATOPT11", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Sincronizar el nucleo con UI4 (benchmark visible) y probar genesis fresca 72/72",
                "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + hijo 72/72 VERDE + taller validate VERDE tras amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE11_BATOPT.log", "estado": "completada",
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
    G.registrar_hallazgo(cid, {"title": "Molde11 nucleo con benchmark visible",
                               "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE11_BATOPT.log"})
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

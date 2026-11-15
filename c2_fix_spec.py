# -*- coding: utf-8 -*-
"""C2-D2 · traspaso del fix + spec #526 (contract_sync + task ancla + battery_proof)."""
import hashlib, json, os, shutil, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "C2_fix_d2"
E = R / "estado"
GSH = "bfc240d02ff5b4c5fd1ae9ca7d47fce7a4fea438319f426e07ab2f251d289a9a"
rel = "01_Motor_SSoT/tgd_generate_views.py"

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

sh = sha(S / rel)
antes = sha(T / rel)
if not (T / "04_Evidencia_Correcciones" / "BATTERY_C2_FIX_D2.log").is_file():
    raise SystemExit("ABORT: falta el log de la bateria del fix (correrla en sandbox)")
bak = R / "custodia" / "backup_c2_d2"
(bak / rel).parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(T / rel, bak / rel)
shutil.copy2(S / rel, T / rel)
if sha(T / rel) != sh:
    raise SystemExit("ABORT: sha distinto tras el traspaso")
print("TRASPASO OK", rel)
print("  antes  ", antes)
print("  despues", sh)
print("  backup ", bak.relative_to(R))

log = T / "04_Evidencia_Correcciones" / "BATTERY_C2_FIX_D2.log"
print("battery log:", log.stat().st_size, "B | sha", sha(log)[:16],
      "| conformes", log.read_text(encoding="utf-8", errors="ignore").count("[CONFORME]"))

spec = {
    "spec_version": "1.0",
    "expect_hash": GSH,
    "motivo": ("F22-Q-V8.5 r3: C2-D2 — reparacion D2 del cierre canonico: "
               "tgd_generate_views exige columnas explicitas de criteria (v12 agrego 2), "
               "manifest deja de morir por unpacking; contract_sync re-ancla el motor"),
    "operations": [
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-C2-D2", "fase": "F22-Q-V8.5",
            "objetivo": ("C2-D2: cerrar los ROJOs del cierre canonico con causa raiz comun "
                         "(vistas/manifest vs criteria de 7 columnas) y registrar la bateria"),
            "estado": "completada", "prioridad": 1, "changeset_id": 526,
            "criterio_completitud": ("changeset aplicado + views/manifest en 0 + validate x2 "
                                     "sin ROJOs de cierre + 54 previos intactos"),
            "evidencia": "BATTERY_C2_FIX_D2.log (95/95 conformes sobre el fix)"}]},
        {"op": "debt_insert", "debts": [{
            "id": "DEUDA-AUDIT-LOGPATH",
            "hallazgo": ("8 hallazgos historicos (#457..#522) referencian su evidencia por basename "
                         "y tgd_audit --verificar la resuelve contra la raiz del taller: 'log de "
                         "evidencia ausente' aunque el log viva en 04_Evidencia_Correcciones (medido 2026-11-15)"),
            "categoria": "ley_motor",
            "motivo": ("Saneamiento del diario: re-apuntar antes.log al subdirectorio real en una "
                       "pasada unica, o ensenar al verificador a resolver por basename en "
                       "04_Evidencia_Correcciones (preferible: lo segundo, sin reescribir historia). "
                       "Cierre: tgd_audit --verificar VERDE con 0 'log de evidencia ausente'."),
            "fecha": "2026-11-15", "plazo": "proxima pasada de saneamiento del diario",
            "estado": "declarada"},
           {"id": "DEUDA-PROOF-FRESCURA",
            "hallazgo": ("el battery_proof de una spec no declara el estado (GSH) sobre el que corrio: un log "
                         "viejo satisface ADVERSARIAL-VERIFIED. Caso medido: la prueba de #525 citaba un log de "
                         "2026-11-13 16:05 (95/95) copiado con el arbol, anterior al lote; la corrida real del "
                         "estado #525 da 69/95 (0 regresiones vs baseline 69/95)"),
            "categoria": "ley_motor",
            "motivo": ("Cierre: battery_proof {bateria, log, gsh} y el check coteja gsh contra el estado del "
                       "changeset (o la frescura: mtime del log posterior al padre). Mientras: cada lote verifica "
                       "la frescura a mano y el log se preserva junto al paquete."),
            "fecha": "2026-11-15", "plazo": "proximo lote que anada un proof",
            "estado": "declarada"},
           {"id": "DEUDA-PREFLIGHT-DRIFT-ARCHIVO",
            "hallazgo": ("_analisis_de_impacto compara file_sha256 del disco contra contracts.hash_codigo, que "
                         "desde ADR-066 guarda el hash AST: todo contrato aparece 'driftado' y cada spec con "
                         "contract_sync declara los 46 modulos (medido en #526: impacto.nodos = 46 modulos + nodos)"),
            "categoria": "ley_motor",
            "motivo": ("Sobre-declaracion conservadora (no produce falso VERDE: exige bateria de mas), pero vacia de "
                       "contenido el blast-radius de las specs de motor. Cierre: comparar con ast_sha256 igual que el "
                       "check ADVERSARIAL (i) y el manifiesto."),
            "fecha": "2026-11-15", "plazo": "proxima spec de motor",
            "estado": "declarada"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "C2_FIX_D2", "log": "BATTERY_C2_FIX_D2.log"},
}

os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec)
conn.close()
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
os.chdir(R)
(R / "spec_c2_fix.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec_c2_fix.json:", (R / "spec_c2_fix.json").stat().st_size, "B | impacto",
      spec["impacto"]["nodos"], "+", spec["impacto"]["nodos_transitivos"],
      "| no_visibles", spec["impacto"]["no_visibles"])

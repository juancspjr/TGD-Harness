import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
assert MAXID + 1 == 2090, MAXID
BASE_IMPACTO = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2085_slice_F.json').read_text(encoding='utf-8'))['impacto']
LOG = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_FINAL.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
spec = {
    "battery_proof": {"bateria": "97/97", "gsh": GSH, "log": "BATERIA_V62_FINAL.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE_IMPACTO["no_visibles"],
                "nodos": sorted(set(BASE_IMPACTO["nodos"]) | {'ADR-HQ-FRESCO-DB'}),
                "nodos_transitivos": BASE_IMPACTO["nodos_transitivos"]},
    "motivo": "F22-Q-V62 molde: instalador/nucleo refrescado al motor vivo (94 py + frontend) con génesis adaptada y deuda declarada DEUDA-MOLDE-VIVO-72",
    "operations": [
        {"decision_txt": ("El molde del instalador (taller/instalador/nucleo) se refresca al motor vivo gobernado "
                          "(01_Motor_SSoT: 90 módulos vivos + 4 de génesis propios del núcleo; 10_Frontend vivo). "
                          "La génesis (tgd_activar_hijo.py, solo existe en el núcleo) se adapta al motor vivo con "
                          "cuatro neutralizaciones medidas en instalación fresca de staging: revisores "
                          "proponente/evaluador de instalación en la ley V3 y en ops de la semilla; omisión "
                          "declarada de las redefiniciones ADR-101/ADR-103 de remate_final (inmutabilidad viva); "
                          "FK en OFF durante la tx de semilla (la derivación referencia ADR del taller de "
                          "origen no sembrados: 14 de 94 módulos); migraciones v15->v14->v13 tras el changeset "
                          "de fundación con control de génesis explícito y changeset de transición (cadena H02 "
                          "continua). Instalación fresca medida (estado/MOLDE_REF): INSTALAR rc=0, pared "
                          "negativa cazada y positiva aplicada, refuerzos R1-R8 VERDE, micro-test 9/9, "
                          "validate del hijo 61/72. Deuda declarada DEUDA-MOLDE-VIVO-72: el hijo nace con 11 "
                          "rojos — 3 preexistentes con el molde viejo (NEW-02, NEW-03, PREFLIGHT) y 8 propios "
                          "de checks del motor vivo que asumen dominio/artefactos de taller (F09, A01, A03, "
                          "OBS-1, HIJO-VERIFIED, AGENTS-NUCLEO, CAP-01, CAP-05), remediables por la gobernanza "
                          "propia del hijo. Los hijos ya instalados NO cambian (cada uno conserva su motor)."),
         "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
         "fecha": "2026-12-10", "id": "ADR-HQ-MOLDE-VIVO", "op": "decision_upsert",
         "proponente_id": "auditor-hq@fase62",
         "title": "Molde del instalador refrescado al motor vivo con deuda declarada (hijo 61/72 al nacer)"},
        {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-MOLDE-VIVO", "tipo_arista": "autoriza"}], "op": "dependency_add"},
        {"op": "debt_insert", "debts": [{
            "id": "DEUDA-MOLDE-VIVO-72", "dueno": "Propietario", "plazo": "2027-06-30", "estado": "declarada",
            "hallazgo": "Hijo fresco desde molde vivo: validate 61/72 (11 rojos: F09, A01, A03, NEW-02, NEW-03, PREFLIGHT, OBS-1, HIJO-VERIFIED, AGENTS-NUCLEO, CAP-01, CAP-05); instalacion fail-closed verificada (activar, pared, refuerzos R1-R8, microtest 9/9)",
            "categoria": "herencia_hijo",
            "motivo": "Los checks del motor vivo que asumen dominio o artefactos de taller (bindings A01/A03, AGENTS.md firmado, paquete hijo evolutivo, ZIP de entrega OBS-1, mapa de capacidades CAP) nacen rojos en el hijo agnostico sin dominio sembrado; NEW-02/NEW-03/PREFLIGHT ya eran rojos con el molde anterior. Los remedia la gobernanza propia de cada hijo, no el molde.",
            "fecha": "2026-12-10"}]},
        {"op": "task_upsert", "tareas": [{
            "changeset_id": 2090,
            "criterio_completitud": "INSTALAR fresco desde nucleo refrescado rc=0 + refuerzos VERDE + microtest ok + hijo 61/72 medido; taller validate VERDE tras amend",
            "estado": "completada", "evidencia": "estado/MOLDE_REF/install_fresco.log",
            "fase": "F22-Q-V62", "id": "TAREA-HQ-MOLDE-VIVO",
            "objetivo": "Refrescar taller/instalador/nucleo al motor vivo con genesis adaptada y deuda declarada",
            "prioridad": 1}]},
    ],
    "rentabilidad": {"negativa": "Si una instalacion fresca desde el nucleo gobernado no completa la activacion fail-closed, se revierte el molde a la foto anterior y la deuda pasa a proyecto de regeneracion de semilla.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2090_molde.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec molde escrita, GSH', GSH, 'log_sha', LOG_SHA[:12])

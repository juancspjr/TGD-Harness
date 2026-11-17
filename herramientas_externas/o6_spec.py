# -*- coding: utf-8 -*-
"""O6+O7 · spec por la puerta: fixture/telemetria/broker + 14/14 + deudas O7 + cierre O2."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
G = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))["gsh"]
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_O6.log"
assert proof.is_file(), "falta BATTERY_O6.log"
proof_sha = hashlib.sha256(proof.read_bytes()).hexdigest()

seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-089-1"] = [
    "EJECUTADO",
    "O6: 14/14 P26 con expected==fired + negativa de integridad + reporte pared/excepcion; "
    "estado/F11C_3.json + O6_P26.json + O7_HUERFANAS.json"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
print("seed:", len(raw), "B | sha", seed_sha[:16])

adr = (
    "O6: LA CAUSA UNICA DE P26 Y LA PORTABILIDAD (ADR-089). Los 13 P26 que fallaban eran "
    "exactamente los que llaman _sembrar_herramienta; su spec no llevaba impacto. Se computa "
    "EN SUBPROCESO sobre la copia (no se fabrica; sin modulos cacheados, leccion f15 #548) y "
    "TODA spec P26 pasa por _spec_p26, que cita la respuesta de la pared y adjunta el proof de "
    "la copia. El reporte separa code+reject_id (pared) de EXCEPCION (tipo+mensaje). Tres "
    "defectos de portabilidad D5 medidos en Windows: (1) sha256sum no existe -> hashlib; "
    "(2) capability_retire comparaba relpath con backslashes contra contracts POSIX -> "
    "normalizacion a '/'; (3) el snapshot del broker guardaba claves con backslashes -> claves "
    "POSIX. La asercion de fondo de P26.10 no cambia: el sha esperado se toma de los BYTES "
    "reales. Resultado medido: 14/14 P26; bateria 75/95 -> 88/95 (+13). O7: 13 de 281 tareas "
    "apuntan a changesets abortados (467/474/480/482/510/553): el constructor calculaba el nid "
    "antes del aborto. Regla: construir la spec DESPUES del rollback y verificar el ancla contra "
    "el changeset aplicado; se registra deuda CONSTRUCTOR-NID-ABORTO. Se registra "
    "HIJO-MANIFIESTO-VIEJO (08_Hijo sin --publicar hasta regeneracion) y se cierra "
    "O2-PRUEBA-DECISIVA con RUN2/RUN3. O5-paso2-medicion: 22 formas derivadas, 537/537 "
    "examinadas, 16 unidades divergentes concentradas en 3 campos; la atribucion historica "
    "queda NO_VERIFICADA (no se exige 537/537).")
ops = [
    {"op": "decision_upsert", "id": "ADR-089", "domain": "proceso",
     "title": "P26: impacto computado en la copia, reporte pared/excepcion y portabilidad D5",
     "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-089-1", "decision_id": "ADR-089",
        "criterion": ("las 14 preguntas P26 llegan a su asercion con expected==fired, la "
                      "negativa de integridad sigue cazando y el caso legitimo pasa; el "
                      "reporte nombra code+reject_id o tipo+mensaje de excepcion"),
        "severity": "bloqueante",
        "cotejo": "estado/F11C_3.json + O6_P26.json + O7_HUERFANAS.json"}]},
    {"op": "debt_insert", "debts": [
        {"id": "HIJO-MANIFIESTO-VIEJO", "categoria": "evidencia_anclada",
         "hallazgo": "08_Hijo conserva el tgd_manifest.py sin --publicar; una invocacion sin "
                     "args en el hijo todavia publica",
         "motivo": "el hijo se regenera desde el padre; hasta entonces su copia conserva el "
                   "comportamiento viejo; cierre: regenerar y verificar --verificar/no-args",
         "fecha": "2026-11-16", "plazo": "2026-11-18", "estado": "declarada"},
        {"id": "CONSTRUCTOR-NID-ABORTO", "categoria": "cadena_estado",
         "hallazgo": "13 de 281 tareas apuntan a changesets abortados (467/474/480/482/510/553): "
                     "el constructor calcula el nid antes del aborto",
         "motivo": "regla: construir la spec DESPUES del rollback y verificar el ancla contra el "
                   "changeset aplicado; cierre: negativa spec abortada -> 0 tareas nuevas con "
                   "ese id",
         "fecha": "2026-11-16", "plazo": "2026-11-18", "estado": "declarada"}]},
    {"op": "debt_update", "id": "O2-PRUEBA-DECISIVA", "estado": "cerrada",
     "nota": " · cerrada por medicion: RUN2 sha e4db0387… y RUN3 sha 16ae2bc7…, 75/95 con 20 "
             "fallas identicas, manifiesto da246b3b… identico antes/despues y --verificar VERDE"},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "O6: impacto P26 + portabilidad D5 + registros O7",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O6-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_O6.log", "bateria": "O6"})
os.chdir(R)
sp = R / "spec_o6.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof sha", proof_sha[:16])
print("impacto nodos:", len(spec.get("impacto", {}).get("nodos", [])),
      "| no_visibles:", len(spec.get("impacto", {}).get("no_visibles", [])))
print("proof:", spec["battery_proof"])

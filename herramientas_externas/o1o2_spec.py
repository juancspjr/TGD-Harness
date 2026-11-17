# -*- coding: utf-8 -*-
"""O1+O2 · construye la spec por la puerta (ADR-088 + CRIT-088-1/3 + deuda O2 + seed)."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
G = json.loads((E / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))["gsh"]
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
proof = T / "04_Evidencia_Correcciones" / "BATTERY_O1O2.log"
assert proof.is_file(), "falta BATTERY_O1O2.log (corrida de prueba)"
proof_sha = hashlib.sha256(proof.read_bytes()).hexdigest()

seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-088-1"] = [
    "EJECUTADO",
    "O1: --help, sin argumentos y --verificar no escriben (sha256 del manifiesto identico); "
    "--publicar explicito; evidencia estado/O1_CLI_LADOS.json + O1_POSITIVO.json"]
seed["criterios_estado"]["CRIT-088-3"] = [
    "EJECUTADO",
    "O4: checkpoint previo falso -> ESTADO_FALSO nombrando el campo, sin sobrescribir "
    "(--dry-run); generador sha256 y GENERADOR_NO_REGISTRADO; estado/O4_LADOS.json + O4_GENERADOR.json"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
print("seed:", len(raw), "B | sha", seed_sha[:16])

adr = (
    "MANIFIESTO: VERIFICAR NO ESCRIBE; PUBLICAR ES EXPLICITO (ADR-088). (1) tgd_manifest.py no "
    "parseaba argv: cualquier invocacion (--verificar, --help, sin argumentos) publicaba y firmaba; "
    "se midio el 2026-11-16 y se revirtio el manifiesto desde GIT. Ahora argparse exige un modo: "
    "--verificar delega en check_new02 (misma verdad, sin duplicar el juez), abre en solo lectura y "
    "no escribe un byte; --publicar es el unico camino de escritura; sin argumentos imprime el uso y "
    "sale 0; un flag desconocido aborta en argparse (exit 2). Los 17 llamadores legitimos del motor y "
    "del cierre pasan --publicar (battery, f8/f10/f11b/f11d/f16, microtest, evolve, sanitize, "
    "orchestrator, package, cierre_sesion); el hijo 08_Hijo se regenera desde el padre (su copia "
    "actual conserva el comportamiento viejo hasta la proxima activacion: deuda declarada). "
    "(2) SALIDA DE MEDICION FUERA DEL SET ESTABLE: tgd_battery_f16.py escribia p29_f16_bateria.log en "
    "04_Evidencia_Correcciones (set firmado) en CADA corrida; cumplir PRUEBA-FRESCA rompia NEW-02. "
    "Ahora escribe en 04_Evidencia_Correcciones/tgd_logs_v7_5/ (evidencia viva excluida por "
    "EVID_VIVAS) y tgd_memory lee la misma ruta; el archivo historico de la raiz queda congelado como "
    "evidencia estable. Los logs OB_RUN1/OB_RUN2 (copias de medicion) salen del set y viven en "
    "estado/ con su sha256 (el criterio decisivo 'bateria x2 -> NEW-02 VERDE' se ejecuta tras O3). "
    "(3) O4: od_estado lee el checkpoint ANTERIOR antes de escribir, compara tambien veredicto, "
    "n_conformes y rojos (el caso exacto VERDE 61/61 vs ROJO 60/61 no se detectaba), declara el "
    "sha256 del generador y --verificar caza una herramienta editada sin registro "
    "(GENERADOR_NO_REGISTRADO). (4) O5-paso1 medido: extraer_forma deriva formas de op por AST "
    "(store_insert/capability_declare/store_record_upsert); la poblacion real de PATTERN es 196/537 "
    "(341 ops sin forma): el paso 2 queda pendiente de autorizacion.")
ops = [
    {"op": "decision_upsert", "id": "ADR-088", "domain": "proceso",
     "title": "Manifiesto: verificar sin escribir; publicar explicito; medicion fuera del ancla",
     "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
    {"op": "criteria_insert", "criteria": [
        {"code": "CRIT-088-1", "decision_id": "ADR-088",
         "criterion": ("--help, sin argumentos y --verificar no escriben un byte (sha256 identico); "
                       "--verificar con drift da ROJO con su codigo; publicar exige --publicar"),
         "severity": "bloqueante", "cotejo": "estado/O1_CLI_LADOS.json + O1_POSITIVO.json"},
        {"code": "CRIT-088-3", "decision_id": "ADR-088",
         "criterion": ("el checkpoint lee el anterior antes de escribir y compara veredicto, "
                       "n_conformes y rojos; el generador declara sha256 y una edicion sin registro "
                       "da GENERADOR_NO_REGISTRADO"),
         "severity": "bloqueante", "cotejo": "estado/O4_LADOS.json + O4_GENERADOR.json"}]},
    {"op": "debt_insert", "debts": [{
        "id": "O2-PRUEBA-DECISIVA", "categoria": "evidencia_anclada",
        "hallazgo": "O2: clasificacion aplicada; la negativa decisiva (bateria x2 con NEW-02 VERDE) "
                    "solo puede ejecutarse tras O3",
        "motivo": "dependencia logica O2->O3 declarada; se cierra con las corridas 2 y 3",
        "fecha": "2026-11-16", "plazo": "2026-11-17", "estado": "declarada"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "O1/O2: manifiesto verificar/publicar + medicion fuera del set estable",
                     ops, fase="F22-Q-V8.5", id_tarea=f"O1O2-{nid}", contract_sync=True,
                     prueba={"log": "BATTERY_O1O2.log", "bateria": "O1O2"})
os.chdir(R)
sp = R / "spec_o1o2.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid, "| proof sha", proof_sha[:16])
print("impacto nodos:", len(spec.get("impacto", {}).get("nodos", [])),
      "| no_visibles:", len(spec.get("impacto", {}).get("no_visibles", [])))
print("proof:", spec["battery_proof"])

# -*- coding: utf-8 -*-
"""PASO 2 (R1) · changeset 1/5: registrar las 3 deudas de clase con condición."""
import hashlib, json, os, sqlite3, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))
seed["criterios_estado"]["CRIT-014-1"] = [
    "EJECUTADO", "3 deudas de clase registradas con condicion y negativa: H9-LISTA-NEGRA "
                 "(propiedad, no enumeracion; md5sum/awk/cut), PARED-SQL-PROSA (operations, "
                 "no prosa; dos lados) y P25.28-LATENCIA-ABSOLUTA (relativa o aviso; baseline "
                 "anclada si es absoluta)"]
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
seed_p.write_bytes(raw)
seed_sha = hashlib.sha256(raw).hexdigest()
debts = [
    {"id": "H9-LISTA-NEGRA", "categoria": "calidad",
     "hallazgo": "H9 detecta comandos POSIX por enumeracion (grep/sed/chmod/tee/find/sha256sum)",
     "motivo": "La propiedad es 'comando externo sin guarda de plataforma'. Mientras sea lista, "
               "el proximo comando POSIX no listado pasa (md5sum/awk/cut). Cierre: detector por "
               "propiedad + negativa md5sum/awk/cut sin guarda -> ROJO; con guarda -> VERDE.",
     "fecha": "2026-11-17", "plazo": "2026-11-20", "estado": "declarada"},
    {"id": "PARED-SQL-PROSA", "categoria": "inconsistencia_pared_puerta",
     "hallazgo": "La pared aplica reglas de SQL y de rutas del motor al TEXTO de la decision",
     "motivo": "Un ADR no puede nombrar el archivo que corrige: #563 fue rechazado por "
               "PREFLIGHT_SQL_EN_SPEC/PREFLIGHT_RUTA_PROTEGIDA y se reescribio la prosa para "
               "pasar. Es la clase B5 (citar vs ejecutar). Cierre: la regla se aplica a "
               "operations, no a prosa; negativa en ambos lados; medir el alcance antes. "
               "Perimetro de seguridad: solo se presenta al Propietario.",
     "fecha": "2026-11-17", "plazo": "2026-11-20", "estado": "declarada"},
    {"id": "P25.28-LATENCIA-ABSOLUTA", "categoria": "reproducibilidad_prevuelo",
     "hallazgo": "P25.28 exige 50 ms absolutos por rechazo; mide la maquina",
     "motivo": "Una corrida dio max 334.265 ms y la re-ejecucion 5.688 ms. Propiedad: si es "
               "responsividad absoluta, el umbral va contra baseline anclada por sha, no contra "
               "la mediana de la propia corrida; si es outlier, umbral relativo o aviso "
               "declarado. Prohibido re-ejecutar hasta que pase: una sola corrida decide.",
     "fecha": "2026-11-17", "plazo": "2026-11-20", "estado": "declarada"},
]
ops = [
    {"op": "decision_upsert", "id": "ADR-095", "domain": "proceso",
     "title": "Anclar las 3 deudas de clase con condicion y negativa",
     "estado": "accepted", "fecha": "2026-11-17",
     "decision_txt": "PASO 2 de la ventana autonoma: las tres deudas que hoy viven solo en "
                     "prosa se registran en debts con su condicion de cierre y su negativa "
                     "propuesta. H9-LISTA-NEGRA: propiedad, no enumeracion. PARED-SQL-PROSA: "
                     "operations, no prosa; es perimetro y solo se presenta. "
                     "P25.28-LATENCIA-ABSOLUTA: propiedad declarada; baseline anclada si es "
                     "absoluta; una sola corrida. La deuda sin condicion es el contraejemplo."},
    {"op": "debt_insert", "debts": debts},
    {"op": "criteria_insert", "criteria": [{
        "code": "CRIT-014-1", "decision_id": "ADR-095",
        "criterion": ("las 3 deudas de clase estan registradas con condicion de cierre y "
                      "negativa propuesta; una deuda sin condicion es el contraejemplo"),
        "severity": "bloqueante",
        "cotejo": "debts H9-LISTA-NEGRA + PARED-SQL-PROSA + P25.28-LATENCIA-ABSOLUTA"}]},
    {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
     "fuente_sha256": seed_sha},
]
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_spec_gob as GOB
spec = GOB.construir(str(T), "PASO 2 (R1): anclar las 3 deudas de clase",
                     ops, fase="F22-Q-V8.5", id_tarea=f"DEBT3-{nid}", contract_sync=False)
os.chdir(R)
sp = R / "spec_debts3.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | changeset", nid)

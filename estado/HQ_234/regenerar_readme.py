"""Regenera README.md (raiz del repo) desde la BD viva — D5 del plan adaptativo.

Uso: python estado/HQ_234/regenerar_readme.py
Lee solo (mode=ro): GSH, conteos de changesets/decisiones/deudas, version de
dataset registrada en ssot_meta (D4), molde vigente (ultima decision
MOLDE-SYNC) y la ultima bateria FINAL en estado/HQ_234. La fecha de
generacion queda escrita en el propio archivo: si los numeros divergen de
la BD, manda la BD y se re-corre este script.
"""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD")
DB = TGD / "taller" / "02_Base_Datos" / "tgd_core.db"


def main():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
    n_cs, n_aplicados = c.execute("SELECT COUNT(*), SUM(estado='aplicado') FROM changesets").fetchone()
    n_dec = c.execute("SELECT COUNT(*) FROM decisions WHERE estado='accepted'").fetchone()[0]
    n_deudas = c.execute("SELECT COUNT(*) FROM debts WHERE estado='declarada'").fetchone()[0]
    n_rev_b3 = c.execute("SELECT COUNT(*) FROM audit_findings WHERE finding_id LIKE '%-REV-B3'").fetchone()[0]
    n_sin_firma = c.execute("SELECT COUNT(*) FROM decisions WHERE coalesce(proponente_id,'')='' OR coalesce(evaluador_id,'')=''").fetchone()[0]
    fila_ds = c.execute("SELECT key, value FROM ssot_meta WHERE key LIKE 'dataset:%' ORDER BY CAST(substr(key, 18) AS INTEGER) DESC LIMIT 1").fetchone()
    molde = c.execute("SELECT id FROM decisions WHERE id LIKE 'ADR-HQ-MOLDE-SYNC-%' ORDER BY id DESC LIMIT 1").fetchone()
    c.close()
    ds_txt = "sin registro todavia"
    if fila_ds:
        v = json.loads(fila_ds[1])
        ds_txt = f"{fila_ds[0][8:]} (formato {v.get('formato')}, gsh {(v.get('gsh') or '')[:12]}…)"
    finals = sorted((TGD / "estado" / "HQ_234").glob("BATERIA_V62_FINAL*.log"))
    ultima = finals[-1].name if finals else "sin FINAL registrada"
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    readme = f"""# TGD — Gobernanza de datos para talleres auditables

> **Generado el {hoy}** por `estado/HQ_234/regenerar_readme.py` desde la BD viva.
> Si cualquier cifra diverge de la BD, manda la BD: re-corre el script.

TGD es un taller gobernado: una sola base SQLite es la fuente de verdad, todo
cambio entra por la puerta (`tgd_preflight.py → tgd_amend.py --expect-hash`),
y cada changeset deja spec, veredicto y prueba encadenados por hash.

## Estado vivo (al generar)

- **GSH**: `{gsh}`
- **Changesets**: {n_cs} ({n_aplicados} aplicados)
- **Decisiones aceptadas**: {n_dec} ({n_sin_firma} pre-firma, marcadas — ver ventana B2)
- **Deudas declaradas abiertas**: {n_deudas}
- **Revisiones B3 registradas**: {n_rev_b3} hallazgos revisados uno a uno (con JEV)
- **Dataset vigente registrado**: {ds_txt}
- **Molde vigente**: {molde[0] if molde else '—'}
- **Ultima bateria FINAL**: `{ultima}` en `estado/HQ_234/`

## Como se trabaja aqui

- La ley anclada vive en `taller/AGENTS.md` (3 bloques: invariante / derivado / dominio).
- Antes de tocar un nodo: `taller/01_Motor_SSoT/tgd_deps.py <nodo>` y `tgd_cobertura.py`/`tgd_proceso.py`.
- Todo slice es atomico: hipotesis → sandbox en copia → preflight → amend → validate VERDE → re-medicion.
- La superficie del motor es la vista **Motor** (http://127.0.0.1:7431/#/motor): estado, cobertura, dataset.

## Mapa rapido

- Vivo: `taller/01_Motor_SSoT/` + `taller/10_Frontend/` + la BD (`taller/02_Base_Datos/tgd_core.db`).
- Molde instalador: `taller/instalador/nucleo/` (los hijos nuevos nacen con el motor vigente; los existentes no heredan solos).
- Evaluaciones: `estado/HQ_234/` (`AUDITORIA_CALIDAD.md`, `PLAN_ADAPTATIVO_CALIDAD.md`, `DATASET_HIPOTESIS.md`).
- Historia fuera del proyecto: `C:\\Users\\juancarlos\\TGD_HISTORICO\\` (se consulta, no se trabaja desde la raiz).
"""
    (TGD / "README.md").write_text(readme, encoding="utf-8")
    print(f"README regenerado ({hoy}): gsh={gsh[:12]}… changesets={n_cs} dataset={ds_txt} final={ultima}")


if __name__ == "__main__":
    main()

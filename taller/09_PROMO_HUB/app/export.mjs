// Export CSV real del hub: una tabla = un archivo, mismas columnas que el
// descriptor de dominio. La app escribe este export; el motor lo coteja.
import { DatabaseSync } from "node:sqlite";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { DB_PATH } from "./db.mjs";

export const OUT_DIR = fileURLToPath(new URL("../../../promo_hub/export", import.meta.url));

function csvCell(v) {
  if (v === null || v === undefined) return "";
  const s = String(v);
  return /[",\n\r]/.test(s) ? `"${s.replaceAll('"', '""')}"` : s;
}

export function exportAll(dbPath = DB_PATH, outDir = OUT_DIR) {
  mkdirSync(outDir, { recursive: true });
  const db = new DatabaseSync(dbPath, { readOnly: true });
  const tablas = db
    .prepare("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    .all()
    .map((r) => r.name);
  const hechos = [];
  for (const tabla of tablas) {
    const cols = db.prepare(`PRAGMA table_info(${tabla})`).all().map((c) => c.name);
    const filas = db.prepare(`SELECT * FROM ${tabla}`).all();
    const lineas = [cols.join(",")];
    for (const fila of filas) {
      lineas.push(cols.map((c) => csvCell(fila[c])).join(","));
    }
    const destino = `${outDir}/${tabla}.csv`;
    writeFileSync(destino, lineas.join("\n") + "\n", "utf8");
    hechos.push({ tabla, filas: filas.length, archivo: destino });
  }
  db.close();
  return hechos;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const hechos = exportAll();
  console.log(`[PROMO-HUB] export CSV: ${hechos.length} tablas en ${OUT_DIR}`);
  for (const h of hechos) console.log(`  ${h.tabla}: ${h.filas} fila(s)`);
}

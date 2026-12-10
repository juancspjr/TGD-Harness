// PROMO-HUB · esquema y fixture de dominio.
// La BD vive FUERA del taller (promo_hub/data/hub.db) para no mutar el
// manifiesto firmado al ejecutar la app. El export CSV sí es evidencia.
import { DatabaseSync } from "node:sqlite";
import { mkdirSync, rmSync } from "node:fs";
import { dirname } from "node:path";
import { fileURLToPath } from "node:url";

export const DB_PATH = fileURLToPath(
  new URL("../../../promo_hub/data/hub.db", import.meta.url)
);

const DDL = `
CREATE TABLE sitio (
  id TEXT PRIMARY KEY, nombre TEXT NOT NULL, mayor_edad INTEGER NOT NULL,
  vista_compartible INTEGER NOT NULL, politica_privacidad INTEGER NOT NULL,
  politica_cookies INTEGER NOT NULL, estado TEXT NOT NULL
);
CREATE TABLE secciones (
  id TEXT PRIMARY KEY, titulo TEXT NOT NULL, publicada INTEGER NOT NULL,
  orden INTEGER NOT NULL, tipo TEXT NOT NULL
);
CREATE TABLE enlaces (
  id TEXT PRIMARY KEY, seccion_id TEXT NOT NULL REFERENCES secciones(id),
  url TEXT NOT NULL, plataforma TEXT NOT NULL, adulto INTEGER NOT NULL,
  publico INTEGER NOT NULL, https INTEGER NOT NULL
);
CREATE TABLE media (
  id TEXT PRIMARY KEY, seccion_id TEXT NOT NULL REFERENCES secciones(id),
  archivo TEXT NOT NULL, titularidad INTEGER NOT NULL, consentimiento INTEGER NOT NULL,
  publicada INTEGER NOT NULL, alt TEXT NOT NULL, licencia TEXT NOT NULL
);
CREATE TABLE comentarios (
  id TEXT PRIMARY KEY, seccion_id TEXT NOT NULL REFERENCES secciones(id),
  texto TEXT NOT NULL, estado TEXT NOT NULL, moderador TEXT, origen TEXT NOT NULL
);
CREATE TABLE perfiles (
  id TEXT PRIMARY KEY, rol TEXT NOT NULL, edad_confirmada INTEGER NOT NULL
);
CREATE TABLE efectos (
  id TEXT PRIMARY KEY, nombre TEXT NOT NULL, activo INTEGER NOT NULL,
  fallback TEXT NOT NULL
);
CREATE TABLE metricas (
  id TEXT PRIMARY KEY, pagina TEXT NOT NULL, lcp REAL NOT NULL,
  inp INTEGER NOT NULL, cls REAL NOT NULL
);
CREATE TABLE sustituciones (
  id TEXT PRIMARY KEY, media_id TEXT NOT NULL REFERENCES media(id),
  admin_id TEXT NOT NULL REFERENCES perfiles(id), fecha TEXT NOT NULL,
  consentimiento INTEGER NOT NULL
);
CREATE TABLE entregas (
  id TEXT PRIMARY KEY, release TEXT NOT NULL, recibo_asset_id TEXT NOT NULL,
  recibo_digest TEXT NOT NULL, recibo_creado_en TEXT NOT NULL,
  ancla_archivo TEXT NOT NULL, ancla_sha256 TEXT NOT NULL,
  ancla_verificada INTEGER NOT NULL, release_publicado INTEGER NOT NULL,
  n6 INTEGER NOT NULL
);
`;

const SEED = {
  sitio: [["HUB", "PROMO-HUB", 1, 0, 1, 1, "activo"]],
  secciones: [
    ["S1", "Inicio", 1, 1, "general"],
    ["S2", "TikTok", 1, 2, "tiktok"],
    ["S3", "Instagram", 1, 3, "instagram"],
    ["S4", "After", 1, 4, "adulto"],
    ["S5", "Contacto", 1, 5, "general"],
  ],
  enlaces: [
    ["E1", "S2", "https://tiktok.com/@promo", "tiktok", 0, 1, 1],
    ["E2", "S3", "https://instagram.com/promo", "instagram", 0, 1, 1],
    ["E3", "S4", "https://adult.example/x", "adulto", 1, 0, 1],
    ["E4", "S1", "https://promo.example", "otro", 0, 1, 1],
    ["E5", "S5", "https://promo.example/contacto", "otro", 0, 1, 1],
  ],
  media: [
    ["M1", "S1", "hero.webp", 1, 1, 1, "Hero del hub", "CC-BY"],
    ["M2", "S4", "after.webp", 1, 1, 1, "Seccion after", "CC-BY"],
    ["M3", "S2", "tiktok.webp", 1, 1, 1, "TikTok", "CC-BY"],
  ],
  comentarios: [
    ["C1", "S1", "Buenas", "aprobado", "admin", "visitante"],
    ["C2", "S2", "Info", "pendiente", null, "visitante"],
    ["C3", "S3", "Hola", "rechazado", "editor", "visitante"],
  ],
  perfiles: [
    ["P1", "admin", 1],
    ["P2", "editor", 1],
    ["P3", "visitante", 0],
  ],
  efectos: [
    ["X1", "parallax", 1, "estatico"],
    ["X2", "carousel", 1, "lista"],
    ["X3", "video", 0, "poster"],
  ],
  metricas: [
    ["L1", "home", 1.8, 120, 0.05],
    ["L2", "after", 2.1, 150, 0.08],
  ],
  sustituciones: [
    ["R1", "M1", "P1", "2026-12-01", 1],
  ],
  entregas: [
    ["D1", "v26-audit-ca15b542", "825693071",
     "472722f384857818b1e37f3b636b902ac98c81b05093aa0d32655fd32c6745c4",
     "2026-12-03T05:29:51Z", "ANCLA_EXTERNA_0008.json",
     "3c64e38ca4632eed721e49fc0c282bebb68f757880ba7c6f21f78219c6c1cf74", 1, 1, 2],
    ["D2", "v27-audit-15835d49", "825834562",
     "ebdb83bf7831daeed9e44edcc5febfcde3f8d66dc3a9a09f66e4c88cfb214254",
     "2026-12-03T06:17:10Z", "ANCLA_EXTERNA_0009.json",
     "aca73b9e68f1b8e566926f876f5006764a448500ed10858cd8505ca8dd880f60", 1, 1, 2],
  ],
};

export function seed(dbPath = DB_PATH) {
  mkdirSync(dirname(dbPath), { recursive: true });
  rmSync(dbPath, { force: true });
  const db = new DatabaseSync(dbPath);
  db.exec(DDL);
  for (const [tabla, filas] of Object.entries(SEED)) {
    const cols = filas[0].length;
    const stmt = db.prepare(
      `INSERT INTO ${tabla} VALUES (${Array(cols).fill("?").join(",")})`
    );
    for (const fila of filas) stmt.run(...fila);
  }
  db.close();
  return dbPath;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const p = seed();
  console.log(`[PROMO-HUB] BD sembrada: ${p}`);
}

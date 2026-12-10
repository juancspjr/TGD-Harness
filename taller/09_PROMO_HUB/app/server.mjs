// PROMO-HUB · servidor sin dependencias (node:http + node:sqlite).
// El gate 18+ es de UI; la API no entrega enlaces adultos sin confirmación.
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { DatabaseSync } from "node:sqlite";
import { DB_PATH } from "./db.mjs";
import { exportAll, OUT_DIR } from "./export.mjs";

const PORT = Number(process.env.PROMO_HUB_PORT || 8099);
const ADMIN_TOKEN = process.env.PROMO_ADMIN_TOKEN || "demo-admin";
const INDEX = fileURLToPath(new URL("./public/index.html", import.meta.url));

function json(res, code, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(code, { "content-type": "application/json; charset=utf-8",
                        "cache-control": "no-store" });
  res.end(body);
}

function body(req) {
  return new Promise((resolve, reject) => {
    let raw = "";
    req.on("data", (c) => { raw += c; if (raw.length > 64 * 1024) reject(new Error("grande")); });
    req.on("end", () => { try { resolve(raw ? JSON.parse(raw) : {}); } catch { reject(new Error("json")); } });
    req.on("error", reject);
  });
}

function admin(req) {
  return req.headers["x-admin-token"] === ADMIN_TOKEN;
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || "localhost"}`);
  const db = new DatabaseSync(DB_PATH);
  try {
    if (req.method === "GET" && url.pathname === "/") {
      res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
      res.end(readFileSync(INDEX));
      return;
    }
    if (req.method === "GET" && url.pathname === "/health") {
      json(res, 200, { ok: true, gsh: db.prepare("SELECT estado FROM sitio LIMIT 1").get()?.estado });
      return;
    }
    if (req.method === "GET" && url.pathname === "/api/state") {
      const adulto = req.headers["x-adult-confirmed"] === "1";
      const site = db.prepare("SELECT * FROM sitio LIMIT 1").get();
      const secciones = db.prepare(
        `SELECT * FROM secciones WHERE publicada=1 ${adulto ? "" : "AND tipo<>'adulto'"} ORDER BY orden`
      ).all();
      const ids = new Set(secciones.map((s) => s.id));
      const enlaces = db.prepare(
        `SELECT * FROM enlaces WHERE publico=1 ${adulto ? "" : "AND adulto=0"} ORDER BY id`
      ).all().filter((e) => ids.has(e.seccion_id));
      const media = db.prepare(
        `SELECT id,seccion_id,archivo,alt,licencia FROM media WHERE publicada=1 ORDER BY id`
      ).all().filter((m) => ids.has(m.seccion_id));
      const comentarios = db.prepare(
        "SELECT id,seccion_id,texto FROM comentarios WHERE estado='aprobado' ORDER BY id"
      ).all().filter((c) => ids.has(c.seccion_id));
      json(res, 200, { site, secciones, enlaces, media, comentarios, adulto });
      return;
    }
    if (req.method === "POST" && url.pathname === "/api/comments") {
      const b = await body(req);
      const texto = String(b.texto || "").trim().slice(0, 500);
      const sec = db.prepare("SELECT id FROM secciones WHERE id=? AND publicada=1").get(b.seccion_id);
      if (!texto || !sec) { json(res, 400, { error: "seccion/texto invalido" }); return; }
      const id = "C" + Date.now().toString(36).toUpperCase();
      db.prepare("INSERT INTO comentarios (id,seccion_id,texto,estado,moderador,origen) VALUES (?,?,?, 'pendiente', NULL, 'visitante')")
        .run(id, b.seccion_id, texto);
      json(res, 201, { id, estado: "pendiente" });
      return;
    }
    if (req.method === "POST" && url.pathname === "/api/admin/comment") {
      if (!admin(req)) { json(res, 401, { error: "token" }); return; }
      const b = await body(req);
      if (!["aprobado", "rechazado"].includes(b.estado)) { json(res, 400, { error: "estado" }); return; }
      db.prepare("UPDATE comentarios SET estado=?, moderador='P1' WHERE id=?")
        .run(b.estado, b.id);
      json(res, 200, { ok: true });
      return;
    }
    if (req.method === "POST" && url.pathname === "/api/admin/media") {
      if (!admin(req)) { json(res, 401, { error: "token" }); return; }
      const b = await body(req);
      const publicada = Number(b.publicada ?? 0);
      const ok = Number(b.titularidad) === 1 && Number(b.consentimiento) === 1
        && String(b.alt || "").trim() && String(b.licencia || "").trim();
      if (publicada && !ok) {
        json(res, 400, { error: "media publicada exige titularidad, consentimiento, alt y licencia" });
        return;
      }
      db.prepare("UPDATE media SET archivo=?, titularidad=?, consentimiento=?, publicada=?, alt=?, licencia=? WHERE id=?")
        .run(b.archivo, Number(b.titularidad), Number(b.consentimiento), publicada,
             String(b.alt || ""), String(b.licencia || ""), b.id);
      const rid = "R" + Date.now().toString(36).toUpperCase();
      db.prepare("INSERT INTO sustituciones (id,media_id,admin_id,fecha,consentimiento) VALUES (?,?, 'P1', date('now'), 1)")
        .run(rid, b.id);
      json(res, 200, { ok: true, sustitucion: rid });
      return;
    }
    if (req.method === "GET" && url.pathname === "/api/export") {
      if (!admin(req)) { json(res, 401, { error: "token" }); return; }
      const hechos = exportAll(DB_PATH, OUT_DIR);
      json(res, 200, { ok: true, export: hechos });
      return;
    }
    json(res, 404, { error: "no encontrado" });
  } catch (e) {
    json(res, 500, { error: String(e?.message || e).slice(0, 200) });
  } finally {
    db.close();
  }
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`[PROMO-HUB] http://127.0.0.1:${PORT} · BD ${DB_PATH}`);
  console.log(`[PROMO-HUB] admin token por env PROMO_ADMIN_TOKEN (default demo-admin)`);
});

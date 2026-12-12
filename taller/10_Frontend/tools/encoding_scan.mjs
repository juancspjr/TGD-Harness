// H-I9 · encoding: ningún mojibake en UI/SSE/JSON. Detecta patrones típicos
// de UTF-8 leído como Latin-1 y el carácter de reemplazo U+FFFD.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const BAD = /(Ã[\x80-\xBF]|Â[\x80-\xBF]|â€|ï¿½|\uFFFD)/g;
const files = [
  'taller/10_Frontend/ui/views/session.mjs',
  'taller/10_Frontend/ui/views/registry.mjs',
  'taller/10_Frontend/ui/glossary.mjs',
  'taller/10_Frontend/ui/help.mjs',
  'taller/10_Frontend/gateway/session.mjs',
  'taller/10_Frontend/gateway/interpretations.mjs',
  'estado/INTERPRETACIONES/index.json',
  'estado/INTERPRETACIONES/INT-BATERIA-97.es.json',
  'estado/INTERPRETACIONES/INT-BATERIA-97.en.json',
];
function readUtf16(p) {
  const b = readFileSync(p);
  if (b.length > 1 && b[0] === 0xff && b[1] === 0xfe) return b.subarray(2).toString('utf16le');
  return b.toString('utf8').replace(/^\uFEFF/, '');
}
const findings = [];
for (const rel of files) {
  try {
    const text = readUtf16(path.join(ROOT, rel));
    const m = [...text.matchAll(BAD)];
    if (m.length) findings.push({ file: rel, hits: m.length, sample: m.slice(0, 3).map((x) => x[0]) });
  } catch (e) { findings.push({ file: rel, error: e.message }); }
}
const payloads = [];
for (const url of ['http://127.0.0.1:7433/api/session?scope=parent&limit=20', 'http://127.0.0.1:7433/api/interpretations?lang=es', 'http://127.0.0.1:7433/api/interpretations?lang=en', 'http://127.0.0.1:7433/api/registry?scope=parent']) {
  try {
    const r = await fetch(url);
    const text = await r.text();
    const m = [...text.matchAll(BAD)];
    payloads.push({ url, status: r.status, hits: m.length, charset: r.headers.get('content-type') });
    if (m.length) findings.push({ url, hits: m.length, sample: m.slice(0, 3).map((x) => x[0]) });
  } catch (e) { payloads.push({ url, error: e.message }); }
}
const out = { schema: 'TGD_ENCODING_SCAN_V1', at: new Date().toISOString(), ok: findings.length === 0, files: files.length, payloads, findings };
writeFileSync(path.join(ROOT, 'estado/FRONTEND_234/ENCODING.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify({ ok: out.ok, findings, payloads }));

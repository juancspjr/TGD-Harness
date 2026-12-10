// TGD · gateway/interpretations.mjs — verificador independiente de
// interpretaciones (DEC-1/DEC-2). Una interpretación NO es un hecho: es una
// anotación con claims citados. El verificador decide publicar; el generador
// solo propone. Store: estado/INTERPRETACIONES/ (fuera del SSoT).
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { WORKSPACE_ROOT } from './db.mjs';

export const STORE = path.join(WORKSPACE_ROOT, 'estado', 'INTERPRETACIONES');
export const THRESHOLDS = { fundamento: 1.0, completitud: 0.8, distintividad: 0.7 };
export const VERIFIER_VERSION = 'tgd-interpretations-verifier/1.0';
const MIN_SECTION = 30;

function sha(t) { return createHash('sha256').update(t).digest('hex'); }
export function readSourceText(p) {
  try {
    const b = readFileSync(p);
    // DEC-6: el pipeline puede dejar logs UTF-16 (PowerShell Tee-Object).
    if (b.length >= 2 && b[0] === 0xff && b[1] === 0xfe) return b.subarray(2).toString('utf16le');
    if (b.length >= 2 && b[0] === 0xfe && b[1] === 0xff) {
      const swapped = Buffer.from(b.subarray(2));
      swapped.swap16();
      return swapped.toString('utf16le');
    }
    return b.toString('utf8').replace(/^\uFEFF/, '');
  } catch { return null; }
}
function readText(p) { return readSourceText(p); }

export function resolvePointer(obj, pointer) {
  if (pointer === '__len') {
    if (obj && typeof obj === 'object') return Array.isArray(obj) ? obj.length : Object.keys(obj).length;
    return null;
  }
  if (!pointer) return null;
  return String(pointer).split('.').reduce((acc, k) => {
    if (acc === null || acc === undefined) return null;
    if (k === '__len') return Array.isArray(acc) ? acc.length : (acc && typeof acc === 'object' ? Object.keys(acc).length : null);
    return acc[k];
  }, obj);
}

function same(a, b) {
  if (a === undefined || a === null) return false;
  if (typeof b === 'boolean') return a === b;
  if (typeof b === 'number') return Number(a) === b;
  return String(a) === String(b);
}

function trigrams(text) {
  const clean = String(text || '').toLowerCase().replace(/[^\p{L}\p{N} ]+/gu, ' ').replace(/\s+/g, ' ').trim();
  const out = new Set();
  for (let i = 0; i < clean.length - 2; i += 1) out.add(clean.slice(i, i + 3));
  return out;
}

function jaccard(a, b) {
  if (!a.size || !b.size) return 0;
  let inter = 0;
  for (const x of a) if (b.has(x)) inter += 1;
  return inter / (a.size + b.size - inter);
}

export function verifyRecord(record, peers = []) {
  const sourcePath = path.join(WORKSPACE_ROOT, record.source.file);
  const text = readText(sourcePath);
  const gaps = [];
  if (text === null) {
    return { ok: false, published: false, scores: { fundamento: 0, completitud: 0, distintividad: 0 }, gaps: ['FUENTE_AUSENTE'], source_sha_ok: false };
  }
  const sourceSha = sha(text);
  const sourceShaOk = sourceSha === record.source.sha256;
  if (!sourceShaOk) gaps.push('FUENTE_SHA_DISTINTO');
  let json = null;
  try { json = JSON.parse(text); } catch { json = null; }
  const claims = Array.isArray(record.claims) ? record.claims : [];
  let grounded = 0;
  for (const c of claims) {
    let actual;
    if (c.pointer) actual = resolvePointer(json, c.pointer);
    else actual = text.includes(String(c.expected)) ? c.expected : null;
    if (same(actual, c.expected)) grounded += 1;
    else gaps.push(`CLAIM_NO_FUNDADO:${c.id || c.pointer || c.expected}`);
  }
  const fundamento = claims.length ? grounded / claims.length : 0;
  const sections = ['what', 'why', 'after'].map((k) => String(record[k] || '').trim());
  const completitud = sections.filter((x) => x.length >= MIN_SECTION).length / 3;
  if (completitud < 1) gaps.push(`FALTA_SECCION:${sections.map((x, i) => (x.length >= MIN_SECTION ? '' : ['QUE', 'POR_QUE', 'QUE_SIGUIO'][i])).filter(Boolean).join(',')}`);
  const own = trigrams(`${record.what} ${record.why} ${record.after}`);
  let maxSim = 0;
  for (const p of peers) {
    if (!p || p.id === record.id) continue;
    maxSim = Math.max(maxSim, jaccard(own, trigrams(`${p.what} ${p.why} ${p.after}`)));
  }
  const distintividad = peers.length ? 1 - maxSim : 1;
  const scores = {
    fundamento: Math.round(fundamento * 1000) / 1000,
    completitud: Math.round(completitud * 1000) / 1000,
    distintividad: Math.round(distintividad * 1000) / 1000,
  };
  const published = scores.fundamento >= THRESHOLDS.fundamento
    && scores.completitud >= THRESHOLDS.completitud
    && scores.distintividad >= THRESHOLDS.distintividad;
  return { ok: published, published, scores, gaps, source_sha_ok: sourceShaOk, source_sha256: sourceSha };
}

export function textOf(record) {
  return `${record.what || ''} ${record.why || ''} ${record.after || ''}`.trim();
}

export function cacheSha(record) {
  return sha([record.lang, sha(textOf(record)), record.source?.sha256, JSON.stringify(record.claims || [])].join('|'));
}

function listFiles() {
  if (!existsSync(STORE)) return [];
  return readdirSync(STORE).filter((f) => /^INT-.*\.(es|en)\.json$/.test(f)).map((f) => path.join(STORE, f));
}

export function loadRecord(id, lang = 'es') {
  const p = path.join(STORE, `${id}.${lang}.json`);
  const t = readText(p);
  if (!t) return null;
  try { return JSON.parse(t); } catch { return null; }
}

export function loadRecords(lang = null) {
  return listFiles().map((p) => {
    try { return JSON.parse(readText(p)); } catch { return null; }
  }).filter((r) => r && (!lang || r.lang === lang));
}

export function readIndex() {
  const p = path.join(STORE, 'index.json');
  const t = readText(p);
  if (!t) return { ok: false, code: 'INTERPRETACIONES_SIN_INDEX', cases: [] };
  try { return { ok: true, ...JSON.parse(t) }; } catch { return { ok: false, code: 'INTERPRETACIONES_INDEX_INVALIDO', cases: [] }; }
}

export function listForUi(lang = 'es') {
  const idx = readIndex();
  const records = loadRecords(lang);
  const byId = new Map(records.map((r) => [r.id, r]));
  const cases = (idx.cases || []).map((c) => {
    const r = byId.get(c.id);
    if (!r) return null;
    return {
      id: r.id, family: r.family, lang: r.lang, what: r.what, why: r.why, after: r.after,
      claims: r.claims, source: r.source, verdict: r.verdict, attempts: r.attempts,
      text_sha256: r.text_sha256, cache_sha: r.cache_sha,
    };
  }).filter(Boolean);
  return {
    ok: true, lang, schema: 'TGD_INTERPRETATIONS_UI_V1',
    published: cases.filter((c) => c.verdict?.published === true),
    rejected: cases.filter((c) => c.verdict?.published !== true),
    note: 'Interpretación (agente) · no hecho gobernado. Publica solo si el verificador supera fundamento/completitud/distintividad.',
    thresholds: THRESHOLDS,
  };
}

export function revalidate(id, lang = 'es') {
  const p = path.join(STORE, `${id}.${lang}.json`);
  const t = readText(p);
  if (!t) return { ok: false, code: 'INTERPRETACION_NO_EXISTE', id, lang };
  const record = JSON.parse(t);
  // Reproducibilidad: se usan exactamente los peers con los que se publicó.
  const peers = (record.peer_ids || []).map((pid) => loadRecord(pid, lang)).filter(Boolean);
  const recomputed = verifyRecord(record, peers);
  const textShaOk = sha(textOf(record)) === record.text_sha256;
  const reproducible = textShaOk && recomputed.source_sha_ok
    && recomputed.scores.fundamento === record.verdict?.fundamento
    && recomputed.scores.completitud === record.verdict?.completitud
    && recomputed.scores.distintividad === record.verdict?.distintividad;
  return {
    ok: reproducible, id, lang, reproducible, text_sha_ok: textShaOk,
    stored: record.verdict, recomputed, gaps: recomputed.gaps,
    verifier: VERIFIER_VERSION, source: record.source,
  };
}

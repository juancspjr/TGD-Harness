// TGD Â· tools/measure_cwv.mjs â€” CWV, contraste y fps reales sobre Chrome/Edge.
// CDP puro (sin Playwright ni dependencias). Requiere UI en 7431 y gateway 7433.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const OUT = path.resolve(process.env.TGD_WORKSPACE || __ws, 'estado', 'FRONTEND_234');
const URL_UI = process.env.TGD_UI_URL || 'http://127.0.0.1:7431/';
const sha = (b) => createHash('sha256').update(b).digest('hex');

function findChrome() {
  const cands = [
    process.env.CHROME_PATH,
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  ].filter(Boolean);
  return cands.find((p) => existsSync(p)) || null;
}

function launchChrome(exe) {
  const user = mkdtempSync(path.join(os.tmpdir(), 'tgd-cwv-'));
  const args = [
    '--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-background-networking',
    '--disable-component-update', '--disable-sync', '--disable-features=Translate,MediaRouter',
    '--hide-scrollbars', '--mute-audio', '--window-size=1440,900',
    '--remote-debugging-port=0', `--user-data-dir=${user}`, 'about:blank',
  ];
  const child = spawn(exe, args, { stdio: ['ignore', 'ignore', 'pipe'], windowsHide: true });
  let err = '';
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error(`Chrome no publicÃ³ DevTools: ${err.slice(-400)}`)), 20000);
    child.stderr.on('data', (d) => {
      err += d.toString();
      const m = err.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (m) { clearTimeout(t); resolve({ child, wsUrl: m[1], user }); }
    });
    child.on('exit', (c) => { clearTimeout(t); reject(new Error(`Chrome saliÃ³ ${c}: ${err.slice(-300)}`)); });
  });
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0; this.pending = new Map(); this.events = []; this.waiters = [];
  }
  open() {
    return new Promise((resolve, reject) => {
      this.ws.onopen = () => resolve();
      this.ws.onerror = (e) => reject(new Error(`WS error: ${e.message || '?'}`));
      this.ws.onmessage = (ev) => {
        const m = JSON.parse(ev.data);
        if (m.id && this.pending.has(m.id)) {
          const { res, rej } = this.pending.get(m.id); this.pending.delete(m.id);
          if (m.error) rej(new Error(`${m.error.code}: ${m.error.message}`)); else res(m.result);
          return;
        }
        this.events.push(m);
        for (const w of this.waiters.slice()) {
          if (w.method === m.method && (!w.sessionId || !m.sessionId || w.sessionId === m.sessionId)) {
            this.waiters.splice(this.waiters.indexOf(w), 1); clearTimeout(w.t); w.resolve(m);
          }
        }
      };
    });
  }
  send(method, params = {}, sessionId) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
      setTimeout(() => { if (this.pending.has(id)) { this.pending.delete(id); rej(new Error(`timeout ${method}`)); } }, 30000);
    });
  }
  wait(method, sessionId, ms = 20000) {
    return new Promise((resolve, reject) => {
      const t = setTimeout(() => { this.waiters.splice(this.waiters.findIndex((w) => w.t === t), 1); reject(new Error(`timeout esperando ${method}`)); }, ms);
      this.waiters.push({ method, sessionId, resolve, t });
    });
  }
  close() { try { this.ws.close(); } catch { /* noop */ } }
}

function parseColor(s) {
  const m = String(s).match(/rgba?\(([^)]+)\)/);
  if (!m) return null;
  const [r, g, b, a = 1] = m[1].split(',').map((x) => Number(x.trim()));
  return { r, g, b, a };
}
function lum({ r, g, b }) {
  const f = (v) => { const x = v / 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; };
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
}
function contrast(a, b) {
  if (!a || !b) return null;
  const la = lum(a); const lb = lum(b);
  return Number(((Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05)).toFixed(2));
}

async function main() {
  const exe = findChrome();
  if (!exe) { console.error('No hay Chrome/Edge; define CHROME_PATH'); process.exit(2); }
  mkdirSync(OUT, { recursive: true });
  const probe = await fetch(URL_UI).catch(() => null);
  if (!probe || !probe.ok) { console.error(`UI no responde en ${URL_UI}`); process.exit(2); }
  const { child, wsUrl, user } = await launchChrome(exe);
  const cdp = new CDP(wsUrl);
  let sessionId = null;
  try {
    await cdp.open();
    const target = await cdp.send('Target.createTarget', { url: 'about:blank' });
    const attached = await cdp.send('Target.attachToTarget', { targetId: target.targetId, flatten: true });
    sessionId = attached.sessionId;
    await cdp.send('Page.enable', {}, sessionId);
    await cdp.send('Runtime.enable', {}, sessionId);
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false }, sessionId);
    const load = cdp.wait('Page.loadEventFired', sessionId, 25000);
    await cdp.send('Page.navigate', { url: URL_UI }, sessionId);
    await load;
    await new Promise((r) => setTimeout(r, 6500));

    const evalJson = async (expr) => {
      const r = await cdp.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }, sessionId);
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.text || 'eval error');
      return r.result?.value;
    };
    const metrics = await evalJson('JSON.stringify(window.__TGD_METRICS__ || {})').then(JSON.parse);

    // Contraste: pares reales del DOM (texto sobre fondo efectivo).
    const pairs = await evalJson(`(() => {
      const sels = ['h1','.lead','.nav-item .t','.nav-item.is-on .t','.card .k','.card .v','.muted','.dim','.eyebrow','.btn.primary','.badge','.check-chip','td','th'];
      const out = [];
      const cv = document.createElement('canvas'); cv.width = cv.height = 1;
      const cx = cv.getContext('2d', { willReadFrequently: true });
      const resolve = (c) => { if (!c) return null; cx.clearRect(0,0,1,1); cx.fillStyle = '#000'; cx.fillRect(0,0,1,1); cx.fillStyle = c; cx.fillRect(0,0,1,1); const d = cx.getImageData(0,0,1,1).data; return 'rgb(' + d[0] + ',' + d[1] + ',' + d[2] + ')'; };
      const bgOf = (el) => {
        let n = el;
        while (n && n !== document.documentElement) {
          const c = getComputedStyle(n).backgroundColor;
          const p = c.match(/rgba?\\(([^)]+)\\)/);
          if (p) { const a = Number((p[1].split(',')[3] || 1)); if (a > 0.5) return c; }
          n = n.parentElement;
        }
        return getComputedStyle(document.documentElement).getPropertyValue('--bg') || 'rgb(16,18,24)';
      };
      for (const s of sels) {
        const el = document.querySelector(s);
        if (!el) continue;
        const st = getComputedStyle(el);
        out.push({ sel: s, fg: resolve(st.color), bg: resolve(bgOf(el)), size: parseFloat(st.fontSize), weight: st.fontWeight });
      }
      return JSON.stringify(out);
    })()`).then(JSON.parse);
    let contrastRows = pairs.map((p) => {
      const ratio = contrast(parseColor(p.fg), parseColor(p.bg));
      const large = p.size >= 24 || (p.size >= 18.66 && Number(p.weight) >= 600);
      const min = large ? 3 : 4.5;
      return { ...p, ratio, min, ok: ratio !== null && ratio >= min };
    });

    // InteracciÃ³n real: click en la navegaciÃ³n y en el canvas.
    const rect = await evalJson(`(() => { const b=document.querySelector('[data-view="flow"]'); if(!b) return null; const r=b.getBoundingClientRect(); return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2}); })()`).then((x) => (x ? JSON.parse(x) : null));
    if (rect) {
      await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: rect.x, y: rect.y, button: 'left', clickCount: 1 }, sessionId);
      await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: rect.x, y: rect.y, button: 'left', clickCount: 1 }, sessionId);
      await new Promise((r) => setTimeout(r, 1200));
    }
    await cdp.send('Runtime.evaluate', { expression: 'window.scrollTo(0,0); 1', returnByValue: true }, sessionId).catch(() => {});
    await new Promise((r) => setTimeout(r, 600));
    const metrics2 = await evalJson('JSON.stringify(window.__TGD_METRICS__ || {})').then(JSON.parse);
    const pairs2 = await evalJson(`(() => {
      const sels = ['h1','.lead','.card .k','.card .v','.btn.primary','.badge','.battery .n','.battery .l'];
      const out = [];
      const cv = document.createElement('canvas'); cv.width = cv.height = 1;
      const cx = cv.getContext('2d', { willReadFrequently: true });
      const resolve = (c) => { if (!c) return null; cx.clearRect(0,0,1,1); cx.fillStyle = '#000'; cx.fillRect(0,0,1,1); cx.fillStyle = c; cx.fillRect(0,0,1,1); const d = cx.getImageData(0,0,1,1).data; return 'rgb(' + d[0] + ',' + d[1] + ',' + d[2] + ')'; };
      const bgOf = (el) => { let n = el; while (n && n !== document.documentElement) { const c = getComputedStyle(n).backgroundColor; const p = c.match(/rgba?\\(([^)]+)\\)/); if (p) { const a = Number((p[1].split(',')[3] || 1)); if (a > 0.5) return c; } n = n.parentElement; } return getComputedStyle(document.documentElement).getPropertyValue('--bg') || 'rgb(16,18,24)'; };
      for (const s of sels) { const el = document.querySelector(s); if (!el) continue; const st = getComputedStyle(el); out.push({ sel: s, fg: resolve(st.color), bg: resolve(bgOf(el)), size: parseFloat(st.fontSize), weight: st.fontWeight }); }
      return JSON.stringify(out);
    })()`).then(JSON.parse);
    contrastRows = contrastRows.concat(pairs2.map((p) => {
      const ratio = contrast(parseColor(p.fg), parseColor(p.bg));
      const large = p.size >= 24 || (p.size >= 18.66 && Number(p.weight) >= 600);
      const min = large ? 3 : 4.5;
      return { ...p, ratio, min, ok: ratio !== null && ratio >= min };
    }));
    const shot = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }, sessionId);
    const shotPath = path.join(OUT, 'shot-flow.png');
    writeFileSync(shotPath, Buffer.from(shot.data, 'base64'));

    // Bench del grafo: volver al atlas (el click de navegaciÃ³n ya se midiÃ³ limpio).
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    await evalJson(`location.hash = '#/atlas'; 1`);
    await wait(6500);
    const graphStats = await evalJson('JSON.stringify((window.__TGD_GRAPH__ && window.__TGD_GRAPH__.stats()) || {})').then(JSON.parse);
    const fpsSamples = await evalJson('JSON.stringify(window.__TGD_FPS_SAMPLES__ || [])').then(JSON.parse);
    const bench = { default_3d: { ...graphStats, fps_tail: fpsSamples.slice(-12) } };
    // Capa de autoridad completa (decisiones + referencias) en 3D.
    await evalJson(`(() => { const b=document.querySelector('[data-kind="decision"]'); if (b) b.click(); return 1; })()`);
    await evalJson(`(() => { const b=document.querySelector('[data-kind="reference"]'); if (b && !b.classList.contains('is-on')) b.click(); return 1; })()`);
    await wait(7000);
    bench.full_3d = { ...(await evalJson('JSON.stringify(window.__TGD_GRAPH__.stats())').then(JSON.parse)), fps_tail: (await evalJson('JSON.stringify(window.__TGD_FPS_SAMPLES__ || [])').then(JSON.parse)).slice(-12) };
    // Mismo grafo completo en 2D.
    await evalJson(`(() => { const b=document.querySelector('[data-mode="2d"]'); if (b) b.click(); return 1; })()`);
    await wait(4500);
    bench.full_2d = { ...(await evalJson('JSON.stringify(window.__TGD_GRAPH__.stats())').then(JSON.parse)), fps_tail: (await evalJson('JSON.stringify(window.__TGD_FPS_SAMPLES__ || [])').then(JSON.parse)).slice(-12) };
    // Volver al hero por defecto (3D, sin autoridad/referencias) para la captura.
    await evalJson(`(() => { const b=document.querySelector('[data-mode="3d"]'); if (b) b.click(); const d=document.querySelector('[data-kind="decision"]'); if (d && d.classList.contains('is-on')) d.click(); const r=document.querySelector('[data-kind="reference"]'); if (r && r.classList.contains('is-on')) r.click(); return 1; })()`);
    await wait(5500);
    const shotAtlas = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }, sessionId);
    const atlasPath = path.join(OUT, 'shot-atlas.png');
    writeFileSync(atlasPath, Buffer.from(shotAtlas.data, 'base64'));

    const lcp = Math.max(metrics.lcp || 0, metrics2.lcp || 0);
    const cls = Math.max(metrics.cls || 0, metrics2.cls || 0);
    const inp = Math.max(metrics.inp || 0, metrics2.inp || 0);
    const fps = fpsSamples.length ? fpsSamples.slice(-40) : [graphStats.fps || 0];
    const sorted = fps.slice().sort((a, b) => a - b);
    const fpsMedian = sorted.length ? sorted[Math.floor(sorted.length / 2)] : 0;
    const fpsMin = sorted.length ? sorted[0] : 0;
    const contrastMin = Math.min(...contrastRows.filter((r) => r.ratio !== null).map((r) => r.ratio));
    const ok = lcp < 2500 && inp < 200 && cls < 0.1 && contrastRows.every((r) => r.ok) && fpsMedian >= 30;
    const report = {
      schema: 'TGD_FRONTEND_CWV_V1', ok, url: URL_UI, at: new Date().toISOString(),
      viewport: { w: 1440, h: 900, dpr: 1 }, browser: exe,
      cwv: {
        lcp_ms: Math.round(lcp), lcp_budget_ms: 2500, lcp_ok: lcp < 2500,
        inp_ms: Math.round(inp), inp_budget_ms: 200, inp_ok: inp < 200,
        cls: Number(cls.toFixed(4)), cls_budget: 0.1, cls_ok: cls < 0.1,
        fps_median: fpsMedian, fps_min: fpsMin, fps_samples: fps.slice(-60), fps_ok: fpsMedian >= 30,
      },
      contrast: { min: contrastMin, rows: contrastRows, ok: contrastRows.every((r) => r.ok) },
      graph: graphStats,
      graph_bench: bench,
      metrics_raw: { first: metrics, after_interaction: metrics2 },
      screenshot: { path: path.relative(process.env.TGD_WORKSPACE || __ws, shotPath).replaceAll('\\', '/'), sha256: sha(readFileSync(shotPath)) },
      screenshot_atlas: { path: path.relative(process.env.TGD_WORKSPACE || __ws, atlasPath).replaceAll('\\', '/'), sha256: sha(readFileSync(atlasPath)) },
    };
    const file = path.join(OUT, 'CWV.json');
    writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
    console.log(JSON.stringify({
      ok, file: path.relative(process.env.TGD_WORKSPACE || __ws, file).replaceAll('\\', '/'),
      sha256: sha(readFileSync(file)), lcp: report.cwv.lcp_ms, inp: report.cwv.inp_ms,
      cls: report.cwv.cls, fps_median: fpsMedian, fps_min: fpsMin, contrast_min: contrastMin,
      contrast_fail: contrastRows.filter((r) => !r.ok).map((r) => r.sel),
    }, null, 2));
    process.exitCode = ok ? 0 : 1;
  } finally {
    cdp.close();
    try { child.kill(); } catch { /* noop */ }
    await new Promise((r) => setTimeout(r, 400));
    try { rmSync(user, { recursive: true, force: true }); } catch { /* noop */ }
  }
}

main().catch((e) => { console.error('[measure] ERROR', e.message); process.exit(2); });


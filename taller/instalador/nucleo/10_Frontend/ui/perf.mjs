// TGD · perf.mjs — medición de campo en la propia página (LCP/CLS/INP/long tasks).
// No envía nada: expone window.__TGD_METRICS__ para la sonda CDP/Playwright.
const M = {
  lcp: 0, lcp_at: 0, cls: 0, inp: 0, inp_at: 0,
  longtasks: 0, longtask_ms: 0,
  dcl: 0, load: 0, first_paint: 0,
  events: [],
};
window.__TGD_METRICS__ = M;

const now = () => performance.now();

try {
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      M.lcp = Math.max(M.lcp, e.startTime + (e.duration || 0));
      M.lcp_at = e.startTime;
      M.lcp_element = e.element ? `${e.element.tagName?.toLowerCase() || ''}${e.element.id ? `#${e.element.id}` : ''}` : null;
      M.lcp_size = e.size || 0;
    }
  }).observe({ type: 'largest-contentful-paint', buffered: true });
} catch { /* navegador sin LCP */ }

try {
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      if (!e.hadRecentInput) M.cls += e.value;
    }
  }).observe({ type: 'layout-shift', buffered: true });
} catch { /* sin CLS */ }

try {
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      const d = e.duration || 0;
      M.events.push({ name: e.name, duration: Math.round(d), at: Math.round(e.startTime) });
      if (d > M.inp) { M.inp = d; M.inp_at = e.startTime; }
      M.inp_name = e.name;
    }
    if (M.events.length > 40) M.events.splice(0, M.events.length - 40);
  }).observe({ type: 'event', buffered: true, durationThreshold: 40 });
} catch { /* sin event timing */ }

try {
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      M.longtasks += 1; M.longtask_ms += e.duration || 0;
    }
  }).observe({ type: 'longtask', buffered: true });
} catch { /* sin longtask */ }

try {
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      if (e.name === 'first-contentful-paint') M.first_paint = e.startTime;
    }
  }).observe({ type: 'paint', buffered: true });
} catch { /* sin paint */ }

window.addEventListener('DOMContentLoaded', () => { M.dcl = now(); }, { once: true });
window.addEventListener('load', () => { M.load = now(); }, { once: true });

// FPS: el motor de grafo publica aquí; la sonda lee el valor.
M.fps_samples = [];
window.__TGD_FPS__ = 0;
window.__TGD_FPS_SAMPLES__ = M.fps_samples;
